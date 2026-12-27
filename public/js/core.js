// 站点专属：同步赞赏码图片
function syncThemeAssets(theme) {
    const isDark = theme === 'dark';
    document.querySelectorAll('.support-qr').forEach((img) => {
        const wanted = isDark ? img.dataset.srcDark : img.dataset.srcLight;
        if (wanted && img.getAttribute('src') !== wanted) img.setAttribute('src', wanted);
    });
}

// 空闲时把另一种主题的赞赏码也抓下来，气泡开着切主题就不会再闪一下空白
function prefetchQrVariant() {
    const img = document.querySelector('.support-qr');
    if (!img) return;
    const other = document.documentElement.getAttribute('data-theme') === 'dark'
        ? img.dataset.srcLight
        : img.dataset.srcDark;
    if (!other) return;
    const idle = window.requestIdleCallback || function (fn) { setTimeout(fn, 1200); };
    idle(function () { new Image().src = other; });
}
document.addEventListener('DOMContentLoaded', prefetchQrVariant);

// public/js/core.js

// 2. 纯正文标题锚点生成与平滑跳转（精准排除首页卡片标题）
function initHeadingAnchors() {
    // ⚡️ 核心修复：添加 :not(.post-title-link h3)，让 JS 彻底忽略首页卡片里的 h3
    // 吐槽信息流（/ramblings）：正文直接排在卡片里 ⇒ 标题不要锚点、也不要可点光标
    if (document.querySelector('.rants-wrapper')) return;
    const headings = document.querySelectorAll('.typography-body:not(.editor-prose) h1:not(.post-title-link h1), .typography-body:not(.editor-prose) h2:not(.post-title-link h2), .typography-body:not(.editor-prose) h3:not(.post-title-link h3), .typography-body:not(.editor-prose) h4:not(.post-title-link h4), .typography-body:not(.editor-prose) h5:not(.post-title-link h5), .typography-body:not(.editor-prose) h6:not(.post-title-link h6)');
    
    headings.forEach((heading) => {
        // 如果 Markdown 生成时没有带 id，根据文字自动生成一个标准的 id 锚点
        if (!heading.id) {
            heading.id = heading.textContent.trim().toLowerCase().replace(/\s+/g, '-');
        }
        heading.style.cursor = 'pointer';
        heading.addEventListener('click', () => {
            const id = heading.id;
            history.pushState(null, '', `#${id}`);
            heading.scrollIntoView({ behavior: 'smooth' });
        });
    });
}
// 3. 页面加载完成后自动运行
document.addEventListener('DOMContentLoaded', initHeadingAnchors);
