---
description: "保险机制：来源：二级（英文 EFT Wiki）。忠诚度越高，保费越便宜——同一件装备，高忠诚度下的保险费明显更低。"  # 自动生成
tags:
  - 机制
  - 入门
  - 经济
---
# 保险机制 (Insurance)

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
| **类型** | 经济保护机制 |
| **提供者** | **Prapor / Therapist / Jaeger**（三家，三档价位与速度；忠诚度越高保费越便宜）｜ 来源：二级（英文 EFT Wiki）。**注意不是 Skier**——他不提供保险服务 |
| **保的是什么** | 武器、护甲、背包、胸挂、容器、钥匙等**装备类**物品 |
| **不保什么** | **安全箱 / 钥匙 / 近战武器 / 臂章 / 容器 / 热成像设备与瞄具 / 消耗品（食物、药品、弹药、手雷）** |
| **承保地图** | **除实验室、迷宫、破冰船之外的全部地图**——这三张图丢失的物品，保险商不返还 |
| **回收条件** | 阵亡后，若尸体未被其他玩家**完全搜刮**，物品会在延迟期后通过邮件返还 |

</div>

---

## 💡 核心机制

### 1. 基本流程

1. 进图前，在商人处为装备栏与背包内的物品投保（按物品价值的小比例收费）；
2. raid 中阵亡；
3. 若你的物品**没有被其他玩家拿走**，商人会在一段延迟后把物品寄回；
4. 从商人邮件页面免费领取。

### 2. 什么情况能拿回来

- **没人拿走**：尸体位置偏僻、或对手没翻你的包——物品原样返还；
- **对方翻了但没拿完**：剩下的照样寄回；
- **Scav 杀死你**：AI Scav 通常不搜刮装备，保险返还率极高。

<div class="tk-fig" data-search-exclude>

<svg viewBox="0 0 680 218" width="100%" role="img" xmlns="http://www.w3.org/2000/svg" font-family="inherit">
<title>保险返还判定流程</title>
<desc>进图前投保、raid 中阵亡之后，只有「物品还在尸体上」才返还。能拿回的三种情况是没人拿走、对手翻了但没拿完、被 Scav 杀死；拿不回的两种是被玩家搜刮拿走、以及 MIA 超时未撤离。</desc>

<text x="40" y="26" font-size="14" font-weight="500" fill="#1C1A17">投保不等于一定赔：只有一种情况能拿回来</text>

<rect x="40" y="44" width="150" height="46" fill="#F4F2ED" stroke="#B5AC96" stroke-width="0.5"/>
<text x="115" y="72" font-size="12" fill="#1C1A17" text-anchor="middle" dominant-baseline="central">进图前投保</text>

<path d="M190 67 L228 67" fill="none" stroke="#8F8368" stroke-width="1.2" marker-end="url(#ar)"/>

<rect x="230" y="44" width="150" height="46" fill="#F4F2ED" stroke="#B5AC96" stroke-width="0.5"/>
<text x="305" y="72" font-size="12" fill="#1C1A17" text-anchor="middle" dominant-baseline="central">raid 中阵亡</text>

<path d="M380 67 L418 67" fill="none" stroke="#8F8368" stroke-width="1.2" marker-end="url(#ar)"/>

<rect x="420" y="44" width="200" height="46" fill="#FBF3DF" stroke="#D7B26A" stroke-width="0.5"/>
<text x="520" y="72" font-size="12" fill="#1C1A17" text-anchor="middle" dominant-baseline="central">物品还在尸体上？</text>

<path d="M520 90 L520 102 L395 102 L395 108" fill="none" stroke="#4A5D2A" stroke-width="1.2" marker-end="url(#ar)"/>
<path d="M520 90 L520 102 L575 102 L575 108" fill="none" stroke="#A32B2B" stroke-width="1.2" marker-end="url(#ar)"/>
<text x="432" y="97" font-size="10" fill="#4A5D2A">是</text>
<text x="588" y="97" font-size="10" fill="#A32B2B">否</text>

