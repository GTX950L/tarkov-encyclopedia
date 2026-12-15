#!/usr/bin/env python3
"""条目一致性 + 覆盖率校验（只读，不改文件）。

一致性类（第 1–8 项）：
1. mkdocs.yml nav 中引用的所有 markdown 文件是否存在；
2. content/ 下所有 markdown 内的相对链接（.md）是否可解析；
3. entries/ 条目骨架完整性（frontmatter + 固定章节）；
4. 条目计数一致性：全站「查看全部 N 个条目」、总览页、两处 README、路径图篇数之和；
4b. 篇数口径：声明的「分N篇」必须与 nav 的「第X篇」分组数一致；
4c. 总览页「八篇一览」表逐行对账 nav：每行的篇名与篇数都必须等于 nav 的实际值；
4d. 人物/组织页「收录 N 条」= 🗂️ 分组小节数，且分项小计之和 = N；
5. tags.md 的篇数与覆盖条目是否与 frontmatter 实际统计一致（防手工维护漂移）；
6. 中文正文中是否残留直引号（行内代码与 HTML 属性里的语法引号不计）；
6b. 表格行之后是否留了空行 —— 不留的话下一个块会被吞进表格（标题变单元格）；
7. 总览页「按标签浏览」：slug 真实存在、条数一致、分隔符统一；
8. 主条目必须链接到它的细分条目（「主 → 细分」是深入，「细分 → 主」只是回望）。

覆盖率类（第 9–11 项）：
9. 条目页眉覆盖率（citation.md「条目页眉模板」的两行）+ 页眉未决项编号与 citation.md
   第三节是否逐字一致；
10. 参考区「总结型页面」是否覆盖全部图鉴层条目（速查表 / 成长路线不会自动更新）；
11. llms.txt（面向 AI 的入口）的条目数、篇数、页面 slug 与参考区清单是否与实际一致。

第 9–11 项为什么必须单独存在：前八项问的是「**一致性**」，它们全绿时覆盖率照样可以是 0。
规范写了要做、而没有检查器在看的地方，就是缺口长期积聚的地方。

用法：python scripts/check_entries.py
"""

from __future__ import annotations

from _console import setup as _setup_console

import json
import re
import sys
from collections import defaultdict
from pathlib import Path

# 同目录脚本互引（4c 节要调用首页速览的生成器做比对）。
# 不靠工作目录 —— CI 里 `python scripts/check_entries.py` 的 cwd 是仓库根，
# 而直接执行时 cwd 可能是别处；按 `__file__` 定位才稳。
sys.path.insert(0, str(Path(__file__).resolve().parent))

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"

REQUIRED_SECTIONS = [
    "## 📸 基本信息",
    "## 🔗 相关条目",
    "[回到顶部](#top)",
]

# 链接目标：截到 # 或 ? 为止 —— **带 query 的链接也算合法**。
# 站内有一类页面是「一个页面按 id 渲染」（`/quests/quest/?id=…`、`/catalog/item/?id=…`），
# 校验器原先只认 `#`，于是把这批链接全判成断链。**带 query 的链接指向的是同一个文件**，
# 路径能不能解析与 query 无关 —— 所以这里把 `?` 也作为截断符。
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)#?]+?)(?:[#?][^)]*)?\)")
COUNT_RE = re.compile(r"查看全部 (\d+) 个条目")
CN_CHAR = re.compile(r"[\u4e00-\u9fff]")
TAG_LINE = re.compile(r"^\s*-\s*(.+?)\s*$")
# nav 里的「第X篇」分组标题：`- 第一篇 · 入门机制:` / `- 第九篇 · 任务图鉴:`
NAV_GROUP_RE = re.compile(r"^(\s*)-\s*(第[零一二三四五六七八九十]{1,3}篇)\s*·\s*(.+?):\s*$")
# 总览页「八篇一览」表的行：`| 第五篇 | [进阶战斗机制](#p5) | 16 | 这一篇讲什么 |`
OVERVIEW_ROW_RE = re.compile(
    r"^\|\s*(第[零一二三四五六七八九十]{1,3}篇)\s*\|\s*\[([^\]]+)\]\(#p\d+\)\s*\|\s*(\d+)\s*\|",
    re.M,
)
# 人物/组织页「收录」格：`| **收录** | **14 条**：… |` / `| **收录** | **15 个**（…） |`
LORE_COUNT_RE = re.compile(
    r"\|\s*\*\*收录\*\*\s*\|\s*\*\*(\d+)\s*[条个][^*]*\*\*(.*?)\s*\|\s*$",
    re.M,
)
# 正文里的篇数声明：「分为十篇」/「分十篇组织」/「分十篇：…」
# 中文数字 → 整数。支持到「十九」——分篇数会随栏目增长，
# 「十一篇」是第九篇物品图鉴落地后的实际值，写死只到「十」会让三处声明同时失配。
_CN_DIGITS = {c: i for i, c in enumerate("零一二三四五六七八九", 0)}


def cn2int(text):
    """中文数字转 int（支持 0–99）。无法解析时返回 None —— 声明匹配不到必须响。"""
    if not text:
        return None
    if text == "十":
        return 10
    if "十" in text:
        left, _, right = text.partition("十")
        hi = _CN_DIGITS.get(left, 1) if left else 1
        lo = _CN_DIGITS.get(right, 0) if right else 0
        return hi * 10 + lo
    total = 0
    for ch in text:
        if ch not in _CN_DIGITS:
            return None
        total = total * 10 + _CN_DIGITS[ch]
    return total


GROUP_DECL_RE = re.compile(r"分(?:为)?([零一二三四五六七八九十]{1,3})篇")
# 首页路径图的单张卡片：`<b>第X篇</b><em>篇名</em><i>N 篇</i>`
# （v1.21.0 起由 mermaid 改为零依赖纯 CSS 路径条，标记形态随之固定）
PATH_CARD_RE = re.compile(r"<b>(第[零一二三四五六七八九十]{1,3}篇)</b><em>([^<]*)</em><i>(\d+) 篇</i>")
# tags.md 的表格行：| 标签 | 篇数 | 覆盖条目 |
TAGS_ROW_RE = re.compile(r"^\|\s*([^|]+?)\s*\|\s*(\d+)\s*\|\s*([^|]*?)\s*\|\s*$", re.M)
# 「覆盖条目」列允许写成 markdown 链接（`[slug](path)`）——解析时只取显示文字。
# 这一列在页面上是**可点击的**（读者拿到 slug 才知道是哪一篇），所以链接是常态而非例外；
# 不剥掉的话，「把 slug 变成链接」这个纯可读性改进会被判成 tags.md 漂移。
MD_LINK_RE = re.compile(r"\[([^\]]+)\]\([^)]*\)")

# ─────────────────────────────────────────────────────────────────────────────
# 覆盖率类检查的清单
#
# 第 1–8 项问的都是「**一致性**」：数字对不对、链接通不通、标签齐不齐。
# 下面三项问的是「**覆盖率**」：规范要求的东西，到底做了多少。
# 两者会各自出问题 —— 数字全对、链接全通时，覆盖率照样可以是 0，而前者
# 有检查器、后者没有，所以缺口总是长在后者身上（第三十四批的判据）。
# ─────────────────────────────────────────────────────────────────────────────

# 条目页眉（规范见 citation.md「条目页眉模板」，两行都必须有）
HEADER_LINE1_RE = re.compile(
    r"^> 版本基线：\s*(\d{4})\s*年\s*(\d{1,2})\s*月\s*｜\s*([^｜]+?)\s*｜\s*数据来源：", re.M
)
HEADER_LINE2_RE = re.compile(r"^> 本页数值随版本调整", re.M)
# 未决项提示行（页眉第三行）——A/B 编号必须与 citation.md 第三节逐字一致
PENDING_LINE_RE = re.compile(r"^> ⚠️ 本页含未决项：(.+)$", re.M)
PENDING_ID_RE = re.compile(r"\b([AB]\d+)\b")

# citation.md 第二节的基线声明 —— 单一事实源，页眉必须与它对齐
BASELINE_MONTH_RE = re.compile(r"\*\*基线快照时间\*\*\s*\|\s*\*\*(\d{4})\s*年\s*(\d{1,2})\s*月\*\*")
BASELINE_VER_RE = re.compile(r"\*\*全站基线版本\*\*\s*\|\s*\*\*([^*（(]+?)\s*[（(]")

# 参考区「总结型页面」——新条目落地后它们不会自动更新（站内已知盲区）
SUMMARY_PAGES = ["docs/mechanics.md", "docs/progression.md"]

# 图鉴层条目：机制篇之外另有「型号 / 清单」层的那一篇。
# 判据见 roadmap「装备线：机制层完整、图鉴层缺失」一节 ——
# 站内已为某子系统确立「机制篇 + 图鉴篇」两篇体例时，图鉴篇必须能从总结型参考页到达。
# ⚠️ 规则取「**合计覆盖**」：每个图鉴条目至少被 SUMMARY_PAGES 中一页引用。
#    判据是不对称性 —— 同类里「部分被引用、部分 0 引用」= 漂移；
#    若同类**全都** 0 引用，那才是「参考区不列图鉴」的设计，不该报错。
CATALOG_SLUGS = [
    "armor-catalog", "ammo-table", "food-catalog", "medical-catalog",
    "hideout-modules", "trader-questlines", "weapons", "night-vision",
    "headsets", "special-equipment", "loadout-carriers",
]


