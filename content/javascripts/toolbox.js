/* ==========================================================================
   工具箱入口（界面与结构升级）
   --------------------------------------------------------------------------
   要解决的问题：站点的互动能力已经很完整 ——
     · 「我的进度」：任务 / 剧情章节 / 物品 / 藏身处四条轨，任务按前置反推
     · 「任务图鉴」：504 个任务逐条 + 按条件筛选器
     · 「赛季特质模拟器」：34 张卡的点数市场与互斥校验
     · 「物品图鉴」：4,979 件全量物品，检索 / 筛选 / 商人价
     · 「配方速查」：214 条制作 + 855 条交换配方
     · 「术语速查」：全称 / 缩写 / 社区俗称三向可查
     · 「交互地图」：矢量底图 + 任务目标区域，读「我的进度」筛「只看未完成」
     · 「护甲穿透计算器」：穿深 × 甲等 × 耐久 → 穿透概率与临界耐久（页内）
     · 「跳蚤手续费计算器」：手续费、到手价与费率最低点（页内）
     · 「比特币矿场计算器」：出币速率、日产与回本周期（页内）
   但这些工具此前**只在自己那一页出现** —— 首页只提了其中三个，其余一百多页
   更是没有任何入口。也就是说：工具是有的，但事实上被埋住了。

   本脚本负责四处「用工具」的入口：

     1. **全站工具菜单**（页头，任意页 ≤1 次点击到任一工具） ← 本次升级为下拉菜单
     2. 首页「读 / 用」双轨卡的数字回填（HTML 在 content/README.md 里手写）
     3. 首页「工具箱」区块的数字回填
     4. 任务图鉴工具条（quests/index.md 的 #tk-toolstrip 挂载点）

   三条边界：

     · **数字口径只有一处来源**：直接调 progress.js 暴露的
       window.TarkovProgress.count()（＝当前模式下**手动标过**的已完成数，
       不含推断 —— 与进度页顶栏「已标记 N / 总数」同一口径），
       不自己解析 localStorage：两处各读一遍必然漂。API 缺失（脚本被拦截 /
       隐私模式禁用 localStorage）时保留静态文案，不报错、不空白。

     · **工具清单里不写「共 N 条」这类计数**。站点首页的规模数字由
       scripts/gen_home_stats.py 生成、并由 check_entries.py 复算比对，
       是**唯一一处**；在这里再写一遍就会出现第二个会漂的数字源。
       菜单里只描述「这个工具是干什么的」。

     · **不介入其余页面**：只有检测到挂载点或首页元素时才渲染内容；
       页头菜单是唯一全站元素（与面包屑、搜索提示同类）。

   ⚠️ **菜单必须每次换页自动收起。** Material 的 instant 导航在有些情况下
   会**保留页头节点**（不整块替换），于是「在本页展开菜单 → 点链接跳走 →
   新页面菜单还是展开的」。所以 render() 第一件事是 closeMenu()。

   接入方式与站内其他脚本一致：挂 Material 的 document$，instant 换页后
   重新执行；页头节点可能被整块替换，所以每次都重挂、并先查重。
   ========================================================================== */