<rect x="300" y="110" width="190" height="88" fill="#EEF2E2" stroke="#8FA86B" stroke-width="0.5"/>
<text x="395" y="130" font-size="12" font-weight="500" fill="#4A5D2A" text-anchor="middle">能拿回</text>
<text x="395" y="150" font-size="10.5" fill="#1C1A17" text-anchor="middle">没人拿走</text>
<text x="395" y="167" font-size="10.5" fill="#1C1A17" text-anchor="middle">对手翻了但没拿完</text>
<text x="395" y="184" font-size="10.5" fill="#1C1A17" text-anchor="middle">被 Scav 杀死</text>

<rect x="510" y="110" width="130" height="88" fill="#FAECEC" stroke="#C99A9A" stroke-width="0.5"/>
<text x="575" y="130" font-size="12" font-weight="500" fill="#A32B2B" text-anchor="middle">拿不回</text>
<text x="575" y="150" font-size="10.5" fill="#1C1A17" text-anchor="middle">玩家搜刮拿走</text>
<text x="575" y="167" font-size="10.5" fill="#1C1A17" text-anchor="middle">MIA 超时未撤离</text>
<text x="575" y="184" font-size="10.5" fill="#8F8368" text-anchor="middle">尸体消失</text>

<defs>
<marker id="ar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
<path d="M2 1L8 5L2 9" fill="none" stroke="#8F8368" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
</marker>
</defs>
</svg>

<span class="tk-fig__cap">「投保」只解决「商人愿意赔」，不解决「东西还在不在」。左边三种都属于「东西没被拿走」，所以能寄回；右边两种不是价格问题，是根本没有物品可返。</span>
</div>

### 3. 什么情况拿不回来

- 被玩家搜刮拿走；
- **MIA（超时未撤离）**：人不在图内，尸体消失，保险基本无从谈起。

### 4. 三家保险商：快慢与领取期都是明码

**保险不是「买了就等」——它是三档明码标价的服务**，选哪家取决于「你多久能回来取」：

| 保险商 | 返还时长 | 领取期（超时作废） | 价位 |
|--------|----------|--------------------|------|
| **Prapor** | **12–20 小时** | **7 天（168 小时）** | 最便宜 |
| **Therapist** | **6–10 小时** | **10 天（240 小时）** | 比 Prapor 贵（约 1.2–1.4 倍） |
| **Jaeger** | **1–2 小时** | **1 天（24 小时）** | 最快，领取期也最短 |

来源：二级（英文 EFT Wiki）。**忠诚度越高，保费越便宜**——同一件装备，高忠诚度下的保险费明显更低。

**有四个加成会改这张表**（都在[藏身处](hideout.md)/版本档位的范围内）：

