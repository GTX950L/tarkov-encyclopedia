/* ==========================================================================
   界面增强（v1.162.0）：首页搜索入口、全局「/」快捷键、阅读进度条
   --------------------------------------------------------------------------
   三件事都只依赖站内已有的 DOM / 主题搜索按钮，不改主题结构与数据：

     1. `[data-tk-search]`（首页 Hero 的搜索框）→ 触发页头搜索按钮；
        Material 的搜索面板由主题脚本接管，这里只负责「点一下按钮」。
     2. 全局 `/` 快捷键 → 同上；正在输入框 / 可编辑区域里时不拦截，
        避免读者在搜索框或进度输入里打斜杠时被抢走。
     3. 阅读进度条（`.tk-readbar`）→ 吸附在视口顶部 2px；内容不足一屏时
        隐藏，首页与短页不显示。用 rAF 节流，滚动时只写 transform。

   三条约束：
     · 只在 `document$` 导航后重置进度，不重建监听器（一次性委托）；
     · 不读 localStorage、不发请求 —— 只是视觉与入口；
     · 尊重 `prefers-reduced-motion`：进度条不做过渡，只更新宽度。
   ========================================================================== */

(function () {
  "use strict";

  var bar = null;
  var barFill = null;
  var ticking = false;
  var listening = false;

  function searchButton() {
    return document.querySelector(".md-search__button");
  }

  function openSearch() {
    var btn = searchButton();
    if (!btn) return;
    btn.click();
  }

  function isEditable(el) {
    if (!el) return false;
    var tag = el.tagName;
    return tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT" || el.isContentEditable;
  }

  function onKeydown(e) {
    if (e.key !== "/" || e.ctrlKey || e.metaKey || e.altKey) return;
    if (isEditable(e.target)) return;
    var btn = searchButton();
    if (!btn) return;
    e.preventDefault();
    btn.click();
  }

  function onClick(e) {
    var trigger = e.target && e.target.closest ? e.target.closest("[data-tk-search]") : null;
    if (!trigger) return;
    e.preventDefault();
    openSearch();
  }

  function ensureBar() {
    if (bar && document.body.contains(bar)) return;
    bar = document.createElement("div");
    bar.className = "tk-readbar";
    bar.setAttribute("aria-hidden", "true");
    barFill = document.createElement("span");
    bar.appendChild(barFill);
    document.body.appendChild(bar);
  }

  function updateProgress() {
    ticking = false;
    if (!bar) return;
    var doc = document.documentElement;
    var max = doc.scrollHeight - window.innerHeight;
    if (max < 240) {
      bar.classList.remove("is-on");
      return;
    }
    var y = window.scrollY || doc.scrollTop || 0;
    var ratio = Math.max(0, Math.min(1, y / max));
    barFill.style.transform = "scaleX(" + ratio.toFixed(4) + ")";
    if (ratio > 0.004 && ratio < 0.996) bar.classList.add("is-on");
    else bar.classList.remove("is-on");
  }

  function requestProgress() {
    if (ticking) return;
    ticking = true;
    window.requestAnimationFrame(updateProgress);
  }

  function init() {
    ensureBar();
    updateProgress();
    if (!listening) {
      listening = true;
      document.addEventListener("keydown", onKeydown);
      document.addEventListener("click", onClick);
      window.addEventListener("scroll", requestProgress, { passive: true });
      window.addEventListener("resize", requestProgress, { passive: true });
    }
  }

  if (window.document$ && typeof window.document$.subscribe === "function") {
    window.document$.subscribe(init);
  } else if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
