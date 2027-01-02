/**
 * 构建站内搜索索引（MiniSearch 数据源）。
 *
 * 从 Astro 构建产物里只抽取带 data-search-body 的文章页正文，生成：
 *   dist/search-index/zh.json
 *   dist/search-index/en.json
 * 每篇文档结构：{ id, url, title, content }
 *
 * 注意：
 * - 只收已发布的非吐槽文章（Layout 只给这类页面挂 data-search-body）；
 * - 跳过带 data-search-ignore 的块（版权卡片、支持按钮、音乐卡片、谱面等）；
 * - 不往正文里塞任何零宽字符 / 分隔符，中文分词在查询端做。
 */
import { readFileSync, writeFileSync, readdirSync, mkdirSync, rmSync } from 'node:fs';
import { join, relative, resolve, sep } from 'node:path';
import { parse } from 'parse5';

const DIST = resolve(process.argv[2] || 'dist');
const OUT = join(DIST, 'search-index');

const SKIP_TAGS = new Set(['script', 'style', 'svg', 'noscript', 'template']);
const BLOCK_TAGS = new Set([
    'p', 'div', 'section', 'article', 'aside', 'header', 'footer', 'main',
    'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li', 'ul', 'ol', 'dl', 'dt', 'dd',
    'blockquote', 'pre', 'table', 'thead', 'tbody', 'tr', 'td', 'th',
    'figure', 'figcaption', 'hr', 'br',
]);

function hasAttr(node, name) {
    return Array.isArray(node.attrs) && node.attrs.some((a) => a.name === name);
}

function getAttr(node, name) {
    const attr = Array.isArray(node.attrs) && node.attrs.find((a) => a.name === name);
    return attr ? attr.value : '';
}

function hasClass(node, className) {
    return getAttr(node, 'class').split(/\s+/).includes(className);
}

function findNode(node, predicate) {
    if (!node) return null;
    if (predicate(node)) return node;
    for (const child of node.childNodes || []) {
        const found = findNode(child, predicate);
        if (found) return found;
    }
    return null;
}

function textContent(node) {
    if (!node) return '';
    if (node.nodeName === '#text') return node.value || '';
    return (node.childNodes || []).map(textContent).join('');
}

function extractContent(node, out = []) {
    if (!node) return out;
    if (node.nodeName === '#text') {
        out.push(node.value || '');
        return out;
    }
    if (node.nodeName === '#comment') return out;
    const tag = node.tagName;
    if (SKIP_TAGS.has(tag) || hasAttr(node, 'data-search-ignore')) return out;
    if (tag === 'br') {
        out.push(' ');
        return out;
    }
    const isBlock = BLOCK_TAGS.has(tag);
    if (isBlock) out.push(' ');
    for (const child of node.childNodes || []) extractContent(child, out);
    if (isBlock) out.push(' ');
    return out;
}

function docUrl(file) {
    const rel = relative(DIST, file).split(sep).join('/');
    if (rel === 'index.html') return '/';
    return '/' + rel.replace(/(^|\/)index\.html$/, '$1');
}

const docs = { zh: [], en: [] };
let htmlCount = 0;

function walk(dir) {
    for (const entry of readdirSync(dir, { withFileTypes: true })) {
        const p = join(dir, entry.name);
        if (entry.isDirectory()) walk(p);
        else if (entry.name.endsWith('.html')) processFile(p);
    }
}

function processFile(file) {
    htmlCount++;
    const html = readFileSync(file, 'utf8');
    if (!html.includes('data-search-body')) return;
    const document = parse(html);
    const htmlNode = findNode(document, (n) => n.tagName === 'html');
    const bodyNode = findNode(document, (n) => n.tagName === 'body');
    if (!bodyNode || !hasAttr(bodyNode, 'data-search-body')) return;

    const lang = /^en/i.test(getAttr(htmlNode, 'lang') || '') ? 'en' : 'zh';
    const titleNode = findNode(document, (n) => n.tagName === 'h1');
    const title = textContent(titleNode).replace(/\s+/g, ' ').trim();
    const postBody = findNode(document, (n) => hasClass(n, 'post-body'));
    if (!title || !postBody) return;

    const content = extractContent(postBody).join('').replace(/\s+/g, ' ').trim();
    const url = docUrl(file);
    docs[lang].push({ id: url, url, title, content });
}

walk(DIST);

rmSync(OUT, { recursive: true, force: true });
mkdirSync(OUT, { recursive: true });
for (const lang of ['zh', 'en']) {
    const json = JSON.stringify(docs[lang]);
    writeFileSync(join(OUT, `${lang}.json`), json);
    console.log(`✓ search index ${lang}: ${docs[lang].length} docs, ${(Buffer.byteLength(json) / 1024).toFixed(1)} KB`);
}
console.log(`✓ MiniSearch 索引已生成（扫描 ${htmlCount} 个 HTML）`);
