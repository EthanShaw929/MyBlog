#!/usr/bin/env python3
"""
站点字体自托管 / 子集化生成脚本（手动跑，需要 Python + fonttools + brotli）
============================================================================
用法（文章/界面新增字符后重跑）:
    npm run fonts          # 等价于 astro build && python scripts/build-fonts.py
    npm run build          # 构建末尾的 check-font-coverage 会兜底：缺任何字直接失败

产物（全部提交进仓库，CI 不需要 Python）:
    public/fonts/site/<name>.<hash8>.woff2   按站点实际字符子集化的字体
    src/styles/fonts.generated.css           @font-face（每个 face 都带 unicode-range）
    src/generated/fonts.json                 预加载清单（FontFaces.astro 用）

设计约定:
    * 每个族、每个样式（normal / italic）各自一个子集文件；不用的样式不会被下载。
    * 每个 @font-face 都写 unicode-range（取自子集字体真实 cmap）：
      即使字体栈第一位是 Inter / GSF，遇到它不含的字符（比如中文）浏览器也不会下载它。
    * 字体文件按内容哈希命名，构建产物可长期缓存。
    * 思源黑体 / 宋体也走站点子集：不依赖 Google Fonts，首屏不再有 200+ KB 的阻塞 CSS。
"""
import glob
import hashlib
import html as htmlmod
import os
import re
import shutil
import tempfile
import zipfile
from urllib.request import Request, urlopen

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

from fontTools.ttLib import TTFont
from fontTools.ttLib.tables import otTables
from fontTools.varLib import instancer
from fontTools import subset

OUT_DIR = os.path.join('public', 'fonts', 'site')
CSS_OUT = os.path.join('src', 'styles', 'fonts.generated.css')
MANIFEST_JSON = os.path.join('src', 'generated', 'fonts.json')
CACHE = os.path.join('.cache', 'fonts')

LAYOUT_FEATURES = '*'
CHROME_UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
             '(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36')

# 常用标点 / 符号基线：新写的普通英文、标点不会因为没重跑脚本就缺字。
BASELINE = set(chr(c) for c in range(0x20, 0x7f)) | set(
    '\u00a0\u00a5\u00a9\u00b7\u2013\u2014\u2018\u2019\u201c\u201d\u2026\u2122\u2212\u00d7\u00b1\u2192\u2190\u2022'
)

# 变量轴裁剪：只裁掉站点确定用不到的范围，不改变现有排版。
GSF_AXIS = {'ROND': 0, 'opsz': (14, 144), 'wdth': (25, 151), 'wght': (100, 1000)}
# Source Serif 4 正文排版依赖这几个覆盖值（原来写在 source-serif-4.css 里），迁移时原样保留。
SOURCE_SERIF_METRICS = (
    'size-adjust:110%;ascent-override:94.18%;descent-override:30.45%;line-gap-override:0%;'
)


# ---------- 字符集 ----------

def js_strings(src):
    """取 JS 里的字符串字面量（先去掉注释，注释不会被渲染）。"""
    src = re.sub(r'/\*[\s\S]*?\*/', ' ', src)
    src = re.sub(r'(?<![:\w])//[^\n]*', ' ', src)
    return [m.group(2) for m in re.finditer(r'([\'"`])((?:\\.|(?!\1)[^\\])*)\1', src, flags=re.S)]


def strip_html(html):
    for block in re.findall(r'<script(?![^>]*\bsrc=)[^>]*>([\s\S]*?)</script>', html, flags=re.I):
        yield ' '.join(js_strings(block))
    for lig in re.findall(r'<icons[^>]*>([\s\S]*?)</icons>', html, flags=re.I):
        yield htmlmod.unescape(lig)
    html = re.sub(r'<script[\s\S]*?</script>', ' ', html, flags=re.I)
    html = re.sub(r'<style[\s\S]*?</style>', ' ', html, flags=re.I)
    html = re.sub(r'<!--[\s\S]*?-->', ' ', html)
    html = re.sub(r'<[^>]+>', ' ', html)
    yield htmlmod.unescape(html)