def read_baseline() -> tuple[str, str]:
    """从 citation.md 第二节读「基线快照时间」与「全站基线版本」。

    基线不从代码里硬编码 —— 季节一换，页眉就该全部跟着动，
    而这里读不到就报错退出（声明缺失必须响，不能静默通过）。
    """
    page = CONTENT / "docs" / "citation.md"
    if not page.exists():
        raise SystemExit("[错误] 找不到 content/docs/citation.md，无法确定基线")
    text = page.read_text(encoding="utf-8")
    m1 = BASELINE_MONTH_RE.search(text)
    m2 = BASELINE_VER_RE.search(text)
    if not m1 or not m2:
        raise SystemExit(
            "[错误] citation.md 第二节里找不到基线声明"
            "（应为「**基线快照时间** | **YYYY 年 M 月**」与「**全站基线版本** | **X.Y.Z（…）」）"
        )
    return f"{int(m1.group(1))} 年 {int(m1.group(2))} 月", m2.group(1).strip()


def read_pending_map() -> dict[str, list[str]]:
    """从 citation.md 第三节的 A / B 两类表格建立 {条目 slug: [编号…]}。

    这两张表是「哪一篇里哪一处存疑」的唯一登记处。条目页眉的第三行由它派生，
    所以两边一旦不一致就必须报错 —— 否则读者在条目上看到的编号会指向不存在的事项。
    """
    text = (CONTENT / "docs" / "citation.md").read_text(encoding="utf-8")
    section = re.search(r"^## 三、.*?(?=^## |\Z)", text, re.M | re.S)
    if not section:
        raise SystemExit("[错误] citation.md 里找不到「三、已知未决项」一节")
    out: dict[str, list[str]] = defaultdict(list)
    for line in section.group(0).splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 3:
            continue
        m = re.match(r"\*\*([AB]\d+)\*\*", cells[0])
        if not m:
            continue
        for slug in re.findall(r"\.\./entries/([a-z0-9-]+)\.md", cells[1]):
            out[slug].append(m.group(1))
    return {k: sorted(set(v)) for k, v in out.items()}


def load_nav_targets() -> list[str]:
    """从 mkdocs.yml 的 nav 段提取所有 .md 引用（简易解析，不引入依赖）。"""
    text = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
    return re.findall(r":\s*([\w/\-\.]+\.md)", text)


def load_nav_groups() -> dict[str, tuple[str, int, bool]]:
    """nav 里每个「第X篇」→ (篇名, 该篇的页面数, 是否全部由 entries/ 页面组成)。

    这是「篇数」与「路径图篇数」两件事的**唯一事实来源**。

    为什么不再用「各篇篇数之和 = 条目总数」：第九 / 第十篇（任务图鉴 / 参考栏目）
    的页面在 quests/ 与 docs/ 下，**不进 `entries/*.md`**，那条等式天然不成立。
    取而代之的是两条更本质、也更难绕过的判据：

      ① **逐卡对账**：每张路径图卡的页数 = 该篇在 nav 里实际的页面数
         （旧判据只看总和 —— 把一张卡改对、另一张改错，总和不变就照样全绿）；
      ② **内容篇之和 = 条目总数**：页面全在 `entries/` 下的那几篇加起来
         必须正好等于 `entries/*.md`（除 index.md）—— 这条保住「86 个条目」的口径；
      ③ 卡片**数量**也必须等于 nav 的「第X篇」分组数（旧判据完全没看卡片数）。
    """
    lines = (ROOT / "mkdocs.yml").read_text(encoding="utf-8").splitlines()
    try:
        start = next(i for i, ln in enumerate(lines) if ln.startswith("nav:")) + 1
    except StopIteration:
        return {}
    pages: dict[str, set[str]] = defaultdict(set)
    names: dict[str, str] = {}
    order: list[str] = []
    cur: str | None = None
    cur_indent = -1
    for ln in lines[start:]:
        m = re.match(r"^(\s*)-\s*(.*)$", ln)
        if not m:
            continue
        g = NAV_GROUP_RE.match(ln)
        if g:
            cur = g.group(2)
            if cur not in names:
                order.append(cur)
            names[cur] = g.group(3).strip().strip("\"'")
            cur_indent = len(g.group(1))
            continue
        if cur is not None and len(m.group(1)) <= cur_indent:
            cur = None          # 离开该分组（顶层栏目 / 首页等）
            continue
        if cur is not None:
            _, _, value = m.group(2).partition(":")
            for t in re.findall(r"([\w/\-\.]+\.md)", value):
                pages[cur].add(t)
    return {
        k: (
            names[k],
            len(pages.get(k, ())),
            bool(pages.get(k)) and all(p.startswith("entries/") for p in pages[k]),
        )
        for k in order
    }


