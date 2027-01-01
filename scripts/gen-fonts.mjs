/**
 * 从 MyStatic 的共享字体清单（src/vendor/fonts.manifest.json）生成本站的 @font-face 与 preload 清单。
 * 字体全部是全量分片（西文按 script、中文按全字库分片），托管在 static.ethan929.com；
 * 页面用到哪个字符，浏览器才按 unicode-range 下载对应分片——不再需要按站点字符集子集化。
 *
 * 用法：node scripts/gen-fonts.mjs（predev / prebuild 会自动跑）
 */
import { readFileSync, writeFileSync, mkdirSync, existsSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const MANIFEST = join(ROOT, 'src', 'vendor', 'fonts.manifest.json');
const CSS_OUT = join(ROOT, 'src', 'styles', 'fonts.generated.css');
const PRELOAD_OUT = join(ROOT, 'src', 'generated', 'fonts.json');

const FAMILIES = [
  'Inter', 'Google Sans Flex', 'Encode Sans SC', 'Source Serif 4', 'JetBrains Mono',
  'Noto Sans SC', 'Noto Serif SC',
];
// 站内 CSS 的 --font-inter 是 'InterVariable'，@font-face 仍用这个名字，现有样式一行不用改
const FAMILY_MAP = { Inter: 'InterVariable' };
// 正文衬线按这套度量调过版（换掉会改变行盒高度），原样保留
const EXTRA = {
  'Source Serif 4': 'size-adjust:110%;ascent-override:94.18%;descent-override:30.45%;line-gap-override:0%;',
};
const PRELOAD = {
  // FontFaces.astro 用到的三个键
  GoogleSansFlex: { family: 'Google Sans Flex', style: 'normal' },
  'InterVariable-normal': { family: 'Inter', style: 'normal' },
  CatNotoSC: null, // 站点专属小字体，留在本地 /fonts/CatNotoSC-VF.woff2
};

if (!existsSync(MANIFEST)) throw new Error('缺少 src/vendor/fonts.manifest.json：先运行 npm run sync:static（或构建 MyStatic）');
const manifest = JSON.parse(readFileSync(MANIFEST, 'utf8'));

function urHas(range, cp) {
  if (!range) return true;
  for (const part of range.split(',')) {
    const t = part.trim();
    if (!t.startsWith('U+')) continue;
    const r = t.slice(2);
    if (r.includes('-')) {
      const [a, b] = r.split('-');
      if (parseInt(a, 16) <= cp && cp <= parseInt(b, 16)) return true;
    } else if (parseInt(r, 16) === cp) return true;
  }
  return false;
}

function pickLatin(family, style) {
  const faces = manifest.faces.filter((f) => f.family === family && f.style === style);
  return faces.find((f) => urHas(f.unicodeRange, 0x20) && urHas(f.unicodeRange, 0x7e))
    || faces.find((f) => urHas(f.unicodeRange, 0x41));
}

const faces = manifest.faces.filter((f) => FAMILIES.includes(f.family));
const lines = [
  '/* 由 scripts/gen-fonts.mjs 从 MyStatic fonts.manifest.json 生成，请勿手改。',
  '   全量字体分片（含希腊/西里尔/拉丁扩展与中文全字库），每个 face 都带 unicode-range：按需下载。 */',
  ':root {',
  "\t--font-google-sans-flex: 'Google Sans Flex';",
  "\t--font-encode-sans-sc: 'Encode Sans SC';",
  '}',
];
for (const f of faces) {
  const family = FAMILY_MAP[f.family] || f.family;
  lines.push('@font-face {');
  lines.push(`\tfont-family: '${family}';`);
  lines.push(`\tfont-style: ${f.style};`);
  lines.push(`\tfont-weight: ${f.weight};`);
  lines.push('\tfont-display: swap;');
  if (EXTRA[f.family]) lines.push(`\t${EXTRA[f.family]}`);
  lines.push(`\tsrc: url('${f.url}') format('woff2');`);
  if (f.unicodeRange) lines.push(`\tunicode-range: ${f.unicodeRange};`);
  lines.push('}');
}
mkdirSync(dirname(CSS_OUT), { recursive: true });
writeFileSync(CSS_OUT, lines.join('\n') + '\n');

const preload = {};
for (const [key, spec] of Object.entries(PRELOAD)) {
  if (!spec) {
    preload[key] = '/fonts/CatNotoSC-VF.woff2';
    continue;
  }
  const f = pickLatin(spec.family, spec.style);
  if (!f) throw new Error(`清单里找不到 preload 字体：${spec.family} ${spec.style}`);
  preload[key] = f.url;
}
mkdirSync(dirname(PRELOAD_OUT), { recursive: true });
writeFileSync(PRELOAD_OUT, `${JSON.stringify(preload, null, 2)}\n`);
console.log(`✓ 字体声明 ${faces.length}/${manifest.faces.length} faces -> src/styles/fonts.generated.css；preload -> src/generated/fonts.json`);