def collect_chars():
    """从构建产物（dist）取真实会渲染的字符；另外补上只在 dev 出现的编辑器页面文案。"""
    texts = []
    for p in glob.glob('dist/**/*.html', recursive=True):
        texts.append(' '.join(strip_html(open(p, encoding='utf-8').read())))
    for p in glob.glob('dist/**/*.js', recursive=True):
        texts.append(' '.join(js_strings(open(p, encoding='utf-8', errors='ignore').read())))
    for p in glob.glob('dist/**/*.css', recursive=True):
        css = open(p, encoding='utf-8', errors='ignore').read()
        for _, body in re.findall(r'content:\s*([\'"])((?:\\.|(?!\1)[^\\])*)\1', css, flags=re.S):
            texts.append(body)
    # 编辑器（/editor 只在 dev 挂载，不在这份 dist 里）：源码里的非 ASCII 字符全收进来，
    # 中文注释会顺带多收几十个字，换来编辑器界面绝不缺字。
    for pattern in ('src/editor/**/*.astro', 'src/editor/**/*.ts', 'src/editor/**/*.js', 'src/editor/**/*.css'):
        for p in glob.glob(pattern, recursive=True):
            for ch in open(p, encoding='utf-8').read():
                if ord(ch) > 0x7F:
                    texts.append(ch)
    return set(' '.join(texts)) | BASELINE


# ---------- 小工具 ----------

def supported_chars(src, chars):
    f = TTFont(src, lazy=True)
    cmap = f.getBestCmap() or {}
    f.close()
    return {c for c in chars if ord(c) in cmap}


def font_cmap_codes(path):
    f = TTFont(path, lazy=True)
    cmap = f.getBestCmap() or {}
    f.close()
    return {cp for cp in cmap}


def to_ranges(codes):
    codes = sorted(codes)
    if not codes:
        return ''
    out, start, prev = [], codes[0], codes[0]
    for c in codes[1:]:
        if c == prev + 1:
            prev = c
            continue
        out.append((start, prev))
        start = prev = c
    out.append((start, prev))
    return ', '.join(f'U+{a:X}' if a == b else f'U+{a:X}-{b:X}' for a, b in out)


def font_is_valid(path):
    try:
        f = TTFont(path)
        cmap = f.getBestCmap() or {}
        has_glyf = ('glyf' not in f) or len(f.reader['glyf']) > 0
        ok = bool(cmap) and has_glyf and any(name != '.notdef' for name in cmap.values())
        f.close()
        return ok
    except Exception:
        return False


def fetch(url, dest, headers=None, timeout=180):
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return dest
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    tmp = dest + '.download'
    try:
        req = Request(url, headers=headers or {})
        with urlopen(req, timeout=timeout) as response, open(tmp, 'wb') as output:
            shutil.copyfileobj(response, output)
        os.replace(tmp, dest)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    return dest


def google_css(url):
    key = re.sub(r'\W+', '_', url)[-80:]
    dest = os.path.join(CACHE, key + '.css')
    return open(fetch(url, dest, headers={'User-Agent': CHROME_UA}, timeout=60), encoding='utf-8').read()


def iter_faces(css):
    for block in re.findall(r'@font-face\s*\{([^}]+)\}', css):
        fam = re.search(r"font-family:\s*['\"]?([^'\";]+)", block)
        weight = re.search(r'font-weight:\s*([^;]+);', block)
        style = re.search(r'font-style:\s*([^;]+);', block)
        url = re.search(r'url\((https://[^)]+)\)', block)
        urange = re.search(r'unicode-range:\s*([^;]+);', block)
        yield {
            'family': fam.group(1).strip() if fam else '',
            'weight': weight.group(1).strip() if weight else '400',
            'style': style.group(1).strip() if style else 'normal',
            'url': url.group(1) if url else None,
            'range': urange.group(1).strip() if urange else None,
        }