def read_frontmatter_tags(md: Path) -> list[str]:
    """只读文件开头 YAML frontmatter 的 tags 列表，不引入 PyYAML。"""
    tags: list[str] = []
    lines = md.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        return tags
    in_tags = False
    for raw in lines[1:]:
        s = raw.strip()
        if s == "---":
            break
        if s.startswith("tags:"):
            inline = s[len("tags:"):].strip()
            if inline.startswith("[") and inline.endswith("]"):
                for part in inline[1:-1].split(","):
                    part = part.strip().strip("\"'")
                    if part:
                        tags.append(part)
            else:
                in_tags = True
            continue
        if in_tags:
            m = TAG_LINE.match(raw)
            if m:
                tags.append(m.group(1).strip().strip("\"'"))
            elif s and not s.startswith("#"):
                in_tags = False
    return tags


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []

    # 1. nav 目标存在性
    nav_targets = load_nav_targets()
    if not nav_targets:
        errors.append("mkdocs.yml 未解析到任何 nav 条目")
    for target in nav_targets:
        if not (CONTENT / target).exists():
            errors.append(f"nav 引用的文件不存在: {target}")

    # 1b. nav 的「第X篇」分组 —— 篇数、每篇页数、以及「哪些篇是内容篇」都从这里读。
    #     先算好一次，后面「篇数声明」「路径图逐卡对账」「内容篇之和」三处共用，
    #     免得同一件事各算各的（那正是口径漂移的温床）。
    nav_groups = load_nav_groups()
    n_groups = len(nav_groups)
    if n_groups == 0:
        errors.append("mkdocs.yml 未解析到任何「第X篇」分组")

    # 1c. 地图页 ↔ 条目页 的双向链接。
    #
    # ⚠️ 这条检查是**踩过坑才加的**（2026-10-14）：给地图加「从条目页进去」的入口时，
    # 只在海关条目页加了一处，**其余 12 个条目页全漏了** —— 而当时所有门禁都是绿的：
    # 断链检查查的是「链接指向的文件存不存在」，查不出「本该有的链接根本不存在」。
    #
    # 做法：**从地图页反推**它对应的条目页（地图页的「相关条目」里有那一条），
    # 再确认该条目页链回了地图页。这样不依赖生成器里的映射常量 ——
    # 校验应当校验**产物**，而不是去读源码里的表（那种检查会随源码漂移而失效）。
    map_pages = sorted((CONTENT / "maps").glob("*.md"))
    map_pairs = 0
    for mp in map_pages:
        if mp.stem == "index":
            continue
        mtext = mp.read_text(encoding="utf-8")
        # 地图页 → 条目页（取「相关条目」里的第一条 entries/ 链接）
        m = re.search(r"\]\(\.\./entries/([a-z0-9-]+)\.md\)", mtext)
        if not m:
            errors.append(f"地图页 {mp.name} 没有链回任何条目页（相关条目节缺失）")
            continue
        ent_slug = m.group(1)
        ep = CONTENT / "entries" / f"{ent_slug}.md"
        if not ep.exists():
            errors.append(f"地图页 {mp.name} 指向的条目页不存在: entries/{ent_slug}.md")
            continue
        map_pairs += 1
        etext = ep.read_text(encoding="utf-8")
        if f"../maps/{mp.name}" not in etext:
            errors.append(
                f"条目页 entries/{ent_slug}.md 没有链到它对应的地图页 maps/{mp.name} "
                "—— 读者从条目页找不到地图入口"
            )
    if map_pairs == 0:
        warnings.append("未发现「地图页 ↔ 条目页」的配对（地图栏目为空？）")

    # 2. content 内相对链接解析（排除代码块，模板占位符不受影响）
    md_files = sorted(CONTENT.rglob("*.md"))
    link_count = 0
    for md in md_files:
        text = md.read_text(encoding="utf-8")
        text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
        rel_dir = md.parent
        for match in LINK_RE.finditer(text):
            target = match.group(1).strip()
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            link_count += 1
            resolved = (rel_dir / target).resolve()
            if not resolved.exists():
                errors.append(f"断链: {md.relative_to(ROOT)} -> {target}")

    # 3. entries/ 条目骨架
    entry_files = sorted((CONTENT / "entries").glob("*.md"))
    entries = [p for p in entry_files if p.name != "index.md"]
    for entry in entries:
        text = entry.read_text(encoding="utf-8")
        if not text.startswith("---"):
            errors.append(f"条目缺少 frontmatter: {entry.name}")
        for section in REQUIRED_SECTIONS:
            if section not in text:
                errors.append(f"条目缺少固定章节 '{section}': {entry.name}")

    # 4. 条目计数一致性
    n_entries = len(entries)
    for md in md_files:
        # CHANGELOG 里出现的是历史记录（“当时全站尾行更新为 N 个条目”），
        # 描述的是那一次的现状而不是当前口径——历史记录不改写，也不参与计数校验。
        # 2026-10-21：CHANGELOG 拆成「当月主页 + 历史归档」两页（单页 gzip 曾到 401 KB，
        # 越过 400 KB 预算线），两页都是历史记录，同一条豁免对两者都成立。
        if md.name.startswith("CHANGELOG"):
            # 但**必须查重复版本标题**（2026-10-18 加）：写 CHANGELOG 的脚本
            # 常以「在文件开头插一段」的方式实现，脚本重跑一次就会插两遍。
            # 症状很隐蔽：页面照常渲染、计数门禁全不响，而 `release.py` 是从
            # 这里解析最新版本与正文的 —— 重复会让 Release 正文带上两份内容。
            # 本仓库确实发生过（v1.134.1/.2/.3 各重复一次，已提交）。
            # ⚠️ **必须自己读一次**：这个分支在 `text = md.read_text(...)` 之前
            #    continue 掉了，用外层那个 text 会拿到**上一轮循环残留的文件内容**
            #    （Python 的循环变量会泄漏）—— 检查会静默通过。
            #    2026-10-18 注入重复标题做验证时才发现这一点。
            cl = md.read_text(encoding="utf-8")
            heads = [ln for ln in cl.splitlines() if ln.startswith("## ")]
            dup = sorted({h for h in heads if heads.count(h) > 1})
            for h in dup:
                errors.append(
                    f"CHANGELOG 有重复的版本标题（写入了两遍）：{h}")
            continue
        text = md.read_text(encoding="utf-8")
        for m in COUNT_RE.finditer(text):
            if int(m.group(1)) != n_entries:
                errors.append(
                    f"计数不一致: {md.relative_to(ROOT)} 写的是「{m.group(1)} 个条目」，"
                    f"实际 {n_entries} 个"
                )
        # 路径图：**逐卡对账 nav**。旧判据是「各篇篇数之和 = 条目总数」，
        # 只能证明总和没变 —— 一张卡改对、另一张改错，总和不变照样全绿。
        # 第九 / 第十篇引入后那条等式也不再成立（它们的页面不在 entries/ 下），
        # 于是改为三条更本质的断言：卡片数 = nav 分组数；每张卡的**篇名**与**页数**
        # 都与该篇在 nav 里的实际值一致；且 nav 里不存在「没画进路径图」的篇。
        cards = PATH_CARD_RE.findall(text)
        if cards:
            if len(cards) != n_groups:
                errors.append(
                    f"路径图卡片数为 {len(cards)}，与 nav 的「第X篇」分组数 {n_groups} 不符: "
                    f"{md.relative_to(ROOT)}"
                )
            drawn: set[str] = set()
            for num, name, cnt in cards:
                drawn.add(num)
                actual = nav_groups.get(num)
                if actual is None:
                    errors.append(f"路径图有「{num}」，但 nav 里没有这个分组: {md.relative_to(ROOT)}")
                    continue
                if name != actual[0]:
                    errors.append(
                        f"路径图篇名与 nav 不一致: 「{num}」画的是「{name}」，"
                        f"nav 写的是「{actual[0]}」: {md.relative_to(ROOT)}"
                    )
                if int(cnt) != actual[1]:
                    errors.append(
                        f"路径图篇数漂移: 「{num} · {name}」画的是 {cnt}，"
                        f"nav 实际 {actual[1]} 个页面: {md.relative_to(ROOT)}"
                    )
            for num, (name, _size, _is_content) in nav_groups.items():
                if num not in drawn:
                    errors.append(
                        f"nav 的「{num} · {name}」没有画进路径图: {md.relative_to(ROOT)}"
                    )
    for path, pattern, label in [
        (CONTENT / "entries" / "index.md", r"已收录 \*\*(\d+) 个\*\*条目", "总览页首句"),
        (CONTENT / "README.md", r"已收录 \*\*(\d+) 个\*\*条目", "站点首页首句"),
        (ROOT / "README.md", r"已收录 \*\*(\d+) 个\*\*条目", "仓库首页首句"),
        (ROOT / "README.md", r"共 (\d+) 篇", "仓库首页结构表"),
        # 2026-12-16 补：首页同页两处旧计数（92 / 97）曾与 98 篇并存 —— 它们换了措辞，
        # 不在上面几条固定句式里，门禁全绿。凡「总览页有多少条」的表述都要在这里钉住。
        (CONTENT / "README.md", r"按篇列全 (\d+) 条", "站点首页·主题索引句"),
        (CONTENT / "README.md", r"总览页的 (\d+) 条索引", "站点首页·顺序表说明句"),
    ]:
        if not path.exists():
            continue
        found = re.search(pattern, path.read_text(encoding="utf-8"))
        if not found:
            # 声明了要检查、却在文件里找不到那句话，说明要么句子被改写了、要么该处漏了计数。
            # 这比"数字写错"更隐蔽：数字写错会报错，而找不到就静默通过（本条即因此长期空转）。
            errors.append(
                f"计数声明缺失（{label}）: {path.relative_to(ROOT)} 里找不到声明句，"
                f"预期模式 {pattern}"
            )
            continue
        if int(found.group(1)) != n_entries:
            errors.append(
                f"计数不一致（{label}）: {path.relative_to(ROOT)} 写的是 {found.group(1)}，"
                f"实际 {n_entries}"
            )

    # 4a. 内容篇之和 = 条目总数
    #     「篇」现在有两类：前八篇是**内容篇**（页面全在 entries/ 下，就是那 86 个条目），
    #     第九 / 第十篇是**栏目**（任务图鉴 / 参考，页面在 quests/ 与 docs/ 下）。
    #     分类是**从 nav 派生的**（该篇的页面是否全在 entries/ 下），不是写死的篇号区间 ——
    #     所以将来再加/再并一篇，这条断言自动跟着走。
    content_sum = sum(size for _name, size, is_content in nav_groups.values() if is_content)
    if content_sum != n_entries:
        errors.append(
            f"内容篇（页面全在 entries/ 下的那几篇）的篇数之和为 {content_sum}，"
            f"与条目总数 {n_entries} 不符 —— 要么某篇的页面挂错了目录，要么条目没进 nav"
        )

    # 4b. 篇数口径：声明的篇数必须与 nav 的「第X篇」分组数一致
    #     条目数对了不代表篇数对——取消/合并一篇时总数不变，只有篇数会变，
    #     而三处声明散在 index / content README / 根 README，靠肉眼一定会漏。
    #
    # ⚠️ **每一处声明都要查，不是每份文件查第一处**（2026-10-17 修的漏检）：
    #     原实现用 `search()`，`content/README.md` 第 11 行「分十二篇」通过后，
    #     第 92 行「分十一篇」从未被读取 —— 首页同屏两个数字，门禁全绿。
    for path, label in [
        (CONTENT / "entries" / "index.md", "总览页首句"),
        (CONTENT / "README.md", "站点首页首段"),
        (ROOT / "README.md", "仓库首页首段"),
    ]:
        if not path.exists():
            continue
        found_all = list(GROUP_DECL_RE.finditer(path.read_text(encoding="utf-8")))
        if not found_all:
            # 与计数那条同理：找不到声明句比数字写错更隐蔽——数字错会报错，
            # 找不到就静默通过。声明句被改写时这里必须响。
            errors.append(
                f"篇数声明缺失（{label}）: {path.relative_to(ROOT)} 里找不到「分N篇」的声明"
            )
            continue
        for found in found_all:
            declared = cn2int(found.group(1))
            if declared is None:
                errors.append(
                    f"篇数无法解析（{label}）: {path.relative_to(ROOT)} 写的是「{found.group(1)}篇」，"
                    f"不是可识别的中文数字"
                )
                continue
            if declared != n_groups:
                line_no = path.read_text(encoding="utf-8")[:found.start()].count("\n") + 1
                errors.append(
                    f"篇数不一致（{label}）: {path.relative_to(ROOT)}:{line_no} 写的是 "
                    f"{found.group(1)}篇，nav 实际 {n_groups} 篇"
                )

    # 4c. 总览页「八篇一览」表逐行对账 nav
    #     这张表里每一篇的「篇数」是**第三份**独立维护的篇数副本（另两份是路径图与
    #     正文篇目清单）。2026-11-02 出过一次：表里第五篇还写 15、nav 已是 16，
    #     七道校验全绿 —— 因为 4b 只查「分N篇」这条**总数**声明，逐篇的数字无人看。
    #     判据：行的篇号必须在 nav 里、篇名一致、篇数等于该篇在 nav 的页面数；
    #     且 nav 里的每个**内容篇**（页面全在 entries/ 下）都必须在表里出现。
    idx_md = CONTENT / "entries" / "index.md"
    if idx_md.exists():
        rows = OVERVIEW_ROW_RE.findall(idx_md.read_text(encoding="utf-8"))
        if not rows:
            errors.append(
                "总览页「八篇一览」表的行一条都没解析到 —— 表格格式变了，"
                "或标题段落被改写；本条不能静默通过"
            )
        listed: set[str] = set()
        for num, row_name, cnt in rows:
            listed.add(num)
            actual = nav_groups.get(num)
            if actual is None:
                errors.append(f"总览页「八篇一览」有「{num}」，但 nav 里没有这个分组")
                continue
            if row_name.strip() != actual[0]:
                errors.append(
                    f"总览页篇名与 nav 不一致：「{num}」表里写「{row_name.strip()}」，"
                    f"nav 写的是「{actual[0]}」"
                )
            if int(cnt) != actual[1]:
                errors.append(
                    f"总览页篇数漂移：「{num} · {row_name.strip()}」写的是 {cnt}，"
                    f"nav 实际 {actual[1]} 个页面"
                )
        for num, (grp_name, _size, is_content) in nav_groups.items():
            if is_content and num not in listed:
                errors.append(
                    f"nav 的「{num} · {grp_name}」没有出现在总览页「八篇一览」表里"
                )

    # 4d. 人物/组织类页面：声明的「收录 N 条」必须与页内实际条目数对上
    #     2026-11-02 一次撞上两类漂移，都是肉眼极难发现、四道校验全绿的：
    #       ① boss-lore 写「收录 16 个」，而 🗂️ 分组下只有 15 节；
    #       ② factions 的分项小计 1+1+2+1+2+1+1+1+5 相加是 15，却声称 14
    #          （漏了「信仰（邪教徒）」这一类，企业外壳实际是 3 而不是 5）。
    #     判据两条：
    #       A. 若「收录」格以加粗数字开头（`**N 条**`），则 N 必须等于 🗂️ 分组下的
    #          `###` 小节数之和（表格型页面 `###` 为 0，此时自动跳过）；
    #       B. 若同一格里还用「名称 N（说明）」列出了分项，则分项之和必须等于 N
    #          —— 这条专门防「总数对、分项错」，B 是 A 补不上的。
    for lore in ("story-cast", "factions", "boss-lore"):
        lp = CONTENT / "entries" / f"{lore}.md"
        if not lp.exists():
            continue
        ltxt = lp.read_text(encoding="utf-8")
        cell = LORE_COUNT_RE.search(ltxt)
        if not cell:
            errors.append(
                f"人物/组织页找不到「收录 **N**」声明: {lore}.md —— 4d 无法对账，"
                f"不要靠改格式绕过这道校验"
            )
            continue
        cell_text = cell.group(2)
        declared = int(cell.group(1))
        # A. 总数 = 🗂️ 分组下的小节数
        sections = sum(
            len(re.findall(r"\n### ", body))
            for body in re.findall(r"\n## 🗂️[^\n]*\n(.*?)(?=\n## |\Z)", ltxt, re.S)
        )
        if sections and declared != sections:
            errors.append(
                f"收录数漂移: {lore}.md 声明「{declared} 条」，"
                f"🗂️ 分组下实际 {sections} 节"
            )
        # B. 分项之和 = 总数
        parts = [int(x) for x in re.findall(r"(\d+)\s*（", cell_text)]
        if parts and sum(parts) != declared:
            errors.append(
                f"分项小计不等于总数: {lore}.md 声明 {declared} 条，"
                f"分项 {'+'.join(map(str, parts))} = {sum(parts)}"
            )

    #      characters.md 是四张表格型的索引页，没有「收录 N 条」这种单一声明，
    #      所以另立一条：每个 🗂️ 小标题里的数字（括号外相加，例如「8 位常规 + 3 位非常规」= 11）
    #      必须等于该节表格的数据行数。这条专防「小标题改了、表里没加行」。
    idx_chars = CONTENT / "entries" / "characters.md"
    if idx_chars.exists():
        for hd, body in re.findall(
            r"\n## \U0001F5C2\ufe0f?\s*([^\n]+)\n(.*?)(?=\n## |\Z)",
            idx_chars.read_text(encoding="utf-8"),
            re.S,
        ):
            bare = re.sub(r"（[^）]*）", "", hd)
            nums = [int(x) for x in re.findall(r"(\d+)\s*[个位]", bare)]
            if not nums:
                continue
            rows = [
                ln for ln in body.splitlines()
                if ln.lstrip().startswith("|") and not re.match(r"^\s*\|[\s\-:|]+\|\s*$", ln)
            ]
            data_rows = max(0, len(rows) - 1)  # 去掉表头
            if sum(nums) != data_rows:
                errors.append(
                    f"索引表行数漂移: characters.md「{hd}」小标题写 {sum(nums)} 个，"
                    f"表里实际 {data_rows} 行"
                )

    # 4e. 首页「本站速览」的数字必须与数据一致
    #     **刻意复用生成器的实现**（`render()`），而不是在这里另写一遍算术：
    #     两套实现必然漂，而首页是第 N 处计数落点，肉眼绝对看不过来。
    #     生成器自己会比对磁盘内容，过期就返回 1 —— 这就是「数据变了但没重生成」的门禁。
    try:
        import gen_home_stats  # noqa: PLC0415  同目录，脚本模式下已加进 sys.path
        if gen_home_stats.main_check() != 0:
            errors.append("首页「本站速览」已过期 —— 跑 `python scripts/gen_home_stats.py` 重新生成")
    except Exception as exc:  # pragma: no cover
        errors.append(f"首页速览核对未能执行：{type(exc).__name__}: {exc}")

    # 4d. 图鉴件数：生成物是唯一事实源，其余声明逐处对账
    #     2026-10-17 实测：items 端点 5,480 件 − 497 条预配 = 4,983，图鉴总览已按 4,983 生成，
    #     而 9 处正文仍写 4,979 —— 没有任何检查器在看「件数」这一类声明。
    #     口径与条目数一致：**生成页写的数**是基准，正文只允许跟着它走。
    catalog_index = CONTENT / "catalog" / "index.md"
    cat_text = catalog_index.read_text(encoding="utf-8") if catalog_index.exists() else ""
    m_total = re.search(r"\*\*([\d,]+) 件\*\*（不含枪械预配方案）", cat_text)
    if not m_total:
        errors.append("图鉴总览缺少「收录件数」声明（预期 `**N 件**（不含枪械预配方案）`）")
    else:
        items_total = int(m_total.group(1).replace(",", ""))
        catalog_decls = [
            (CONTENT / "entries" / "index.md", r"收录 \*\*([\d,]+) 件\*\*物品", "总览页首句"),
            (CONTENT / "README.md", r"收录 \*\*([\d,]+) 件\*\*物品", "站点首页首段"),
            (ROOT / "README.md", r"（([\d,]+) 件物品，", "仓库首页结构表"),
            (CONTENT / "catalog" / "item.md", r"不是 ([\d,]+) 个页面", "物品详情视图页说明"),
            (CONTENT / "docs" / "citation.md", r"的 \*\*([\d,]+) 件\*\*", "引用说明·数据口径"),
            (CONTENT / "docs" / "citation.md", r"去重后 ([\d,]+) 件", "引用说明·收录范围"),
        ]
        for path, pattern, label in catalog_decls:
            if not path.exists():
                continue
            text = path.read_text(encoding="utf-8")
            hits = list(re.finditer(pattern, text))
            if not hits:
                errors.append(
                    f"图鉴件数声明缺失（{label}）: {path.relative_to(ROOT)} 里找不到声明句"
                )
                continue
            for hit in hits:
                declared_items = int(hit.group(1).replace(",", ""))
                if declared_items != items_total:
                    line_no = text[:hit.start()].count("\n") + 1
                    errors.append(
                        f"图鉴件数不一致（{label}）: {path.relative_to(ROOT)}:{line_no} 写的是 "
                        f"{hit.group(1)}，图鉴总览实际 {items_total:,} 件"
                    )
        llms_txt = (CONTENT / "llms.txt").read_text(encoding="utf-8")
        for hit in re.finditer(r"([\d,]+) 件物品", llms_txt):
            declared_items = int(hit.group(1).replace(",", ""))
            if declared_items != items_total:
                line_no = llms_txt[:hit.start()].count("\n") + 1
                errors.append(
                    f"图鉴件数不一致（llms.txt）: content/llms.txt:{line_no} 写的是 "
                    f"{hit.group(1)}，图鉴总览实际 {items_total:,} 件"
                )

    # 4d2. 任务数与目标数：数据文件是唯一事实源
    #     2026-10-22 产品审查实测：citation.md 已把口径记成 503 / 1416，正文仍有 10 处
    #     写 504，散在 6 个页面里 —— 这一类计数此前只有「条目数」与「图鉴件数」在看，
    #     任务数完全没人管（gen_home_stats.py 只生成首页那一处）。
    #
    #     判据：凡「N 个任务」的**当前口径**表述，都必须等于 quests.json 的条数。
    #     两类合法例外，都显式登记，不靠模糊匹配：
    #       ① 子集口径（筛出 255 个 / 有台词 464 个 / 本图 116 个 / FiR 目标 349 条）——
    #          逐文件登记，新增一处必须在这里加一行，否则会红（这正是目的）；
    #       ② 历史引述（「504 个任务 / 1418 条目标」）—— 站规要求历史记录不改写，
    #          站内引述旧值一律用「」，所以先把「」与反引号整体遮掉再扫。
    quests_json = ROOT / "scripts" / "data" / "quests.json"
    if quests_json.exists():
        qdata = json.loads(quests_json.read_text(encoding="utf-8"))
        qtasks = qdata.get("tasks") or {}
        qlist = list(qtasks.values()) if isinstance(qtasks, dict) else list(qtasks)
        n_tasks = int(qdata.get("count") or len(qlist))
        n_objectives = sum(len(t.get("objectives") or []) for t in qlist)

        # 子集口径：文件 → 允许出现的「个任务」/「条目标」数字（每个都在正文里有出处）
        SUBSET_TASKS = {
            "quests/index.md": {258},            # 「按条件筛」里某一档的命中数（2026-12-07 数据）
            "entries/trader-profiles.md": {464},  # 带商人台词的任务数
            "entries/customs.md": {116},         # 本图任务目标区域涉及的条目数
            # B15（台词来源与降级）：464 是「台词库 ∩ 任务库」的交集。
            # 这里只登记「允许出现」，**对不对由 4d3 校验**（含 440 下限）。
            "docs/citation.md": {464},
        }
        SUBSET_OBJECTIVES = {
            "quests/index.md": {350},            # 含「必须战局内找到」的目标数（2026-12-07 数据）
        }
        for md in md_files:
            if md.name.startswith("CHANGELOG"):
                continue
            rel = md.relative_to(CONTENT).as_posix()
            raw = md.read_text(encoding="utf-8")
            masked = re.sub(r"「[^」\n]*」", "「」", raw)
            masked = re.sub(r"`[^`\n]*`", "``", masked)
            for hit in re.finditer(r"(\d{3}) 个任务(?!区域|目标)", masked):
                value = int(hit.group(1))
                if value == n_tasks or value in SUBSET_TASKS.get(rel, ()):
                    continue
                line_no = masked[:hit.start()].count("\n") + 1
                errors.append(
                    f"任务数不一致: {md.relative_to(ROOT)}:{line_no} 写的是 {value} 个任务，"
                    f"quests.json 实际 {n_tasks}（子集口径请登记到 SUBSET_TASKS）"
                )
            for hit in re.finditer(r"(\d{3,4}) 条(?:任务)?目标", masked):
                value = int(hit.group(1))
                if value == n_objectives or value in SUBSET_OBJECTIVES.get(rel, ()):
                    continue
                line_no = masked[:hit.start()].count("\n") + 1
                errors.append(
                    f"任务目标数不一致: {md.relative_to(ROOT)}:{line_no} 写的是 {value} 条目标，"
                    f"quests.json 实际 {n_objectives}（子集口径请登记到 SUBSET_OBJECTIVES）"
                )

    # 4d3. 商人台词的覆盖率：数据文件与页面声明必须一致，且不得跌破下限
    #
    # 为什么单独看这一项（2026-10-27 加）：
    #   台词是全站**唯一的三级来源**，且只挂在一个第三方站（eftarkov.com）。
    #   它断掉时不会报错 —— gen_quests.py 的实现是「缺失即整栏不显示」，
    #   页面照样构建成功、七道校验照样全绿，只有读者会发现台词没了。
    #   这是全站唯一「坏了静默」的数据，所以这里补两件事：
    #     ① 页面写的覆盖数必须等于数据文件实数（防「数据掉了、文案还写着旧数」）；
    #     ② 实数不得低于下限（防「连文案一起改小」蒙混过去）。
    #
    #   注意：覆盖率下降**本身不是错** —— 口径就是「该站没有的任务不显示」，
    #   新版本加了 20 个任务而对方还没收录，掉几个是正常的。
    #   跌破下限才说明抓取链断了（改版 / 反爬 / ID 体系变了）。
    DIALOGUE = ROOT / "scripts" / "data" / "quest_dialogue.json"
    # 464 / 503 = 92.2%（2026-10-27 实测）。503 个任务全量抓过一次；
    # 留 24 条的缓冲给「新版本加任务、对方还没收」这种正常滞后。
    MIN_DIALOGUE_COVERAGE = 440
    if DIALOGUE.exists() and quests_json.exists():
        dd = json.loads(DIALOGUE.read_text(encoding="utf-8"))
        qid_set = {t.get("id") for t in qlist if t.get("id")}
        d_cov = len(set((dd.get("items") or {}).keys()) & qid_set)
        if d_cov < MIN_DIALOGUE_COVERAGE:
            errors.append(
                f"商人台词覆盖跌破下限: quest_dialogue.json 只覆盖 {d_cov} 个任务，"
                f"下限 {MIN_DIALOGUE_COVERAGE}。这是全站唯一的三级来源（eftarkov.com），"
                f"跌破说明抓取链断了 —— 先跑 fetch_quest_dialogue.py --missing 看能否补回；"
                f"确认对方站点不可用时，按 citation.md 的降级策略把这一栏整体下线，"
                f"不要只改小这个数字"
            )
        # 三处声明同一件事，写法不同，各自匹配：
        #   quests/quest.md               「覆盖 **464** 个任务」
        #   entries/trader-profiles.md    「464 个任务带台词」
        #   docs/citation.md（B15）       「464 个任务的进场 / 完成 / 失败对话」
        DECLARED = (
            ("quests/quest.md", r"覆盖\s*\*\*(\d+)\*\*\s*个任务"),
            ("entries/trader-profiles.md", r"(\d+)\s*个任务带台词"),
            ("docs/citation.md", r"(\d+)\s*个任务的进场"),
        )
        for rel, pat in DECLARED:
            fp = CONTENT / rel
            if not fp.exists():
                continue
            hit = re.search(pat, fp.read_text(encoding="utf-8"))
            if hit and int(hit.group(1)) != d_cov:
                line_no = fp.read_text(encoding="utf-8")[:hit.start()].count("\n") + 1
                errors.append(
                    f"台词覆盖数不一致: content/{rel}:{line_no} 写的是 "
                    f"{hit.group(1)} 个，quest_dialogue.json 与 quests.json 实际交集 "
                    f"{d_cov} 个（对不上的部分是该站有、本站任务库没有的历史条目）"
                )

    # 4e. 资源事实 ↔ 身份声明：仓库里有图标/底图时，正文不得再声称“不使用任何美术资源”
    #     这条断言来自 2026-10-17 的审查：803 个图标已入库，而 citation/README/llms
    #     五处仍写“本站不使用任何游戏美术资源”——文字与仓库事实相反，且没有任何门禁在看。
    #     v1.137 起图标是全量 5,480 件（原先只有任务相关 803 件），所以不再要求
    #     「文件数 == 映射数」，改成两头都验：映射里的每个 id 必须有图；每个图必须是
    #     物品库 id 或任务专属道具的映射 id（后者不在 items 端点里，只能靠映射认领）。
    icon_dir = CONTENT / "assets" / "items" / "icons"
    icon_files = {p.stem for p in icon_dir.glob("*.webp")} if icon_dir.exists() else set()
    if icon_files:
        mapping_js = CONTENT / "javascripts" / "item-icons.js"
        mapped = set(re.findall(r'"([0-9a-f]{24})"', mapping_js.read_text(encoding="utf-8"))) \
            if mapping_js.exists() else set()
        if not mapped:
            errors.append("物品图标已入库，但 item-icons.js 缺失或没有解析到任何 id")
        else:
            missing = mapped - icon_files
            if missing:
                errors.append(
                    "映射引用了不存在的图标文件: "
                    + "、".join(sorted(missing)[:5])
                    + ("…" if len(missing) > 5 else "")
                )
            items_file = ROOT / "scripts" / "data" / "items_full.json"
            if items_file.exists():
                item_ids = set(json.loads(items_file.read_text(encoding="utf-8"))["items"]["items"])
                orphans = icon_files - item_ids - mapped
                if orphans:
                    errors.append(
                        "存在既不在物品库、也没被映射引用的孤儿图标: "
                        + "、".join(sorted(orphans)[:5])
                        + ("…" if len(orphans) > 5 else "")
                    )
        for path in [
            CONTENT / "docs" / "citation.md",
            CONTENT / "README.md",
            CONTENT / "llms.txt",
            ROOT / "README.md",
        ]:
            if not path.exists():
                continue
            for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if "不使用任何游戏美术资源" in line or "不使用任何配图" in line:
                    errors.append(
                        f"身份声明与资源事实冲突: {path.relative_to(ROOT)}:{line_no} 仍写"
                        f"「不使用任何游戏美术资源/配图」，而仓库里已有 {len(icon_files)} 个物品图标"
                        f"（另有 13 张地图底图）"
                    )

    # 4f. 任务计数：quests.json 是唯一事实源（2026-10-17 刷新后新增）
    #     站点最显眼的三个规模数字里，任务数此前**没有任何检查器在看**：
    #     2026-10-17 刷新前，正文 515 / 数据 515 只是碰巧一致；刷新后若漏改一处，
    #     构建、其余门禁全绿，线上却会同时存在 504 与 515。
    quests_file = ROOT / "scripts" / "data" / "quests.json"
    if quests_file.exists():
        qd = json.loads(quests_file.read_text(encoding="utf-8"))
        q_tasks = qd.get("tasks") or []
        n_tasks = len(q_tasks)
        n_obj = sum(len(t.get("objectives") or []) for t in q_tasks)
        decls = [
            (CONTENT / "entries" / "index.md", r"\*\*(\d+) 个任务\*\*", 1, n_tasks, "任务数"),
            (CONTENT / "README.md", r"\*\*(\d+) 个任务\*\*", 1, n_tasks, "任务数"),
            (ROOT / "README.md", r"全部 (\d+) 个任务", 1, n_tasks, "任务数"),
            (CONTENT / "llms.txt", r"任务图鉴 (\d+) 个", 1, n_tasks, "任务数"),
            (CONTENT / "llms.txt", r"全部 (\d+) 个任务", 1, n_tasks, "任务数"),
            (CONTENT / "quests" / "index.md", r"全部 (\d+) 个任务", 1, n_tasks, "任务数"),
            (CONTENT / "quests" / "index.md", r"共 \*\*(\d+)\*\* 条任务目标", 1, n_obj, "目标数"),
            (CONTENT / "quests" / "progress.md", r"全站 (\d+) 个目标", 1, n_obj, "目标数"),
        ]
        for path, pattern, group, expected, label in decls:
            if not path.exists():
                continue
            text = path.read_text(encoding="utf-8")
            hits = list(re.finditer(pattern, text))
            if not hits:
                errors.append(
                    f"{label}声明缺失: {path.relative_to(ROOT)} 里找不到声明句（模式 {pattern}）"
                )
                continue
            for hit in hits:
                got = int(hit.group(group))
                if got != expected:
                    line_no = text[:hit.start()].count("\n") + 1
                    errors.append(
                        f"{label}不一致: {path.relative_to(ROOT)}:{line_no} 写的是 {got}，"
                        f"quests.json 实际 {expected}"
                    )
        cit = (CONTENT / "docs" / "citation.md").read_text(encoding="utf-8")
        m_cit = re.search(r"（(\d+) 个任务、(\d+) 条目标）", cit)
        if not m_cit:
            errors.append("任务口径声明缺失: content/docs/citation.md 里找不到「N 个任务、M 条目标」")
        elif int(m_cit.group(1)) != n_tasks or int(m_cit.group(2)) != n_obj:
            errors.append(
                f"任务口径不一致: content/docs/citation.md 写的是 "
                f"{m_cit.group(1)} 个任务 / {m_cit.group(2)} 条目标，"
                f"quests.json 实际 {n_tasks} / {n_obj}"
            )

    # 4g. 任务区域数：maps_site*.json 是唯一事实源（2026-10-19 新增，2026-11-03 换判据）
    #     起因：`maps/index.md` 写「实测本站 589 条任务区域占图面积」，而数据里
    #     `sum(len(questZones))` 是 522 —— 差 67 条，没有任何检查器在看。
    #     这一类「正文里的规模数字」此前只在四个固定位置被对账（条目/图鉴/任务/首页卡），
    #     换一个名词（区域、点位、撤离点）就又成了盲区。
    #
    #     ⚠️ 2026-11-03 换判据：原先比的是「maps_site.json 与 maps_site_pvp.json 总数相等」，
    #     可这两个文件根本不是同一种东西 —— maps_site.json 是 **--merge 的合并版**
    #     （两模式共有 496 + 仅 PvE 14 + 仅 PvP 12 = 522），maps_site_pvp.json 是 merge
    #     **之前的 PvP 干净基底**（508，逐条无模式标记）。总数相等只在「基底已被合并版
    #     覆盖」时才成立：2026-11-03 复查发现当时的 pvp 基底正是 both 496 / pve 14 /
    #     pvp 12 —— 一份带满 m 标记的合并产物，也就是 gen_maps.py --merge 明令不能当
    #     基底的那个文件。门禁把一个错误状态固化成了判据，于是重跑一次 pvp 轮
    #     （产出干净的 508 条）反而报「数据自相矛盾」。
    #
    #     现在盯的是两条真不变量：① 基底必须干净（无 m 标记）；② 基底条数 == 合并版里
    #     「非仅 PvE」的条数（496 + 12 = 508）。正文里的规模数字仍按合并版总数对账。
    n_zone: int | None = None
    merged_f = ROOT / "scripts" / "data" / "maps_site.json"
    base_f = ROOT / "scripts" / "data" / "maps_site_pvp.json"
    if merged_f.exists():
        merged_z = json.loads(merged_f.read_text(encoding="utf-8"))
        all_z = [z for d in merged_z.values() for z in ((d or {}).get("questZones") or [])]
        n_zone = len(all_z)
        n_pvp = sum(1 for z in all_z if z.get("m") != "pve")
        if base_f.exists():
            base_z = json.loads(base_f.read_text(encoding="utf-8"))
            base_all = [z for d in base_z.values() for z in ((d or {}).get("questZones") or [])]
            marked = sum(1 for z in base_all if z.get("m"))
            if marked:
                errors.append(
                    f"PvP 基底被合并产物覆盖：maps_site_pvp.json 里 {marked}/{len(base_all)} 条区域"
                    f"带模式标记 —— 它已经是 --merge 的产物，不能再当基底。"
                    f"重跑 python scripts/gen_maps.py 重建干净基底"
                )
            elif len(base_all) != n_pvp:
                errors.append(
                    f"PvP 基底与合并版对不上：maps_site_pvp.json={len(base_all)} 条，"
                    f"maps_site.json 里非仅 PvE 的区域={n_pvp} 条（合并版合计 {n_zone} 条）"
                )
    if n_zone is not None:
        ZONE_RE = re.compile(r"(\d+)\s*(?:条|个)\s*任务区域")
        for md in md_files:
            # CHANGELOG 是历史记录：那里写的是「当时线上是多少」，不跟着数据走
            # （与 4b 条目数检查对 CHANGELOG 的豁免同一条理由）。
            # 2026-10-21 起含归档页（同一条理由，见 4b 处注释）。
            if md.name.startswith("CHANGELOG"):
                continue
            text = md.read_text(encoding="utf-8")
            for hit in ZONE_RE.finditer(text):
                got = int(hit.group(1))
                if got != n_zone:
                    line_no = text[: hit.start()].count("\n") + 1
                    errors.append(
                        f"任务区域数不一致: {md.relative_to(ROOT)}:{line_no} 写的是 {got}，"
                        f"maps_site*.json 实际 {n_zone} 条"
                    )


    tagmap: dict[str, set[str]] = defaultdict(set)
    for md in md_files:
        for t in read_frontmatter_tags(md):
            tagmap[t].add(md.stem)
    tags_md = CONTENT / "tags.md"
    if tags_md.exists():
        declared: dict[str, tuple[int, set[str]]] = {}
        for tag, num, items in TAGS_ROW_RE.findall(tags_md.read_text(encoding="utf-8")):
            tag = tag.strip()
            if set(tag) <= set("-: "):
                continue
            entry_list = {MD_LINK_RE.sub(lambda m: m.group(1), x).strip()
                          for x in items.split("·") if x.strip()}
            declared[tag] = (int(num), entry_list)
        for tag, (num, items) in declared.items():
            actual = tagmap.get(tag, set())
            if not actual:
                errors.append(f"tags.md 登记了不存在的标签: {tag}")
                continue
            if num != len(actual):
                errors.append(f"tags.md 篇数漂移: 「{tag}」写的是 {num}，实际 {len(actual)}")
            if items and items != actual:
                missing = sorted(actual - items)
                extra = sorted(items - actual)
                detail = []
                if missing:
                    detail.append("漏 " + " · ".join(missing))
                if extra:
                    detail.append("多 " + " · ".join(extra))
                errors.append(f"tags.md 覆盖条目不符: 「{tag}」— " + "；".join(detail))
        for tag in tagmap:
            if tag not in declared:
                warnings.append(f"标签未登记在 tags.md: {tag}")

    # 6. 中文正文直引号残留
    #    判据是「**正文**里不许有直引号」，所以三类**语法引号**必须先剥掉：
    #    ① 行内代码 `` `"x"` `` —— 那是引号本身的写法，不是正文的标点；
    #    ② 原生 HTML 标签的属性引号 —— `<a href="#q01">` 里的引号属于标记语法。
    #    第 ② 类原先靠「行首是 `<` 就整行跳过」躲过去，但任务图鉴的索引表把
    #    `<a>` 写在**表格单元格里**（行首是 `|`），于是 515 行索引全被误报。
    #    按标签剥离（只去掉标签、保留标签内外的文字）既消掉误报，又不放过
    #    「段落里真的打了直引号」那种真问题 —— 例如 `<b>"引号"</b>` 仍会被抓到。
    #    ③ pymdownx.tabbed 的分页标记 `=== "标题"` —— 这里的引号是**语法**：
    #       扩展只认双引号（2026-10-06 实测：写成单引号整块不生效，分页标签
    #       直接不渲染），所以不能靠「改用单引号」绕开，只能在这里豁免。
    #       豁免的粒度是**整行**，与 ① ② 的剥离口径一致：只吃掉标记本身。
    for md in md_files:
        in_code = False
        in_raw = False   # <script> / <style> 块：里面是代码，不是正文
        # ⑤ YAML front matter 块：那是元数据，不是正文。
        #    2026-11-03 起每个页面都带 `description: "…"`（gen_page_meta.py 生成），
        #    而 YAML 字符串的定界符**只能是直引号** —— 不豁免就会把 189 页全部报成
        #    「中文行残留直引号」。豁免粒度是**整个块**（首行 `---` 到下一个 `---`），
        #    因为块内全是不给读者看的键值对。
        in_fm = False
        for lineno, line in enumerate(md.read_text(encoding="utf-8").splitlines(), 1):
            if lineno == 1 and line.strip() == "---":
                in_fm = True
                continue
            if in_fm:
                if line.strip() == "---":
                    in_fm = False
                continue
            if line.strip().startswith("```"):
                in_code = not in_code
                continue
            # ④ 原生 <script>/<style> 块：页面里内嵌的 JS/CSS 用 ASCII 双引号是语法，
            #    不是中文标点。2026-10-18 给 /ops/ 加内联加载器时这条误报了注释里的
            #    `"/javascripts/"` —— 与 ①②③ 是同一类「语法引号」。
            low = line.strip().lower()
            if low.startswith(("<script", "<style")):
                in_raw = "</script" not in low and "</style" not in low
                continue
            if low.startswith(("</script", "</style")):
                in_raw = False
                continue
            if in_code or in_raw or line.strip() == "---":
                continue
            if re.match(r"\s*<[a-zA-Z/]", line):
                continue
            if re.match(r"\s*=== ", line):
                continue
            prose = re.sub(r"`[^`]*`", "", line)
            prose = re.sub(r"<[^>]*>", "", prose)
            if '"' in prose and CN_CHAR.search(prose):
                errors.append(f"中文行残留直引号: {md.relative_to(ROOT)}:{lineno}")

    # 6b. 块级边界：表格行之后必须有空行 —— 否则下一个块会被「吞」进表格。
    #     Python-Markdown 的表格解析**遇到空行才结束**：表格行后面紧跟的非空行
    #     （标题 / 引用块 / 段落都算）会被当成表格行处理 —— 标题渲染成
    #     `<td>### …</td>`、引用块渲染成 `<td>&gt; …</td>`（连 `>` 都以字符
    #     形式留在正文里），而 `zensical build` 照常报 No issues found。
    #     与 skill 手册第五步「build 通过 ≠ 渲染正确」是同一类静默缺陷：
    #     读者看得见，机器看不见。
    #     2026-09-30 全站扫出 7 处长期在线缺陷（首页「第六篇」标题渲染丢失 +
    #     tags.md 5 个二级标题与 1 个引用块被吞），此后由本条断言兜底。
    #     注：代码围栏内的表格示例是演示文本，不做断言（与第 6 项同一套 in_code）。
    for md in md_files:
        in_code = False
        prev_is_table = False
        for lineno, line in enumerate(md.read_text(encoding="utf-8").splitlines(), 1):
            stripped = line.strip()
            if stripped.startswith("```"):
                in_code = not in_code
                prev_is_table = False
                continue
            if in_code:
                continue
            if prev_is_table and stripped and not stripped.startswith("|"):
                errors.append(
                    f"表格后缺空行（该行会被吞进表格渲染）: "
                    f"{md.relative_to(ROOT)}:{lineno}「{stripped[:24]}」"
                )
            prev_is_table = stripped.startswith("|")

    # 7. 总览页「按标签浏览」：slug 必须真实存在、条数必须与声明一致、分隔符必须统一
    index_md = CONTENT / "entries" / "index.md"
    if index_md.exists():
        text = index_md.read_text(encoding="utf-8")
        for m in re.finditer(r"^- \*\*([^*]+?)\*\*（(\d+) 篇）：(.+)$", text, re.M):
            tag, num, items = m.group(1), int(m.group(2)), m.group(3)
            if re.search(r"[a-z0-9-] [a-z0-9-]", items):
                warnings.append(
                    f"总览页「按标签浏览」分隔符不统一（应为「 · 」）: 「{tag}」"
                )
            slugs = [x for x in re.split(r"[·\s]+", items) if x.strip()]
            if num != len(slugs):
                errors.append(
                    f"总览页「按标签浏览」条数不符: 「{tag}」写 {num} 篇，实际列出 {len(slugs)} 个"
                )
            for s in slugs:
                if not (
                    (CONTENT / "entries" / f"{s}.md").exists()
                    or (CONTENT / "docs" / f"{s}.md").exists()
                ):
                    errors.append(
                        f"总览页「按标签浏览」列了不存在的条目: {s}（标签「{tag}」）"
                    )

    # 8. 主条目必须链接到它的细分条目
    #    「细分 → 主」是回望（"基础规则见…"），「主 → 细分」才是深入。
    #    缺后者时，读者读完整篇也不知道还有更细的一篇。
    SUBPAGE_PAIRS = [
        ("armor", "armor-catalog"),
        ("armor", "armor-repair"),
        ("ammo", "ammo-table"),
        ("hideout", "hideout-modules"),
        ("extraction", "extraction-points"),
        ("seasons", "season-modifiers"),
        ("flea-market", "flea-pricing"),
        ("scav-relations", "scav-command"),
        ("quests", "trader-questlines"),
        ("lighting", "night-vision"),
        ("gunsmith", "weapons"),
        ("traders", "trader-questlines"),
        # 机制 → 图鉴：与 armor/ammo 同理，「机制篇」必须指向它的「型号篇」
        ("audio", "headsets"),
        ("inventory", "loadout-carriers"),
        # 人物与剧情这一层（2026-11-02）：主条目必须带读者进得去
        # 这四对是「读者在内容里碰到人名的地方」。缺了它们，人物四页就只能靠侧栏
        # 和总览页进——实测过：十章正文里 125 处人名、0 处链接，人物页等于孤岛。
        ("traders", "characters"),
        ("bosses", "boss-lore"),
        ("worldview", "factions"),
        ("story-chapters", "story-cast"),
    ]
    for main_slug, sub_slug in SUBPAGE_PAIRS:
        main_md = CONTENT / "entries" / f"{main_slug}.md"
        sub_md = CONTENT / "entries" / f"{sub_slug}.md"
        if not main_md.exists() or not sub_md.exists():
            warnings.append(f"主-细分对涉及的文件缺失: {main_slug} / {sub_slug}")
            continue
        if f"]({sub_slug}.md)" not in main_md.read_text(encoding="utf-8"):
            errors.append(f"主条目未链接到细分条目: {main_slug}.md 缺 -> {sub_slug}.md")

    # 8b. 「任务页 ↔ 人物页」双向（v1.154.9）
    #     任务图鉴的商人页由 `gen_quests.py` 生成，人物页是手写。两边入口**必须成对**：
    #     ① 每个商人页都要有通往人物总入口的链接 —— 生成器被改坏时这里会红；
    #     ② 人物总入口的商人表要能反向跳到各自的商人页 —— 手写漏行时这里会红。
    #     这两条断掉**页面不会报任何错**，只会让读者走着走着没路了 —— 正是要靠机器盯的那类。
    #     商人页 = quests/ 下除这几个「非商人」页之外的全部（新增商人自动纳入，不必改名单）。
    NON_TRADER_QUEST_PAGES = {"index", "quest", "progress", "item-lookup", "tree", "event-quests"}
    trader_pages = sorted(
        p for p in (CONTENT / "quests").glob("*.md") if p.stem not in NON_TRADER_QUEST_PAGES
    )
    chars_md = CONTENT / "entries" / "characters.md"
    chars_text = chars_md.read_text(encoding="utf-8") if chars_md.exists() else ""
    if not trader_pages:
        warnings.append("没找到任务图鉴商人页，跳过「任务页 ↔ 人物页」双向核对")
    for tp in trader_pages:
        body = tp.read_text(encoding="utf-8")
        if "../entries/characters.md" not in body:
            errors.append(
                f"任务页未链接到人物页: quests/{tp.name} 缺 -> ../entries/characters.md"
            )
        if f"../quests/{tp.name}" not in chars_text:
            errors.append(
                f"人物页未链接回任务页: entries/characters.md 缺 -> ../quests/{tp.name}"
            )

    # 9. 条目页眉覆盖率 + 未决项编号一致性
    #    规范见 citation.md「条目页眉模板」、骨架见 template.md；2026-09-28 之前
    #    收录的条目从未回填。这一行是「整站引用口径」落在单篇上的唯一载体 ——
    #    读者拿到某一篇时，只有它告诉读者这篇属于哪一档口径。
    base_month, base_ver = read_baseline()
    pending_map = read_pending_map()
    missing_header: list[str] = []
    stale_header: list[str] = []
    bad_pending: list[str] = []
    for entry in entries:
        text = entry.read_text(encoding="utf-8")
        m1 = HEADER_LINE1_RE.search(text)
        if not m1 or not HEADER_LINE2_RE.search(text):
            missing_header.append(entry.name)
        elif f"{int(m1.group(1))} 年 {int(m1.group(2))} 月" != base_month or base_ver not in m1.group(3):
            stale_header.append(
                f"{entry.name}（写的是 {int(m1.group(1))} 年 {int(m1.group(2))} 月）"
            )
        expected = pending_map.get(entry.stem, [])
        m2 = PENDING_LINE_RE.search(text)
        actual = sorted(set(PENDING_ID_RE.findall(m2.group(1)))) if m2 else []
        if sorted(set(expected)) != actual:
            bad_pending.append(
                f"{entry.name} 页眉标注「{'、'.join(actual) or '无'}」"
                f"，citation 登记「{'、'.join(expected) or '无'}」"
            )
    if missing_header:
        show = "、".join(missing_header[:5]) + ("…" if len(missing_header) > 5 else "")
        errors.append(
            f"条目页眉缺失 {len(missing_header)}/{len(entries)} 篇"
            f"（规范：citation.md「条目页眉模板」，两行都要）: {show}"
        )
    if stale_header:
        errors.append(
            f"条目页眉与基线不一致（应写「{base_month} ｜ {base_ver}」）: "
            + "、".join(stale_header[:5])
        )
    if bad_pending:
        errors.append("页眉未决项编号与 citation.md 第三节不一致: " + "；".join(bad_pending))

    # 9b. 物品图鉴栏目页（content/catalog/）的页眉也必须与基线对齐
    #
    # ⚠️ 为什么要单独一段而不是并进上面的 entries 循环：**判定标准不同**。
    # 条目页是手写的，基线由人维护；图鉴页由 gen_items_catalog.py 生成，
    # 但生成器里的基线是**当时的快照** —— 版本一升就会与 citation.md 脱钩。
    # 而这种脱钩不会让构建失败、不会让页面报错，只会让读者对着一个
    # 旧版本号读新数据（实测踩过：图鉴页写 1.1.5.1、实际基线已是 1.2.0.0）。
    #
    # ⚠️ **任务图鉴页（content/quests/）不在这里查** —— 它的页眉写 1.1.5.1
    # 是**正确的**：那份数据 2026-09-30 抓取，那时基线确实是 1.1.5.1。
    # 换句话说基线**跟着抓取日走**，不跟着站点当前最新版走 ——
    # 所以这里只查「抓取日 = 生成器 FETCH_DATE」的图鉴页。
    for cat_page in sorted((CONTENT / "catalog").glob("*.md")):
        if cat_page.name == "index.md":
            continue
        text = cat_page.read_text(encoding="utf-8")
        m = HEADER_LINE1_RE.search(text)
        if not m:
            errors.append(f"图鉴页页眉缺失（规范见 citation.md「条目页眉模板」）: {cat_page.name}")
        elif (f"{int(m.group(1))} 年 {int(m.group(2))} 月" != base_month
              or base_ver not in m.group(3)):
            errors.append(
                f"图鉴页页眉与基线不一致（应写「{base_month} ｜ {base_ver}」"
                f"，生成器里改 BASE_MONTH / BASE_VER）: {cat_page.name}"
            )

    # 10. 参考区「总结型页面」必须能到达图鉴层
    #     速查表与成长路线是总结型页面，新条目落地后它们不会自动更新 ——
    #     这是站内已知盲区，此前靠人工记得去补，现在改成机器记得。
    reachable: set[str] = set()
    for rel in SUMMARY_PAGES:
        p = CONTENT / rel
        if not p.exists():
            warnings.append(f"参考区页面缺失: {rel}")
            continue
        reachable |= set(re.findall(r"\.\./entries/([a-z0-9-]+)\.md", p.read_text(encoding="utf-8")))
    unreachable = [s for s in CATALOG_SLUGS if s not in reachable]
    if unreachable:
        errors.append(
            "参考区到不了这些图鉴条目（总结型页面不会自动更新，需手工补链）: "
            + "、".join(f"{s}.md" for s in unreachable)
        )

    # 11. llms.txt —— AI 的第一入口，此前没有任何检查器覆盖
    #     它手写着条目数、篇数、篇目录与参考区清单。漂移时页面读者未必发现，
    #     但 AI 会照着错的清单去引用 —— 所以它的护栏优先级不低于正文。
    llms = CONTENT / "llms.txt"
    if not llms.exists():
        errors.append("缺少 content/llms.txt（面向 AI 的入口索引）")
    else:
        text = llms.read_text(encoding="utf-8")
        counts = re.findall(r"(\d+) 个条目", text)
        if not counts:
            errors.append("llms.txt 里找不到条目计数声明（声明缺失必须响，不能静默通过）")
        for c in set(counts):
            if int(c) != n_entries:
                errors.append(f"llms.txt 计数不一致: 写的是「{c} 个条目」，实际 {n_entries} 个")
        g = GROUP_DECL_RE.search(text)
        if not g:
            errors.append("llms.txt 里找不到「分N篇」的篇数声明")
        elif cn2int(g.group(1)) != n_groups:
            errors.append(f"llms.txt 篇数不一致: 写的是 {g.group(1)}篇，nav 实际 {n_groups} 篇")
        for slug in sorted(set(re.findall(r"/(?:entries|docs)/([a-z0-9-]+)/", text))):
            if not (
                (CONTENT / "entries" / f"{slug}.md").exists()
                or (CONTENT / "docs" / f"{slug}.md").exists()
            ):
                errors.append(f"llms.txt 列了不存在的页面: {slug}")
        missing_docs = [
            p.stem
            for p in sorted((CONTENT / "docs").glob("*.md"))
            if p.stem != "index" and f"/docs/{p.stem}/" not in text
        ]
        if missing_docs:
            errors.append(
                "llms.txt 参考区未列出这些参考页: " + "、".join(missing_docs)
            )

    # 12. llms.txt 的「最后更新」必须等于站内数据的最新抓取日
    #
    # 为什么需要：llms.txt 是给 AI 爬虫读的「这份资料有多新」的唯一声明，而它
    # **没有任何东西在维护** —— 2026-10-18 审查发现它写 2026-10-17，而站内已有
    # 4 份脚本缓存是 2026-10-18 抓的。数字小的偏差不会让任何页面报错，只会让
    # 引用本站的智能体/fl 读者以为数据比实际旧（或新）。
    llms_path = CONTENT / "llms.txt"
    if llms_path.exists():
        text = llms_path.read_text(encoding="utf-8")
        m_upd = re.search(r"^最后更新：(\d{4}-\d{2}-\d{2})\s*$", text, re.MULTILINE)
        fetched_dates: list[str] = []
        # 跳过 .gitignore 里的缓存（items_full.json 由 CI 每次重抓，日期随当天变动；
        # 拿它当判据会让「本地刚抓过数据」与「仓库状态」混为一谈）。
        ignored = {
            line.strip()
            for line in (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.strip().startswith("#")
        }
        for cache in sorted((ROOT / "scripts" / "data").glob("*.json")):
            if f"scripts/data/{cache.name}" in ignored:
                continue
            try:
                payload = json.loads(cache.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                continue
            if isinstance(payload, dict) and isinstance(payload.get("fetched"), str):
                fetched_dates.append(payload["fetched"])
        if not m_upd:
            errors.append("llms.txt 缺少「最后更新：YYYY-MM-DD」声明")
        elif fetched_dates:
            newest = max(fetched_dates)
            if m_upd.group(1) != newest:
                errors.append(
                    f"llms.txt 的「最后更新」是 {m_upd.group(1)}，"
                    f"但 scripts/data/ 里最新的抓取日是 {newest} —— "
                    f"更新数据后忘了改这一行（它是 AI 爬虫判断新鲜度的唯一依据）"
                )

    # 13. 汇总
    print("=" * 60)
    print(f"内容文件总数: {len(md_files)}")
    print(f"百科条目数:   {n_entries}")
    n_content = sum(1 for _n, _s, c in nav_groups.values() if c)
    print(f"分区数:       {n_groups}（内容篇 {n_content} + 栏目 {n_groups - n_content}）")
    print(f"nav 目标数:   {len(nav_targets)}")
    print(f"内部链接数:   {link_count}")
    print(f"标签总数:     {len(tagmap)}")
    print("=" * 60)

    if warnings:
        for w in warnings:
            print(f"  [警告] {w}")
    if errors:
        print(f"校验失败，共 {len(errors)} 个问题:")
        for e in errors:
            print(f"  [错误] {e}")
        return 1
    print(
        "✅ 校验通过：nav 完整、无断链、骨架齐整、计数与标签一致、无直引号残留、表格边界规范；"
        "页眉覆盖齐全、参考区可达全部图鉴、llms.txt 与实际一致。"
    )
    return 0


if __name__ == "__main__":
    _setup_console()
    sys.exit(main())
