# 教材版本对照（mappings）贡献指南

对应 Issue #11（沪教版等其他教材版本）。

> **运行时映射以 [`docs/hujiao-mapping-plan.md`](hujiao-mapping-plan.md) 为准。** 站点现在只读 `data/mappings/hujiao-math.json`（连字符文件名、`entries` 以 `topicId` 为键、`term` 为 1/2）。没有映射条目的知识点在页面上写「该版本暂未覆盖」，不退回人教版的册次。本文继续只约束尚未迁走的下划线贡献文件（目前只剩 `sd54_math.json`，格式与校验见下），它们页面不读取；文中「审核后合并进 topic 的 `mappings`」的做法，运行时不走。

## 方案

不另做一套沪教版知识点库。知识点（`data/topics.json`）仍然按人教版编排：`grade`、`semester`、`chapter` 就是人教版的册次和章节，缺省就是人教版。其他版本只回答一个问题：**同一个知识点，在该版本教材里排在哪一册、哪一单元**。

知识点本身（名称、先修边、题库、课标对齐）各版本共用。版本之间知识点的取舍和粒度有差异，这套对照只做「大致位置」，不保证一一对应。

## 数据格式

### 1. topic 上的可选字段 `mappings`

```json
{
  "id": "cnm_p158",
  "name": "最大公因数",
  "grade": 5,
  "semester": "下",
  "chapter": "五年级下册 第2单元 因数与倍数",
  "mappings": {
    "hujiao_math": {"grade": 5, "term": "上", "unit": "（单元名）", "chapter": "（章节名）"}
  }
}
```

（上面的数值只用来说明形状，不是真实对照。）

- `mappings` 是对象，键是**版本 id**：小写字母、数字、下划线，写成 `<版本拼音>_<学科>`，如 `hujiao_math`（沪教版）、`sujiao_math`（苏教版）、`beishida_math`（北师大版）。苏教、北师大等用同一格式。
- 人教版**不写**进 `mappings`（`renjiao_math`、`pep_math` 会被校验拒绝），它就是 topic 自己的 `grade` / `semester` / `chapter`。
- 值是对照条目：

| 字段 | 必填 | 说明 |
|---|---|---|
| `grade` | 是 | 该版本教材里的年级，整数（1–9；高中沿用本库的 10–14 编号） |
| `term` | 是 | `上` / `下` / `全`（沪教版称第一、第二学期，分别写 `上`、`下`） |
| `unit` | 否 | 单元（或章）名称，非空字符串 |
| `chapter` | 否 | 节 / 课时名称，非空字符串 |
| `note` | 否 | 与人教版取舍不同、拆合并等需要说明的地方 |

- 没有对照的知识点**不要**写 `mappings`（空对象会被拒绝）；缺省不会触发任何校验错误。
- 目前 `topics.json` 里没有任何 topic 带 `mappings`。

### 2. 贡献用的对照表文件 `data/mappings/<版本 id>.json`

直接改 `topics.json`（一个很大的文件）不利于 PR 审阅，所以贡献走独立的小文件，审核通过后再由维护者合并进各 topic 的 `mappings`。

```json
{
  "edition": "hujiao_math",
  "label": "沪教版（上海教育出版社）数学",
  "status": "draft",
  "source": "对照依据：教材名称、版次、目录页或网址、查证日期",
  "entries": [
    {"topicId": "cnm_p158", "grade": 5, "term": "上", "unit": "…", "chapter": "…"}
  ]
}
```

- `status`：`example`（示例，仅演示格式）、`draft`（有依据，待核）、`reviewed`（已另一人对照教材核过）。`draft` 和 `reviewed` 必须写 `source`。
- 文件名必须以 `edition` 开头；示例文件叫 `<edition>.example.json`，`status` 必须是 `example`，至多 10 条。
- `entries[].topicId` 必须是已存在的正式知识点，同一文件里不能重复；`*_math` 文件只能对照数学点，`*_english` 文件只能对照英语点；`grade`、`term`、`unit`、`chapter`、`note` 规则同上。

仓库里现有的 `data/mappings/hujiao_math.example.json` 只有 6 条**占位**数据，没有对照沪教版教材核对，不能当沪教版目录用。

