---
description: "弹药与穿深等级：面对穿护甲的敌人，穿透力不足的子弹大部分动能被护甲吸收，实际传递到身体的伤害大打折扣。这就是“敌人被我打了半梭子却没事”…"  # 自动生成
tags:
  - 装备
  - 弹药
  - 核心数值
---
# 弹药与穿深等级 (Ammo & Penetration)

<div class="tk-ver" data-search-exclude markdown>

> 版本基线：2026 年 12 月 ｜ 1.4.0.0（第二赛季 UNTAR Control）｜ 数据来源：官方补丁说明（一级）、英文 EFT Wiki 与 tarkov.dev（二级）  
> 本页数值随版本调整，引用时请附加「以当前版本为准」。

</div>

<a id="top"></a>

---

## 📸 基本信息

<div class="tk-kv-wrap" markdown>

| 项目 | 信息 |
|------|------|
| **类型** | 核心装备数值 |
| **核心属性** | 穿透力（穿透等级）、伤害、护甲伤害、精度、后坐、子弹初速 |
| **弹药分级** | 社区通行口径为 1–6 级穿透档位 |
| **金科玉律** | **一把便宜的枪 + 顶级弹药 > 一把顶级枪 + 垃圾弹药** |

</div>

---

## 💡 核心机制

### 1. 穿透力决定一切

面对穿护甲的敌人，**穿透力不足的子弹大部分动能被护甲吸收**，实际传递到身体的伤害大打折扣。这就是“敌人被我打了半梭子却没事”的唯一原因。

### 2. 穿透等级 1–6 级（社区通行口径）

| 档位 | 大致定位 | 常见示例（示例随版本变动，以游戏内为准） |
|------|----------|------------------------------------------|
| 1 级 | 只能打无甲 / Scav | 部分手枪弹 |
| 2 级 | 对轻甲勉强 | 9x19 PST gzh 等基础弹 |
| 3 级 | 对二级甲可靠 | 5.45 PS 等标准军用弹 |
| 4 级 | 对三级甲有效 | 5.45 BT 等改进弹 |
| 5 级 | 对四级甲有效 | 7.62x51 M62、5.56 M855A1 等 |
| 6 级 | 对高甲依然致命 | 5.45 BS / 7N39、5.56 M995、7.62x51 M61 / M993 等顶级弹 |

<div class="tk-fig" data-search-exclude>

<svg viewBox="0 0 680 156" width="100%" role="img" xmlns="http://www.w3.org/2000/svg" font-family="inherit">
<title>穿深值与可对付的护甲等级对照</title>
<desc>横轴为弹药穿透力 0 到 70，色带按 P 大于等于 (N-1) 乘 10 的判据分成六档：无甲、2 级到 6 级。轴上标出 PS 28、M62 42、BS 54、M993 65 四款弹药的位置，与正文表格一致。</desc>

<text x="40" y="26" font-size="14" font-weight="500" fill="#1C1A17">穿深值落在哪一段，就能打穿到哪一级甲</text>
<text x="40" y="45" font-size="11" fill="#5C5850">判据：P ≥ (N−1) × 10　｜　轴上四个点取自正文档位表的示例</text>

<rect x="60" y="58" width="80" height="34" fill="#EDEFF1" stroke="#C2BAA6" stroke-width="0.5"/>
<rect x="140" y="58" width="80" height="34" fill="#DCE1E6" stroke="#C2BAA6" stroke-width="0.5"/>
<rect x="220" y="58" width="80" height="34" fill="#C8D0D8" stroke="#C2BAA6" stroke-width="0.5"/>
<rect x="300" y="58" width="80" height="34" fill="#AFBAC6" stroke="#C2BAA6" stroke-width="0.5"/>
<rect x="380" y="58" width="80" height="34" fill="#93A2B2" stroke="#C2BAA6" stroke-width="0.5"/>
<rect x="460" y="58" width="160" height="34" fill="#6E8199" stroke="#C2BAA6" stroke-width="0.5"/>

<text x="100" y="79" font-size="11" fill="#5C5850" text-anchor="middle">无甲</text>
<text x="180" y="79" font-size="11" fill="#1C1A17" text-anchor="middle">2 级</text>
<text x="260" y="79" font-size="11" fill="#1C1A17" text-anchor="middle">3 级</text>
<text x="340" y="79" font-size="11" fill="#1C1A17" text-anchor="middle">4 级</text>
<text x="420" y="79" font-size="11" fill="#1C1A17" text-anchor="middle">5 级</text>
<text x="540" y="79" font-size="11" fill="#F5F4F0" text-anchor="middle">6 级</text>

<text x="60" y="108" font-size="10" fill="#7A6E4F" text-anchor="middle">0</text>
<text x="140" y="108" font-size="10" fill="#7A6E4F" text-anchor="middle">10</text>
<text x="220" y="108" font-size="10" fill="#7A6E4F" text-anchor="middle">20</text>
<text x="300" y="108" font-size="10" fill="#7A6E4F" text-anchor="middle">30</text>
<text x="380" y="108" font-size="10" fill="#7A6E4F" text-anchor="middle">40</text>
<text x="460" y="108" font-size="10" fill="#7A6E4F" text-anchor="middle">50</text>
<text x="620" y="108" font-size="10" fill="#7A6E4F" text-anchor="middle">70</text>