def parse_range(s):
    out = set()
    for part in (s or '').split(','):
        part = part.strip()
        if not part.startswith('U+'):
            continue
        r = part[2:]
        if '-' in r:
            a, b = r.split('-')
            out.update(range(int(a, 16), int(b, 16) + 1))
        else:
            out.add(int(r, 16))
    return out


def latin_face(css, style):
    """从 Google Fonts CSS 里挑出 latin 分片（含 U+0000-00FF）的那个 face。"""
    for face in iter_faces(css):
        if not face['url'] or face['style'] != style:
            continue
        if face['range'] and 0x20 in parse_range(face['range']) and 0x7e in parse_range(face['range']):
            return face
    raise SystemExit(f'Google Fonts CSS 里找不到 {style} 的 latin 分片')


def google_source(family_query, style, cache_key):
    url = f'https://fonts.googleapis.com/css2?family={family_query}&display=swap'
    css = google_css(url)
    face = latin_face(css, style)
    return fetch(face['url'], os.path.join(CACHE, cache_key + '.src'), headers={'User-Agent': CHROME_UA})


def fetch_gsf_ttf():
    zip_path = os.path.join(CACHE, 'gsf-v5.zip')
    fetch('https://github.com/googlefonts/googlesans-flex/releases/download/v5.000/GoogleSansFlex-v5.000.zip', zip_path)
    extract_dir = os.path.join(CACHE, 'gsf-v5')
    marker = os.path.join(extract_dir, '.done')
    if not os.path.exists(marker):
        if os.path.isdir(extract_dir):
            shutil.rmtree(extract_dir)
        os.makedirs(extract_dir, exist_ok=True)
        with zipfile.ZipFile(zip_path) as zf:
            zf.extractall(extract_dir)
        open(marker, 'w').close()
    for path in glob.glob(os.path.join(extract_dir, '**', '*.ttf'), recursive=True):
        if '[' in os.path.basename(path):
            return path
    raise SystemExit('GSF 压缩包里没找到变量字体')


def promote_substitution_to_default(path, feature_tag='ss01', default_tag='ccmp'):
    """把 ss01 的单层 a 设为斜体面的默认（和原斜体烘焙保持完全一致）。"""
    font = TTFont(path, recalcTimestamp=False)
    if 'GSUB' not in font or not font['GSUB'].table.FeatureList:
        font.close()
        return False
    gsub = font['GSUB'].table
    records = gsub.FeatureList.FeatureRecord
    lookups = set()
    for record in records:
        if record.FeatureTag == feature_tag:
            lookups.update(record.Feature.LookupListIndex)
    if not lookups:
        font.close()
        return False
    default_index = None
    for index, record in enumerate(records):
        if record.FeatureTag != default_tag:
            continue
        default_index = index
        for lookup in sorted(lookups):
            if lookup not in record.Feature.LookupListIndex:
                record.Feature.LookupListIndex.append(lookup)
                record.Feature.LookupCount = len(record.Feature.LookupListIndex)
    if default_index is None:
        record = otTables.FeatureRecord()
        record.FeatureTag = default_tag
        record.Feature = otTables.Feature()
        record.Feature.FeatureParams = None
        record.Feature.LookupListIndex = sorted(lookups)
        record.Feature.LookupCount = len(record.Feature.LookupListIndex)
        records.append(record)
        gsub.FeatureList.FeatureCount = len(records)
        default_index = len(records) - 1
        for script_record in gsub.ScriptList.ScriptRecord:
            script = script_record.Script
            langsys = [script.DefaultLangSys] if script.DefaultLangSys else []
            langsys.extend(item.LangSys for item in script.LangSysRecord)
            for language in langsys:
                if default_index not in language.FeatureIndex:
                    language.FeatureIndex.append(default_index)
                    language.FeatureCount = len(language.FeatureIndex)
    font.save(path)
    font.close()
    return True


