---
description: "Scav 互动与叛徒判定：玩家 Scav 进入战局时，全场 AI Scav 对你默认中立。这条和平协议没有第二条：它不是靠关系、不是靠声望、也不是…"  # 自动生成
tags:
  - 机制
  - 战斗
  - AI
  - 中期
---
# Scav 互动与叛徒判定 (Scav Relations & Traitor)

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
| **类型** | 阵营互动规则 |
| **触发对象** | 玩家 Scav ↔ AI Scav / Scav Boss / 护卫 |
| **核心概念** | 叛徒（Traitor）状态 |
| **判定基准** | **造成伤害**，不需要击杀 |
| **持续时间** | 当局剩余时间（跨不过这一局） |
| **配套账本** | Fence 声望（Karma） |

</div>

---

## 💡 核心机制

### 1. 中立是默认值，不是承诺

玩家 Scav 进入战局时，全场 AI Scav 对你**默认中立**。这条和平协议没有第二条：它不是靠关系、不是靠声望、也不是靠运气维持，而是靠**你不去伤害任何一个 Scav 阵营成员**。

### 2. 叛徒判定的三个要点

| 要点 | 规则 |
|------|------|
| **触发条件** | 对任何非叛徒的 Scav、Scav Boss、Boss 护卫**造成任何伤害** |
| **是否要杀死** | 不需要。打中就打上了标签 |
| **后果范围** | 你会被标记为叛徒，**当局内所有 AI Scav 立即转为敌对** |

也就是说，塔科夫里的“翻脸”是**一次性的、不可撤销的、全场的**。误伤一枪和蓄意屠杀在判定上没有区别——差别只在声望账本上。

<div class="tk-fig" data-search-exclude>

<svg viewBox="0 0 680 204" width="100%" role="img" xmlns="http://www.w3.org/2000/svg" font-family="inherit">
<title>Scav 叛徒判定的三步</title>
<desc>对任何非叛徒的 Scav、Scav Boss 或 Boss 护卫造成任何伤害，不需要杀死，就会被立即标记为叛徒，当局内所有 AI Scav 立刻转为敌对。这个判定是一次性的、不可撤销的、全场的。</desc>

<text x="40" y="30" font-size="14" font-weight="500" fill="#1C1A17">打中一枪，全场就翻脸</text>

<rect x="40" y="48" width="170" height="70" fill="#FBF3DF" stroke="#D7B26A" stroke-width="0.5"/>
<text x="125" y="72" font-size="12.5" font-weight="500" fill="#1C1A17" text-anchor="middle">造成任何伤害</text>
<text x="125" y="94" font-size="10.5" fill="#5C5850" text-anchor="middle">任何非叛徒的 Scav /</text>
<text x="125" y="110" font-size="10.5" fill="#5C5850" text-anchor="middle">Boss / Boss 护卫</text>

<path d="M212 83 L246 83" fill="none" stroke="#8F8368" stroke-width="1.2" marker-end="url(#a2)"/>

<rect x="250" y="48" width="170" height="70" fill="#FAECEC" stroke="#C99A9A" stroke-width="0.5"/>
<text x="335" y="72" font-size="12.5" font-weight="500" fill="#A32B2B" text-anchor="middle">立即标记为叛徒</text>
<text x="335" y="94" font-size="10.5" fill="#5C5850" text-anchor="middle">不需要杀死，</text>
<text x="335" y="110" font-size="10.5" fill="#5C5850" text-anchor="middle">打中就算</text>

<path d="M422 83 L456 83" fill="none" stroke="#8F8368" stroke-width="1.2" marker-end="url(#a2)"/>

<rect x="460" y="48" width="170" height="70" fill="#FAECEC" stroke="#C99A9A" stroke-width="0.5"/>
<text x="545" y="72" font-size="12.5" font-weight="500" fill="#A32B2B" text-anchor="middle">全场 AI Scav 敌对</text>
<text x="545" y="94" font-size="10.5" fill="#5C5850" text-anchor="middle">当局内立即生效，</text>
<text x="545" y="110" font-size="10.5" fill="#5C5850" text-anchor="middle">不限于你打过的那只</text>

<rect x="40" y="138" width="590" height="44" fill="#F4F2ED" stroke="#C2BAA6" stroke-width="0.5"/>
<text x="58" y="158" font-size="11" fill="#1C1A17">一次性 · 不可撤销 · 全场</text>
<text x="58" y="174" font-size="10.5" fill="#5C5850">误伤一枪和蓄意屠杀在判定上没有区别 —— 差别只在声望账本上。</text>

<defs>
<marker id="a2" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
<path d="M2 1L8 5L2 9" fill="none" stroke="#8F8368" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
</marker>
</defs>
</svg>

<span class="tk-fig__cap">很多人以为「打死才算叛徒」，实际判定只看**有没有造成伤害**。所以手滑打中队友、误伤路过的 Scav，后果和主动屠杀完全一样。</span>
</div>

### 3. 被标记之后会发生什么

