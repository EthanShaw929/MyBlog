/**
 * 构建前准备：把 KaTeX 自托管资源从 node_modules 搬进 public/katex/<version>/，
 * 并清掉旧版字体脚本遗留的目录/清单。
 *
 * 站点字体（Inter / GSF / Encode Sans SC / JetBrains Mono / Source Serif 4 / 思源黑体宋体）
 * 由 scripts/build-fonts.py 生成并提交在 public/fonts/site/，构建期只校验，不在这里现算。
 */
import { existsSync, mkdirSync, readdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const ROOT = new URL('..', import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, '$1');

// 旧字体脚本遗留的产物：不再使用，清掉避免被 public/ 自动复制进产物
rmSync(join(ROOT, 'public/fonts/cjk'), { recursive: true, force: true });
rmSync(join(ROOT, 'public/fonts/inter'), { recursive: true, force: true });
rmSync(join(ROOT, 'public/fonts/gsf'), { recursive: true, force: true });
rmSync(join(ROOT, 'src/generated/cjk-fonts.json'), { force: true });
rmSync(join(ROOT, 'src/generated/inter-fonts.json'), { force: true });
rmSync(join(ROOT, 'src/generated/gsf-italic.json'), { force: true });

// KaTeX：把 node_modules 里的 katex.min.css + 字体搬进 public/katex/<version>/
// 页面里不请求 cdn.jsdelivr.net
// ⚠️ 目录名带 katex 版本号（升级时是新 URL，可安全 immutable 缓存）
// ⚠️ 只搬 woff2：浏览器按 src 列表顺序取第一个支持的格式
const KATEX_SRC = join(ROOT, 'node_modules/katex/dist');
if (!existsSync(KATEX_SRC)) {
  throw new Error('找不到 node_modules/katex/dist（katex 是不是没装？）');
}
const katexVersion = JSON.parse(readFileSync(join(ROOT, 'node_modules/katex/package.json'), 'utf8')).version;
const katexOut = join(ROOT, 'public/katex', katexVersion);
rmSync(join(ROOT, 'public/katex'), { recursive: true, force: true });
mkdirSync(join(katexOut, 'fonts'), { recursive: true });
writeFileSync(join(katexOut, 'katex.min.css'), readFileSync(join(KATEX_SRC, 'katex.min.css')));
let katexBytes = 0;
let katexFonts = 0;
for (const name of readdirSync(join(KATEX_SRC, 'fonts'))) {
  if (!name.endsWith('.woff2')) continue;
  const data = readFileSync(join(KATEX_SRC, 'fonts', name));
  writeFileSync(join(katexOut, 'fonts', name), data);
  katexBytes += data.length;
  katexFonts++;
}
mkdirSync(join(ROOT, 'src/generated'), { recursive: true });
writeFileSync(
  join(ROOT, 'src/generated/katex.json'),
  JSON.stringify({ css: `/katex/${katexVersion}/katex.min.css`, version: katexVersion }, null, 2) + '\n'
);
console.log(`✓ KaTeX ${katexVersion} 自托管：${katexFonts} 个 woff2 / ${(katexBytes / 1024).toFixed(0)} KB → /katex/${katexVersion}/`);