## 怎么提 PR

1. 先确认你手上有可核对的依据：教材目录页、教师用书目录、教育部门或出版社公开目录，并记下版次和查证日期。**不要凭记忆填**，也不要从别的网站整页复制。
2. 复制示例文件为 `data/mappings/<版本 id>.json`，把 `status` 改成 `draft`，写好 `label` 和 `source`。
3. 从 `data/topics.json` 里按年级找到对应知识点，逐条填 `topicId`、`grade`、`term`，目录里有单元名就填 `unit`。**一次提交一个年级或一册**，方便审阅。
4. 版本之间取舍不同的（该版本没有这个知识点、或把几个点合讲）：没有的知识点直接不写；合讲的在 `note` 里说明。
5. 本地跑 `python3 scripts/validate.py`，应当输出 `VALIDATION PASSED`，并在「教材版本对照」一行看到你的条目数。
6. 提 PR，描述里写清依据和覆盖范围（例如「沪教版一年级第一、第二学期，已覆盖 X 个」），不要写成全册已对齐。

## 现状和限制

- 本文这些下划线文件，前端**不读取**。图谱、诊断读的是 `data/mappings/hujiao-math.json`（见 `docs/hujiao-mapping-plan.md`）；站点里的「教材版本」选择属于站点功能，不在本仓范围。
- 缺映射的知识点不会被隐藏：描述、先修、题库照常，目录里归入「该版本暂未覆盖」，不显示人教版的年级册次；先修回溯不看版本。
- 对照表覆盖不全是正常状态，不要为了凑满而填占位值。
- 江苏线三套教材的初中映射在 `data/mappings/` 下，按「版本-学科-学段」命名：苏科版数学、物理、生物（`suke-math-junior.json`、`suke-physics-junior.json`、`suke-biology-junior.json`）、苏教版生物（`sujiao-biology-junior.json`）、译林版英语初中（`yilin-english-junior.json`，与小学 `yilin-english.json` 合并加载）。目录依据与审核裁决见 `docs/suke-catalog-20261220.md`；现行版（苏科版数学九下、译林版九下）的条目 note 以「provisional：现行版依据，待修订版出版后复核。」开头。
- 沪科技版（`hukeji`，上海科学技术出版社）初中数学映射为 `hukeji-math-junior.json`（292 条，章号第1至26章贯通，grade 7–9），与同版本键下已有的物理、化学、生物映射并存；平台无沪科技版小学与高中数学册，不收录。目录依据与存疑复核见 `docs/hukeji-math-catalog-20261221.md`；现行版九下条目 note 以「provisional：现行版依据，待修订版出版后复核。」开头。
- 青岛版（`qingdao`，青岛出版社）已收录 2026-12-22：数学小学映射 `qingdao-math.json`（250 条，六三制 12 册，grade 1–6，单元级）、数学初中映射 `qingdao-math-junior.json`（292 条，6 册，grade 7–9，章/节）、科学小学映射 `qingdao-science.json`（99 条，六三制 12 册，grade 1–6，只落课名相同或内容对应的课）。五四制数学 10 册、科学 10 册未收录；平台无青岛版高中数学与初中科学。站点只为数学提供青岛版版本选择，科学无版本选择器，科学映射文件随站发布供对照使用。目录留档见 `docs/qingdao-catalog-20261222.md`。
- 湘教版（`xiangjiao`，湖南教育出版社）已收录 2026-12-23：数学初中映射 `xiangjiao-math-junior.json`（273 条，6 册，grade 7–9，章/节）、数学高中映射 `xiangjiao-math-senior.json`（249 条，4 册，grade 10–11，章/节）、地理初中映射 `xiangjiao-geography-junior.json`（51 条，4 册，grade 7–8，章/节）、地理高中映射 `xiangjiao-geography-senior.json`（94 条，5 册，grade 10–12，章/节），共 19 册全收录。平台没有湘教版小学，数学高中没有选择性必修第三册（本体选必三的计数原理、概率统计只在目录实际覆盖时落到选必第一册、第二册）。数学九下无修订标，按现行版处理，该册条目 note 以「provisional：现行版依据，待修订版出版后复核。」开头；九上第4章与九下第1章同为二次函数，二次函数本体点落九上。高中年级、学期按册序推断。目录依据与存疑复核见 `docs/xiangjiao-catalog-20261223.md`。
- 华东师大版（`huashida`，华东师范大学出版社）已收录 2027-01-01：数学初中映射 `huashida-math-junior.json`（299 条，6 册，grade 7–9，章/节；七上至九上 5 册为 2022 课标修订版，章号第1至24章，九下为现行版沿用第26至28章且条目 note 以「provisional：现行版依据，待修订版出版后复核。」开头）；同时增补华东师大版独有或缺失知识点 8 点（`cnm_317`–`cnm_324`）。平台没有华东师大版小学与高中数学册，不收录；目录留档见 `docs/huashida-math-catalog-20270101.md`。
- 科普版（`kepu`，科学普及出版社）已收录 2027-01-02：英语小学映射 `kepu-english.json`（246 条，三年级起点 8 册，grade 3–6，Unit/Lesson 与栏目；三上至四下、五上、六上 6 册为 2022 课标修订版，五下、六下 2 册为现行版且条目 note 以「provisional：现行版依据，待修订版出版后复核。」开头）；同时增补科普版独有或缺失小学英语知识点 17 点（`cne_p289`–`cne_p305`）。本次只收小学，一、二年级无此教材，初中与高中在站内切换科普版时回退本体、不误标未覆盖；目录留档见 `docs/kepu-english-catalog-20270102.md`。
- 外研社版（`waiyan`，外语教学与研究出版社）小学段已扩展收录 2027-01-02：英语小学映射 `waiyan-english.json`（236 条，刘兆义主编三年级起点 8 册，grade 3–6，Welcome/Starter/Unit 与栏目；三上至四下、五上、六上 6 册为 2022 课标修订版，五下、六下 2 册为 2013 审定现行版且条目 note 以「provisional：现行版依据，待修订版出版后复核。」开头），与既有初中段 `waiyan-english-junior.json`（孙有中主编 2022 课标修订新版 5 册，134 条，九下未上架）沿用同一版本键 `waiyan` 按学段合并加载；小学与初中为不同主编、不同教材体系，不把小学标成「新版」，亦与旧版初中 `waiyan-old`（Module 制）无关。同时增补外研社版小学缺失知识点 15 点（`cne_p306`–`cne_p320`）。一、二年级无此教材，高中暂未收录，站内选外研版时一、二年级与高中回退本体、不误标未覆盖；目录留档见 `docs/waiyan-english-primary-catalog-20270102.md`。
- 苏教版（`sujiao`，江苏凤凰教育出版社）小学科学已扩展收录 2027-01-02：科学小学映射 `sujiao-science.json`（232 条，六三制 12 册，grade 1–6，一上至三下、四上、五上、六上 9 册为 2022 课标修订版，四下、五下、六下 3 册为 2019 审定现行版且条目 note 以「provisional：现行版依据，待修订版出版后复核。」开头），沿用既有版本键 `sujiao`（与小学数学 `sujiao-math.json`、初中生物 `sujiao-biology-junior.json` 并存；与初中数理生苏科版 `suke` 区分不混用）。同时增补苏教版小学科学缺失知识点 26 点（`cns_p295`–`cns_p320`）。无苏教版初中科学及五四制册次，站内科学选苏教版时仅影响小学一至六年级落点，初中七至九年级保持浙教版本体、不误标未覆盖；目录留档见 `docs/sujiao-science-catalog-20270102.md`。

## 版本排期记录（2026-12-21，来源：用户反馈）

仅记录排期，本次不做映射：

- 人教精通版小学英语：三至六年级共 8 册（2024 新版自三上起），已记录排期。现可用的替代：人教 PEP 版、外研版、译林版、北师大版小学英语映射已上线，知识点体系通用，可先用。
- 青岛版数学（小学 12 册六三制，初中 6 册）与青岛版小学科学 12 册：已收录（2026-12-22，见上）；五四制（数学、科学各 10 册）仍未收录。