def subset_face(src, chars, out, limits=None, promote_italic=False):
    chars = supported_chars(src, chars)
    if not chars:
        return False
    path = src
    tmp = None
    if limits:
        font = TTFont(src, recalcTimestamp=False)
        # 只保留源字体实际拥有的轴，避免不同版本轴集略有出入时 instantiate 报错
        axes = {a.axisTag for a in font['fvar'].axes} if 'fvar' in font else set()
        use_limits = {k: v for k, v in limits.items() if k in axes}
        instancer.instantiateVariableFont(font, use_limits, inplace=True, updateFontNames=False)
        tmp = tempfile.mktemp(suffix='.ttf')
        font.save(tmp)
        path = tmp
    subset.main([path, '--text=' + ''.join(sorted(chars)), '--flavor=woff2',
                 '--output-file=' + out, '--layout-features=' + LAYOUT_FEATURES])
    if tmp and os.path.exists(tmp):
        os.remove(tmp)
    if not font_is_valid(out):
        return False
    if promote_italic:
        promote_substitution_to_default(out, 'ss01', 'ccmp')
    return True


# ---------- 主流程 ----------

def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(CACHE, exist_ok=True)
    os.makedirs(os.path.dirname(MANIFEST_JSON), exist_ok=True)
    chars = collect_chars()
    cjk = [c for c in chars if 0x2E80 <= ord(c) <= 0x9FFF]
    print(f'站点字符集: {len(chars)} 个（CJK {len(cjk)} 个）')

    # 每个条目: (family, style, weight 描述符, 输出基名, 源文件, 轴限制, 额外 CSS, 是否 ss01→ccmp)
    rules = []
    staged = []  # 先写临时名，最后统一哈希

    def add(family, style, weight, base, src, limits=None, extra='', promote=False):
        tmp = os.path.join(OUT_DIR, '_' + base + '.woff2')
        if not subset_face(src, chars, tmp, limits, promote):
            raise SystemExit(f'{base} 子集化失败（源字体一个字符都不含？）')
        staged.append((family, style, weight, base, tmp, extra))

    # 1) Inter（rsms.me，完整变量字体）
    add('InterVariable', 'normal', '100 900', 'InterVariable-normal',
        fetch('https://rsms.me/inter/font-files/InterVariable.woff2', os.path.join(CACHE, 'InterVariable.woff2')))
    add('InterVariable', 'italic', '100 900', 'InterVariable-italic',
        fetch('https://rsms.me/inter/font-files/InterVariable-Italic.woff2', os.path.join(CACHE, 'InterVariable-Italic.woff2')))

    # 2) Google Sans Flex（上游全轴字体；斜体冻结 slnt=-10 + ss01 并入 ccmp）
    gsf = fetch_gsf_ttf()
    add('Google Sans Flex', 'normal', '100 1000', 'GoogleSansFlex', gsf, {**GSF_AXIS, 'slnt': 0})
    add('Google Sans Flex', 'italic', '100 1000', 'GoogleSansFlex-italic', gsf, {**GSF_AXIS, 'slnt': -10}, promote=True)

    # 3) Encode Sans SC（分类按钮的 font-stretch 靠 wdth 轴 75–125，源必须带 wdth）
    add('Encode Sans SC', 'normal', '100 900', 'EncodeSansSC',
        google_source('Encode+Sans+SC:wdth,wght@75..125,100..900', 'normal', 'EncodeSansSC'))

    # 4) JetBrains Mono（normal + italic，代码斜体也能正常调用；不用时不下载）
    jb_css = 'JetBrains+Mono:ital,wght@0,100..800;1,100..800'
    add('JetBrains Mono', 'normal', '100 800', 'JetBrainsMono', google_source(jb_css, 'normal', 'JetBrainsMono'))
    add('JetBrains Mono', 'italic', '100 800', 'JetBrainsMono-italic', google_source(jb_css, 'italic', 'JetBrainsMono-italic'))

    # 5) Source Serif 4（正文衬线；保留原来的 size-adjust 等度量覆盖）
    serif_css = 'Source+Serif+4:ital,opsz,wght@0,8..60,200..900;1,8..60,200..900'
    add('Source Serif 4', 'normal', '200 900', 'SourceSerif4',
        google_source(serif_css, 'normal', 'SourceSerif4'), extra=SOURCE_SERIF_METRICS)
    add('Source Serif 4', 'italic', '200 900', 'SourceSerif4-italic',
        google_source(serif_css, 'italic', 'SourceSerif4-italic'), extra=SOURCE_SERIF_METRICS)

    # 6) 中文：思源黑体 / 思源宋体（全量变量字体 → 站点字符子集）
    add('Noto Sans SC', 'normal', '100 900', 'NotoSansSC',
        fetch('https://raw.githubusercontent.com/google/fonts/main/ofl/notosanssc/NotoSansSC%5Bwght%5D.ttf',
              os.path.join(CACHE, 'NotoSansSC-VF.ttf')), {'wght': (100, 900)})
    add('Noto Serif SC', 'normal', '200 900', 'NotoSerifSC',
        fetch('https://raw.githubusercontent.com/google/fonts/main/ofl/notoserifsc/NotoSerifSC%5Bwght%5D.ttf',
              os.path.join(CACHE, 'NotoSerifSC-VF.ttf')), {'wght': (200, 900)})

    # 清掉上一轮遗留的字体文件
    for stale in glob.glob(os.path.join(OUT_DIR, '*.woff2')):
        if os.path.basename(stale).startswith('_'):
            continue  # ????????????????????
        os.remove(stale)

    manifest = {}
    css_rules = []
    total = 0
    for family, style, weight, base, tmp, extra in staged:
        data = open(tmp, 'rb').read()
        os.remove(tmp)
        digest = hashlib.sha256(data).hexdigest()[:8]
        name = f'{base}.{digest}.woff2'
        with open(os.path.join(OUT_DIR, name), 'wb') as fh:
            fh.write(data)
        cmap_codes = font_cmap_codes(os.path.join(OUT_DIR, name))
        manifest[base] = '/fonts/site/' + name
        css_rules.append((family, style, weight, name, cmap_codes, extra))
        total += len(data)
        print(f'  {name:40} {len(data)/1024:7.1f} KB ({len(cmap_codes)} chars)')

    # 预加载清单（FontFaces.astro 用）
    manifest['CatNotoSC'] = '/fonts/CatNotoSC-VF.woff2'
    with open(MANIFEST_JSON, 'w', encoding='utf-8', newline='\n') as fh:
        import json
        json.dump(manifest, fh, ensure_ascii=False, indent=2)
        fh.write('\n')

    lines = [
        '/* 由 scripts/build-fonts.py 生成，请勿手改。',
        '   每个 face 都带 unicode-range（取自子集字体真实 cmap）：用到的字符才会下载这个文件。 */',
        ":root {",
        "\t--font-google-sans-flex: 'Google Sans Flex';",
        "\t--font-encode-sans-sc: 'Encode Sans SC';",
        "}",
    ]
    for family, style, weight, name, cmap_codes, extra in css_rules:
        lines.append('@font-face {')
        lines.append(f"\tfont-family: '{family}';")
        lines.append(f'\tfont-style: {style};')
        lines.append(f'\tfont-weight: {weight};')
        lines.append('\tfont-display: swap;')
        if extra:
            lines.append(f'\t{extra}')
        lines.append(f"\tsrc: url('/fonts/site/{name}') format('woff2');")
        lines.append(f'\tunicode-range: {to_ranges(cmap_codes)};')
        lines.append('}')
    with open(CSS_OUT, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write('\n'.join(lines) + '\n')

    print(f'\n写入 {CSS_OUT}')
    print(f'写入 {MANIFEST_JSON}')
    print(f'字体合计 {total/1024:.1f} KB / {len(css_rules)} 个文件')


if __name__ == '__main__':
    main()