- 视野内的 AI Scav 直接开火，不再有警告期；
- 巡逻队会被调用过来，整局都处于被围猎的状态；
- **其他玩家 Scav 击杀你不会有任何代价**，而且能拿到声望奖励——你会成为全场的合法猎物；
- 你的撤离路线要按“全图对我敌对”重新规划。

### 4. 反过来：击杀叛徒是有收益的

这是这套系统里少见的正收益项：**击杀一名已经被标记为叛徒的 Scav，声望上升**。前提是你自己在这一局没有误伤过无辜的 Scav——否则你也是叛徒，猎人与猎物的身份会同时成立。

### 5. 声望决定“中立”的质量

叛徒判定与声望是两套规则：**判定只看行为，声望看累计**。声望高低改变的是和平期的待遇：

| 声望区间 | 待遇 |
|----------|------|
| **高（约 +6 及以上）** | Scav 冷却更短、出生装备更好、可选撤离点更多；**AI Scav 会听从指令甚至协同作战**，**大多数 Boss 视你为中立**（官方列出的例外是 **Killa、掠夺者系首领、Zryachiy**）；Fence 开放额外折扣货架（社区口径为 30% 折扣） |
| **中（正数区间）** | 常规中立：AI 不主动攻击，合作撤离与车辆撤离可正常进行 |
| **低（约 -5 及以下）** | **AI Scav 见即开火**，BTR 司机拒载；部分城市服务（付费车辆撤离等）对相关角色也会关门 |

> 声望的具体分值区间与折扣幅度随版本调整，此处只标机制分界，数值以游戏内为准。

### 6. 三条稳定涨声望的路

1. **合作撤离**（与另一方阵营一起撤离）——单次收益最高，也最依赖运气与人数；
2. **车辆撤离**——PMC 付费坐车，是单人也能稳定执行的涨值方式；
3. **Scav 正常撤离 / 完成 Scav 任务**——细水长流型，每次少量但风险最低。

---

## 📊 一局之内的决策树

```
进图为玩家 Scav
   │
   ├─ AI Scav 中立，玩家 Scav 未知
   │
   ├─ 想安全撤离 ──► 不开枪、绕开高价值区、走合作或常规撤离
   │
   └─ 想抢一波 ──► 评估代价：
        ├─ 打死一个 AI Scav      → 全场敌对，本局后半段硬仗
        ├─ 打死一个玩家 Scav     → 声望损失更重，且对方可能只是路过
        └─ 打死一个叛徒          → 声望上升，正当收益
```

关键不在“能不能动手”，而在**动手之后你还剩多少局内资源**——叛徒状态的代价是路线、时间和心态，不是一笔分数。

---

## 🧭 实战要点

1. **先认人再开枪**：轮廓、行为、声音三件套见[敌我识别与身份判断](iff.md)。
2. **误伤要立刻止损**：既然标签已经贴上，就别再指望“还能谈”——直接按叛徒局打。
3. **合作撤离是最划算的一笔**：只有一次机会，但一次顶很多局。
4. **别为了杂货当叛徒**：一局抢来的破烂，换不回被压低的声望与冷却。
5. **声望是长期资产**：高声望的 Scav 模式是**稳定产出**，低声望的 Scav 模式是**定期挨打**。
6. **猎杀叛徒看时机**：等对方先动手再介入，你既拿到正当性，也拿到信息。

---

## ⚠️ 常见错误

- **以为“打伤了不算”**：判定看伤害，不看击杀。
- **以为声望高可以豁免叛徒判定**：不能。声望只改变和平期待遇，不改变叛徒规则。
- **把玩家 Scav 当 AI Scav 一起打**：对玩家动手在声望账本上更贵。
- **成为叛徒后还按原路线撤离**：整局 AI 都在找你，路线必须重写。
- **忽略声望下限的连锁影响**：司机拒载、AI 见即开火，会同时堵掉撤离与收益两条路。

---

## 💬 老兵经验

- Scav 之间没有友谊，只有还没开枪。

- 你把枪口抬高一寸，Fence 的账本上就多记一笔。

---

## 📖 延伸阅读

- [声望与 Karma](karma.md) — 逐项加减分与两条成长主线
- [PMC 与 Scav](pmc-scav.md) — 两种角色的收益结构差异
- [AI 行为逻辑](ai-behavior.md) — AI 的侦测与追击规则

---

## 🔗 相关条目

- [敌我识别与身份判断](iff.md) — 判敌的全部线索
- [阵营关系与交战规则](engagement-rules.md) — 面对 PMC / Boss / Raider / Rogue 各该怎么办
- [遇敌处置与接战决策](contact-drill.md) — 遇到人时先躲还是先开枪
- [Scav 指挥与随从系统](scav-command.md) — 声望换来的指挥权：六个指令与随从
- [组队与协作](squads.md) — 友伤与队伍纪律
- [撤离点详解](extraction-points.md) — 合作与付费撤离的条件

## 📚 所有条目

📖 [查看全部 99 个条目](index.md)

⬆️ **[回到顶部](#top)**

**最后更新**: 2026年9月<br>
**贡献者**: GTX950L<br>
**License**: CC BY-NC-SA 4.0