| 加成 | 效果 | 来源 |
|------|------|------|
| **情报中心升到 2 级** | 返还时间 **−20%**（藏身处管理技能到精英级时 **−30%**） | 二级（官方数据端点；逐级见[藏身处模块详解](hideout-modules.md#materials)） |
| **黑边版（Edge of Darkness）** | 返还时间 **−30%** | 二级（英文 EFT Wiki） |
| **「The Unheard」版** | **领取期翻倍** | 二级（英文 EFT Wiki） |
| **热门地图与高峰时段** | 返还更慢——死于人挤人的图，寄回也更慢 | 社区口径 |

<div class="tk-note tk-note--warn" markdown>

> **⚠️ 一处来源分歧（登记待核）**：**中文 Wiki 与英文 Wiki 记的不是同一套数**——中文版写「Prapor **24–36 小时** / Therapist **12–24 小时**」且**没有 Jaeger**；英文版是本表这套。站内采信**英文版**（维护更勤）。**引用时请附版本基线，并以游戏内保险界面显示的时长为准。**

</div>

### 5. 三类「以为保了、其实不赔」的例外

这三条比价格重要——**赔不到的时候，前面省下的都不算省**：

| 情形 | 结果 |
|------|------|
| **MIA（超时未撤离）** | 身上的投保装备**不返还**（人没出来，尸体也不再产生）。**脱水死亡同样算 MIA** |
| **投保的容器里装着未投保的东西** | **只返还容器本身**，里面的未投保物品不赔。同理，**投保的弹匣只返还空匣**，里面的子弹不赔 |
| **在实验室 / 迷宫 / 破冰船丢失** | 保险商**不返还**——这三张图不在承保范围内 |

**一条推论**：**「投保背包」不等于「背包里的东西也保了」**。用「投保容器」可以一次给里面所有物品上保险（对容器投保时，内容物会被一并投保），但**买来的、别人给的、任务发的东西如果没被单独投保，就真的不赔**。

### 6. 赛季模式：保险可能被禁用

自 1.1 赛季系统（2026-08）起，赛季模式通过**全局修改器**调整规则，其中一项就是**赛季 PvP 中禁用保险**。换句话说：

- 持久档案（PvP / PvE）：保险照旧；
- 赛季角色：进图前要默认“死了就是全损”重做装备预算。

> **这条有英文 EFT Wiki 的记载佐证**：该 Wiki 对**第一赛季 KORD BREACH** 的记载是「**本季保险服务不由任何商人提供**」——与站内写法一致（站内进一步限定了「赛季 PvP」）。**这是本条目前最硬的一条边界**：赛季里的全损不是运气差，是规则。

赛季修改器每个赛季都可能不同，进赛季前先看角色创建页的修改器清单（详见[重大版本更新史](../docs/version-history.md)）。

---

## 🧭 实战要点

1. **每一枪都买保险**：保险费相对装备价值是零头，养成“进图先全选投保”的肌肉记忆。
2. **保险决定敢带什么**：买保险的玩家可以带中等装备进图，死几次也不伤筋动骨——这是穷人维持装备循环的关键。
3. **赛季角色另算**：赛季 PvP 保险被禁用，配装按“全损”预算，别把持久档案的习惯带进赛季。
4. **Scav raid 是保险回收器**：哪怕活下来，Scav 身上白捡的装备也构成收益；死了保险大概率回来，双向往复。
5. **死前把值钱的小件塞保险箱**：安全箱内的物品永不丢失，保险只覆盖箱外的。
6. **别用保险替代谨慎**：保险保装备，不保心态。指望“死了会还”而乱冲，返还率会教育你。

---

## ⚠️ 常见错误

- **忘记投保**：打完一整局才发现没勾保险——最贵的学费。
- **只保枪不保包**：背包和护甲往往比枪贵。全选投保才是正确姿势。
- **MIA 误区**：以为超时失踪也走保险——通常不会，撤离时限同样重要。
- **重装不保险**：越是贵的套装越要保，裸奔反而无所谓。

---

## 💬 老兵经验

- 保险费是你交给运气的小费，绝大多数时候它连本带利还给你。

- 死不可怕，可怕的是死得毫无保障、毫无收获。

- 看见尸体别先激动——如果你死了，你也希望别人别翻你的包。

---

## 📖 延伸阅读

- [商人系统](traders.md) — 保险费率与声望的关系
- [PMC 与 Scav](pmc-scav.md) — Scav 流派与保险的配合
- [跳蚤市场](flea-market.md) — 返还装备的变现出口

---

## 🔗 相关条目

- [海关](customs.md) — 新手投保练级的标配地图
- [储备站](reserve.md) — Scav 密度高、保险返还友好的地图
- [任务系统](quests.md) — 用任务收益摊薄保险成本
- [邮件与领取](mail.md) — 返还到账后的领取期限
- [PvE 模式](pve.md) — 返还率明显更高的那一套规则
- [彩蛋与设计陷阱](easter-eggs.md) — 哪三张图保险不生效

## 📚 所有条目

📖 [查看全部 99 个条目](index.md)

⬆️ **[回到顶部](#top)**

**最后更新**: 2026年9月<br>
**贡献者**: GTX950L<br>
**License**: CC BY-NC-SA 4.0