<line x1="284" y1="58" x2="284" y2="120" stroke="#3D4A5C" stroke-width="1.5"/>
<circle cx="284" cy="58" r="3.5" fill="#3D4A5C"/>
<text x="284" y="136" font-size="10.5" fill="#1C1A17" text-anchor="middle">PS 28</text>

<line x1="396" y1="58" x2="396" y2="120" stroke="#3D4A5C" stroke-width="1.5"/>
<circle cx="396" cy="58" r="3.5" fill="#3D4A5C"/>
<text x="396" y="136" font-size="10.5" fill="#1C1A17" text-anchor="middle">M62 42</text>

<line x1="492" y1="58" x2="492" y2="120" stroke="#3D4A5C" stroke-width="1.5"/>
<circle cx="492" cy="58" r="3.5" fill="#3D4A5C"/>
<text x="492" y="136" font-size="10.5" fill="#1C1A17" text-anchor="middle">BS 54</text>

<line x1="580" y1="58" x2="580" y2="120" stroke="#3D4A5C" stroke-width="1.5"/>
<circle cx="580" cy="58" r="3.5" fill="#3D4A5C"/>
<text x="580" y="136" font-size="10.5" fill="#1C1A17" text-anchor="middle">M993 65</text>
</svg>

<span class="tk-fig__cap">横轴为穿透力，色带为「能稳定对付的甲级」。同一款弹在 40 与 50 之间时，打 5 级甲已经够、打 6 级还不够 —— 这就是「档位」和「对甲判定」两套口径的分界。</span>
</div>

<div class="tk-note tk-note--warn" markdown>

> ⚠️ 游戏内部是连续“穿深值”，1–6 级是社区归纳档位；具体数值每版本都可能调整，**进游戏看弹药明细再决定买哪盒**。
>
> 📐 **档位与甲级的换算关系**：**档位 N ≈ 能有效对付 N−1 级甲**，判据只有**下限**一步：`穿深 P ≥ (N−1) × 10`（所以 6 档能同时容下穿深 50 与 115 的弹）。本条 6 组示例全部符合这条换算：PS 28 → 3 档、BT 37 → 4 档、M62 42 → 5 档、M855A1 44 → 5 档、BS 54 → 6 档、M993 65 → 6 档。**要逐（弹 × 甲级）的原始判定，看[弹药选型速查表](ammo-table.md) 的「对 1–6 级护甲」一节** —— 那一节按官方补丁说明的口径算：「穿透力比护甲有效耐久高 15 即保证穿透」「完好甲的有效耐久 ≈ 甲级 × 10」。
>
> **两条口径不冲突、也不互相替代**：档位是**弹的档次**（社区归纳，用于选型对话），对甲判定是**逐格结论**（官方判据，用于「这条能不能打那件甲」）。

</div>

### 3. 伤害与护甲伤害是两回事

- **伤害**：对血量的潜在杀伤；
- **护甲伤害**：对护甲耐久的损耗——高护甲伤害的弹能把敌人的甲快速“打碎”，为后续穿透铺路。
- 有些弹伤害高穿深深但后坐巨大，有些精度极高但穿深平平——**没有全能弹，只有场景弹**。

### 4. 弹药也要“配甲”

对方的甲等级决定你要带什么弹。打 labs 带 2 级弹是笑话，打 Scav 带 6 级弹是浪费——**按目标人群配弹**。

---

## 🧭 实战要点

1. **预算优先给弹药**：固定套路是“枪可以便宜，弹必须到位”。
2. **记住三档分水岭**：能穿三级甲、能穿四级甲、能穿六级甲。买弹时问自己：我今天可能遇到穿几级甲的人？
3. **Scav 局用低档弹省钱**，PMC 局按地图升级：海关 3 级够用，实验室 5 级起步。
4. **留意弹药交易限制**：部分高端弹有跳蚤/商人获取限制，见[跳蚤市场](flea-market.md)。

---

## ⚠️ 常见错误

- **只看伤害数字**：60 伤害的 2 级弹打 4 级甲，伤害全是纸面。
- **满弹匣混装**：不同弹药混在一个弹匣里，第二发可能就是那发“没打穿”。
- **囤垃圾弹**：背包里三种子弹，实战里没有一种够穿。

---

## 💬 老兵经验

- 别人问我推荐什么枪，我只问回去：你带什么弹？

- 弹药是消耗品里唯一不能省的。省子弹的钱，都会用死亡来补交。

---

## 📖 延伸阅读

- [弹道与穿透机制](ballistics.md) — 穿深的底层结算逻辑
- [护甲与头盔](armor.md) — 穿深的对手：护甲等级
- [机制速查表](../docs/mechanics.md) — 一页速查

---

## 🔗 相关条目

- [弹药选型速查表](ammo-table.md) — 按对手的护甲等级反推今天带哪盒弹
- [枪械改装](gunsmith.md) — 枪与弹的搭配
- [实验室](labs.md) — 高穿弹的刚需场景

## 📚 所有条目

📖 [查看全部 99 个条目](index.md)

⬆️ **[回到顶部](#top)**

**最后更新**: 2026年10月<br>
**贡献者**: GTX950L<br>
**License**: CC BY-NC-SA 4.0