(function () {
  "use strict";

  var MENU = "tk-toolmenu";

  /* 工具清单（唯一一份，菜单与页内提示共用）。
     ⚠️ 这里**不写计数** —— 见文件头「三条边界」第二条。
     ⚠️ 这里也**不放图标**。第一版给每个工具配了一个几何符号当标记列，
     在 12px 下它们退化成一排看不出区别的小方块；而站内已经有一张
     「图标语义表」（content/template.md），新增字形要同一批回表登记 ——
     为了一个装饰性标记去走那道流程不划算。工具箱的语义由页头那个 🧰 承担，
     行内只留「粗体名称 + 灰色说明」，反而更好扫。 */
  var TOOLS = [
    { slug: "tools/", name: "工具箱总览", desc: "全部工具按场景一站直达" },
    { slug: "ops/", name: "作战台", desc: "选图 → 剩余任务 → 勾目标 → 定位" },
    { slug: "quests/progress/", name: "我的进度", desc: "任务 · 剧情 · 物品 · 藏身处，任务按前置反推" },
    { slug: "quests/", name: "任务图鉴", desc: "逐条要求与奖励，可按条件筛选" },
    { slug: "maps/", name: "交互地图", desc: "矢量底图 + 任务目标区域，可读「我的进度」筛只看未完成" },
    { slug: "quests/item-lookup/", name: "物品反查", desc: "一次判一批：手上这个要不要留" },
    { slug: "entries/season-modifiers/", name: "赛季特质模拟器", desc: "点选构筑，互斥与点数当场校验" },
    { slug: "catalog/", name: "物品图鉴", desc: "全站物品检索、属性与商人价" },
    { slug: "docs/recipes/", name: "配方速查", desc: "制作与交换配方查询" },
    { slug: "docs/glossary/", name: "术语与黑话", desc: "全称 / 缩写 / 社区俗称三向查" },
    { slug: "docs/mechanics/", name: "机制速查表", desc: "一页看懂所有核心规则" },
    /* 两个计算器是**页内工具**（挂在条目里，不是独立页），所以这里带锚点 ——
       带锚点进页面会自动滚到工具那一段，不必让读者再找一遍。 */
    { slug: "entries/ballistics/#pen-calc", name: "护甲穿透计算器", desc: "穿深 × 甲等 × 耐久 → 穿透概率与临界耐久" },
    { slug: "entries/flea-pricing/#flea-calc", name: "跳蚤手续费计算器", desc: "手续费、到手价与费率最低点" },
    { slug: "entries/hideout-modules/#tk-mining-calc", name: "比特币矿场计算器", desc: "出币速率、日产与回本周期" }
  ];

function siteRoot() {
    /* 优先用 toolbox.js 在首次整页加载时算好并公布的站点根，不要每次现算。
       Material 的 instant navigation 换页时会重建 <script> 元素，重建后的
       .src 按【换页前】的地址解析，得出 <根>/quests/javascripts/toolbox.js
       这种错路径 —— 于是所有「换页之后才算 siteRoot()」的代码都拼出 404 地址。

       实测（2026-10-10）：从任务图鉴总览点「台词」入口进任务详情页，注入的脚本
       请求到了 /quests/javascripts/quest-detail.js（404），页面永远停在静态
       占位文案上，而控制台一个错都不报。

       fallback 保留原写法，供 toolbox.js 自己首次计算时使用。 */
    if (window.__tkRoot) return window.__tkRoot;
    var s = document.querySelector('script[src*="toolbox.js"]');
    if (!s || !s.src) return "";
    return s.src.replace(/javascripts\/[^/]*$/, "");
  }

  /* ⚠️ **必须在这里、也就是脚本执行时刻算一次并公布给全站**。
     这一刻是首次整页加载，<script> 的 .src 一定解析正确；
     换页之后再去查同一个标签就会拿到错路径（原因见上面 siteRoot 的注释）。
     其它脚本的 siteRoot() 都会优先读 window.__tkRoot。 */
  window.__tkRoot = siteRoot();

  function boardUrl() { return siteRoot() + "quests/progress/"; }

  /* 进度摘要；API 或数据缺失时返回空串（调用方保留静态文案）。 */
  function statText() {
    var api = window.TarkovProgress;
    if (!api || typeof api.count !== "function") return "";
    var done;
    try { done = api.count(); } catch (e) { return ""; }
    if (!done) return "";
    /* 任务总数**不写死**：优先 manifest，其次任务图（都是生成物），
       都没有就只报已记录数 —— 写死一个数会在下次重抓时悄悄漂。 */
    var total = 0;
    var mf = window.TARKOV_PROGRESS_MANIFEST;
    var g = window.TARKOV_QUEST_GRAPH;
    if (mf && mf.total) total = mf.total;
    else if (g && g.total) total = g.total;
    return total ? "已记录 " + done + " / " + total + " 个任务"
                 : "已记录 " + done + " 个任务";
  }

  /* --------------------------------------------------------------------------
     1. 全站工具菜单（页头）
     -------------------------------------------------------------------------- */

  var menuBtn = null;
  var menuPanel = null;

  function menuIsOpen() {
    return !!(menuPanel && !menuPanel.hidden);
  }

  function closeMenu() {
    if (!menuPanel || menuPanel.hidden) {
      if (menuBtn) menuBtn.setAttribute("aria-expanded", "false");
      return;
    }
    menuPanel.hidden = true;
    if (menuBtn) {
      menuBtn.setAttribute("aria-expanded", "false");
      menuBtn.classList.remove(MENU + "__btn--open");
    }
  }

  function openMenu() {
    if (!menuPanel) return;
    menuPanel.hidden = false;
    if (menuBtn) {
      menuBtn.setAttribute("aria-expanded", "true");
      menuBtn.classList.add(MENU + "__btn--open");
    }
  }

  /* 只在第一次安装全局监听（instant 换页会重放脚本，不查重就会叠加监听器）。 */
  var listenersInstalled = false;
  function installGlobalListeners() {
    if (listenersInstalled) return;
    listenersInstalled = true;

    document.addEventListener("click", function (e) {
      if (!menuIsOpen()) return;
      var host = document.querySelector("." + MENU);
      if (host && e.target && host.contains(e.target)) return;
      closeMenu();
    }, true);

    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && menuIsOpen()) {
        closeMenu();
        if (menuBtn && typeof menuBtn.focus === "function") menuBtn.focus();
      }
    });

    /* 视口变化时收起：窄屏下面板是接近全宽的浮层，转屏后位置会错 */
    window.addEventListener("resize", closeMenu);
  }

  function mountHeader() {
    var inner = document.querySelector(".md-header__inner");
    if (!inner || inner.querySelector("." + MENU)) return;
    if (inner.querySelector(".tk-headtool")) return;   // 旧版节点（换页缓存），不重复挂

    installGlobalListeners();

    var host = document.createElement("div");
    host.className = MENU;

    var btn = document.createElement("button");
    btn.type = "button";
    btn.className = MENU + "__btn";
    btn.setAttribute("aria-haspopup", "true");
    btn.setAttribute("aria-expanded", "false");
    btn.setAttribute("aria-controls", MENU + "-panel");
    btn.setAttribute("aria-label", "工具箱：我的进度、任务图鉴、模拟器、图鉴、配方、术语与三个计算器");
    btn.title = "工具箱（本地保存，无需登录）";

    var ic = document.createElement("span");
    ic.className = MENU + "__ic";
    ic.setAttribute("aria-hidden", "true");
    ic.textContent = "🧰";
    btn.appendChild(ic);

    var tx = document.createElement("span");
    tx.className = MENU + "__tx";
    tx.textContent = "工具箱";
    btn.appendChild(tx);

    var car = document.createElement("span");
    car.className = MENU + "__caret";
    car.setAttribute("aria-hidden", "true");
    car.textContent = "▾";
    btn.appendChild(car);

    host.appendChild(btn);

    var panel = document.createElement("div");
    panel.className = MENU + "__panel";
    panel.id = MENU + "-panel";
    panel.hidden = true;

    var head = document.createElement("div");
    head.className = MENU + "__head";
    var hl = document.createElement("b");
    hl.textContent = "工具箱";
    head.appendChild(hl);
    var hb = document.createElement("span");
    hb.className = MENU + "__badge";
    var st = statText();
    hb.textContent = st || "离线可用 · 无需登录";
    head.appendChild(hb);
    panel.appendChild(head);

    for (var i = 0; i < TOOLS.length; i++) {
      var t = TOOLS[i];
      var a = document.createElement("a");
      a.className = MENU + "__item";
      a.href = siteRoot() + t.slug;
      var at = document.createElement("span");
      at.className = MENU + "__name";
      at.textContent = t.name;
      a.appendChild(at);
      var ad = document.createElement("span");
      ad.className = MENU + "__desc";
      ad.textContent = t.desc;
      a.appendChild(ad);
      panel.appendChild(a);
    }

    host.appendChild(panel);

    btn.addEventListener("click", function (e) {
      e.stopPropagation();
      if (menuIsOpen()) closeMenu(); else openMenu();
    });

    /* 插在搜索之前：页头右侧从右往左是 主题切换 / 搜索 / 徽标，
       菜单贴在搜索左边 = 视觉上「行动入口都在这一簇」。 */
    var search = inner.querySelector(".md-search");
    if (search) inner.insertBefore(host, search);
    else inner.appendChild(host);

    menuBtn = btn;
    menuPanel = panel;
  }

  /* --------------------------------------------------------------------------
     2/3. 首页：把进度数字填进 [data-tk-toolstat]
        （无数据时保留 HTML 里的静态文案，不替换成「已记录 0」——
          对第一次来的人，「任务 · 剧情 · 物品 · 藏身处」说明这卡是干什么的，
          「已记录 0」什么都不说明。）
     -------------------------------------------------------------------------- */

  function fillHome() {
    var hosts = document.querySelectorAll("[data-tk-toolstat]");
    if (!hosts.length) return;
    var s = statText();
    if (!s) return;
    for (var i = 0; i < hosts.length; i++) hosts[i].textContent = s;
  }

  /* --------------------------------------------------------------------------
     4. 任务图鉴工具条（总览页）
     -------------------------------------------------------------------------- */

  function mountToolstrip() {
    var host = document.getElementById("tk-toolstrip");
    if (!host || host.firstElementChild) return;

    var strip = document.createElement("div");
    strip.className = "tk-toolstrip";

    var ic = document.createElement("span");
    ic.className = "tk-toolstrip__ic";
    ic.setAttribute("aria-hidden", "true");
    ic.textContent = "🧰";
    strip.appendChild(ic);

    var tx = document.createElement("span");
    tx.className = "tk-toolstrip__tx";
    var b = document.createElement("b");
    b.textContent = "看任务时顺手记进度：";
    tx.appendChild(b);
    tx.appendChild(document.createTextNode(
      "任务、需求物品与藏身处模块都能勾选，按前置自动反推 —— 进度只存在本机浏览器。"));
    strip.appendChild(tx);

    var s = statText();
    if (s) {
      var stat = document.createElement("span");
      stat.className = "tk-toolstrip__stat";
      stat.textContent = s;
      strip.appendChild(stat);
    }

    var cta = document.createElement("a");
    cta.className = "tk-toolstrip__cta";
    cta.href = boardUrl();
    cta.textContent = "打开我的进度";
    strip.appendChild(cta);

    host.appendChild(strip);
  }

  /* --------------------------------------------------------------------------
     5. 按需注入的页面工具（本体都只在各自那一页加载）
        本文件是全站加载的入口脚本，所以这里只做「发现挂载点 → 注入本体」：
          · 赛季特质模拟器（season-modifiers 页）
          · 配方速查表（docs/recipes 页）
          · 物品图鉴（catalog/ 下的 16 页）
          · 任务筛选器（quests/index 页）
          · 护甲穿透计算器（entries/ballistics 页）
          · 跳蚤手续费计算器（entries/flea-pricing 页）
          · 比特币矿场计算器（entries/hideout-modules 页）
        instant 换页回到这些页面时，本体脚本已在内，它们自己的 document$
        订阅会负责重新挂载。

         ⚠️ **每个工具一个独立的注入标记**。用同一个标记管两个工具，第二个
         就永远不会被注入（一个全局变量只能表示「已注入过一次」）。
     -------------------------------------------------------------------------- */

  function injectScript(file) {
    var url = siteRoot() + "javascripts/" + file;
    if (!url || url.indexOf("javascripts/") === 0) return;
    var sc = document.createElement("script");
    sc.src = url;
    document.head.appendChild(sc);
  }

  var plannerInjected = false;
  var recipesInjected = false;
  var filterInjected = false;
  var itemsInjected = false;
  var catalogInjected = false;
  var itemPageInjected = false;
  var questPageInjected = false;
  var treePageInjected = false;
  var ballisticsCalcInjected = false;
  var fleaCalcInjected = false;
  var miningCalcInjected = false;

  /* ⚠️ **「注入脚本」与「换页后重新挂载」是两件事，不能混为一谈。**
     injectScript 是异步的（新建 <script> 再 appendChild）；而 Material 的
     instant navigation 一次换页会**多次**换入内容。实测（2026-10-10）：
     从 /quests/ 点 💬 跳到 /quests/quest/?id=… 时，quest-detail.js **确实注入了**，
     但它的 boot() 恰好跑在某两次内容换入的**间隙**里 —— 那一刻
     `#tk-quest-page` 还不在 DOM 中，boot() 第一行 `if (!host) return` 直接返回，
     此后**再没有任何人叫它**，页面就永远停在静态占位文案上。

     最坑的是它**一个错都不报**：脚本注入了、脚本也执行了、URL 也对，
     只是内容没渲染 —— 只有量 DOM 才看得出来。

     所以注入过之后，**每次换页都要再叫一次各本体的 boot**。
     本体把入口挂到 `window.__tkBoot*`，这里统一回调（幂等：boot 自己会
     重新读地址参数并重渲染，重复调用没有副作用）。 */
  function remount() {
    if (questPageInjected && document.getElementById("tk-quest-page")
        && typeof window.__tkQuestBoot === "function") {
      window.__tkQuestBoot();
    }
    if (itemPageInjected && document.getElementById("tk-item-page")
        && typeof window.__tkBootItem === "function") {
      window.__tkBootItem();
    }
    /* 任务全景图：注入异步、换页多次 —— 同上面两条，每次换页叫一次 boot
       （幂等：挂载点上的 data-tkMounted 挡第二次渲染）。 */
    if (treePageInjected && document.getElementById("tk-quest-tree")
        && typeof window.__tkBootTree === "function") {
      window.__tkBootTree();
    }
    /* 两个计算器同理：注入是异步的，而 instant 换页会多次换入内容 ——
       注入的时机可能落在两次换入的间隙里，那一刻挂载点还不在 DOM 中。
       两个 boot 都是幂等的（挂载点上的 data-ready 标记挡重复渲染），
       所以每次换页叫一次没有副作用。 */
    if (ballisticsCalcInjected && document.getElementById("tk-ballistics-calc")
        && typeof window.__tkBootBallistics === "function") {
      window.__tkBootBallistics();
    }
    if (fleaCalcInjected && document.getElementById("tk-flea-calc")
        && typeof window.__tkBootFleaFee === "function") {
      window.__tkBootFleaFee();
    }
    if (miningCalcInjected && document.getElementById("tk-mining-calc")
        && typeof window.__tkBootMining === "function") {
      window.__tkBootMining();
    }
  }

  function loadPageTools() {
    if (!plannerInjected && document.getElementById("tk-season-planner")) {
      plannerInjected = true;
      injectScript("season-planner.js");
    }
    if (!recipesInjected && document.getElementById("tk-recipe-browser")) {
      recipesInjected = true;
      injectScript("recipe-browser.js");
    }
    if (!filterInjected && document.getElementById("tk-quest-filter")) {
      filterInjected = true;
      injectScript("quests-filter.js");
    }
    /* 物品反查页：数据文件 124 KB，**只能按需注入**——
       全站 100+ 页每页背 124 KB 是纯浪费，而这一页只用到它一次。
       挂载点有两个（查询区 + 下方需求量表），任一存在就注入。 */
    if (!itemsInjected && (document.getElementById("tk-item-lookup")
                           || document.getElementById("tk-item-table"))) {
      itemsInjected = true;
      injectScript("quest-items.js");
    }
    /* 物品图鉴：catalog-data.js 未压缩 0.74 MB / gzip 约 226 KB，
       全站 130+ 页每页背这个包是纯浪费 —— 只在 /catalog/ 下的 16 页注入。
       **数据文件与本体分两步**：先数据再本体，否则本体读不到 window.TARKOV_CATALOG。 */
    if (!catalogInjected && (document.getElementById("tk-catalog")
                             || document.getElementById("tk-catalog-all")
                             || document.getElementById("tk-catalog-value"))) {
      catalogInjected = true;
      injectScript("catalog-data.js");
      injectScript("catalog.js");
    }
    /* 物品详情页：单次只下 1 片（约 80 KB），但仍然**按需注入** ——
       全站 130+ 页没有理由每页都背这份脚本。
       ⚠️ 它**不需要 catalog-data.js**：分片自包含。所以这里只注入本体。 */
    if (!itemPageInjected && document.getElementById("tk-item-page")) {
      itemPageInjected = true;
      injectScript("catalog-item.js");
    }
    /* 任务详情页：同样按需注入，单次只下 1 片（约 15 KB），自包含。 */
    if (!questPageInjected && document.getElementById("tk-quest-page")) {
      questPageInjected = true;
      injectScript("quest-detail.js");
    }
    /* 任务全景图（quests/tree.md）：本体按需注入；它自己再按需拉数据
       （quest-tree-data.js 44 KB，同 map.js 的 maps-data.js 模式）。 */
    if (!treePageInjected && document.getElementById("tk-quest-tree")) {
      treePageInjected = true;
      injectScript("quest-tree.js");
    }
    /* 两个计算器都是**自包含**的（无数据文件、无网络），所以只注入本体，
       不像图鉴那样要先注入一份数据。体量都在 10 KB 上下。 */
    if (!ballisticsCalcInjected && document.getElementById("tk-ballistics-calc")) {
      ballisticsCalcInjected = true;
      injectScript("ballistics-calc.js");
    }
    if (!fleaCalcInjected && document.getElementById("tk-flea-calc")) {
      fleaCalcInjected = true;
      injectScript("flea-fee-calc.js");
    }
    /* 比特币矿场计算器（藏身处模块详解页）：同样自包含、无数据文件。 */
    if (!miningCalcInjected && document.getElementById("tk-mining-calc")) {
      miningCalcInjected = true;
      injectScript("hideout-mining-calc.js");
    }

    /* ⚠️ **必须放在最后** —— 上面是「第一次见到就注入」，这里是「每次换页
       都再叫一次已注入的本体」。少了这一步，从别的页点进来会白屏（见 remount 的说明）。 */
    remount();
  }

  /* --------------------------------------------------------------------------
     入口
     -------------------------------------------------------------------------- */

  function render() {
    /* ⚠️ 先收起菜单：instant 换页有时会保留页头节点，
       不收的话新页面会带着上一页展开的菜单。 */
    closeMenu();
    mountHeader();
    fillHome();
    mountToolstrip();
    loadPageTools();
  }

  /* 两条入口都要。⚠️ 只写 subscribe 的形态在**首次整页加载**时可能错过
     document$ 的第一次通知 —— 于是 /catalog/ 这类「靠 loadPageTools 注入本体」
     的页面在首屏不会被注入。本批实测踩到：分类页的图鉴 UI 不出现，
     而控制台**一个错都不报**（两个 <script> 顺序无保证 + 没有轮询兜底）。 */
  function boot() { render(); }

  if (window.document$ && typeof window.document$.subscribe === "function") {
    window.document$.subscribe(boot);
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
