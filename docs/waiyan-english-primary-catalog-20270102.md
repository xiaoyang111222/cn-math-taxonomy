# 外研社版（刘兆义主编）小学英语目录留档（2027-01-02）

对应 `data/mappings/waiyan-english.json`（小学英语）的目录核对依据。外研社版沿用既有版本键 `waiyan`，小学段（刘兆义主编，三年级起点 8 册）与站内既有初中段 `data/mappings/waiyan-english-junior.json`（孙有中主编，2022 课标修订新版 5 册，九下未上架）按学段合并加载；小学与初中为不同主编、不同教材体系，不把小学标成「新版」，亦不与旧版初中 `waiyan-old`（Module 制）混淆。

## 来源与核对说明

- 教材来源：外语教学与研究出版社《义务教育教科书·英语》（三年级起点，刘兆义主编），三年级上册至六年级下册共 8 册。2027-01-02 通过国家中小学智慧教育平台电子教材匿名索引逐册核对（仅作内部映射核对用途；不上站、不公开下载链接、不入库教材正文）。
- 册次与去重说明：在电子教材目录中按「小学」「英语」「外研社版（主编：刘兆义）」检索，共见 12 条记录，归并为 8 册（三年级上册含 2024/2025/2026 年度 3 条记录，取最新 2026 年度条目；三年级下册含 2024/2025 年度 2 条记录，取最新 2025 年度条目；四年级上册含 2024/2026 年度 2 条记录，取最新 2026 年度条目；其余 5 册各 1 条）。另见同出版社小学英语孙有中主编、张祖春主编条目，均不混入本次收录。小学一、二年级无此三年级起点教材。
- 提取与预览边界说明：各册详情接口的 `chapter_tree` 均为空。8 册的封面、扉页/版权页（CIP）与目录页（三上至四下、五下、六下目录在第 6 页预览图，五上、六上目录在第 7 页预览图；五上、六上 CIP 在第 2 页预览图，其余 6 册 CIP 位于书末、超出 49 页预览范围，已核对封面审定标识与扉页主编署名）及前 49 页预览图均直接目视核对抄录，未经过第三方文本转写。因公开预览图每册止于第 49 张，各册最后 1 个常规单元存在不同程度截断：
  - 三上预览止于印刷页 P44（Unit 5 末页 P45 及 Unit 6 全部 P46–P54 超出预览范围，Unit 6 仅依目录标题与前言概括作单元级核对，不编造未见页面内容）；
  - 三下、四上、四下预览均止于印刷页 P44（覆盖 Unit 1–5 完整页面及 Unit 6 前 3 页 P42–P44，Unit 6 后半及书末附录超出预览范围）；
  - 五上、六上因目录后隔一空白页，预览均止于印刷页 P41（覆盖 Unit 1–5 完整页面及 Unit 6 首面 P41，Unit 6 其余页及书末附录超出预览范围）；
  - 五下、六下预览均止于印刷页 P44（覆盖 Starter unit、Unit 1–5、Revision 1 完整页面及 Unit 6 首面 P44，Unit 6 其余页、Revision 2 及书末附录超出预览范围）。
- 体例说明：
  - **2022 课标修订版 6 册**（三上、三下、四上、四下、五上、六上，高把握度，封面均标「国家教材委员会专家委员会审核通过 2024」，扉页署「主编：刘兆义；执行主编：罗少茜」）：
    - 三上设 `Welcome unit` + `Unit 1–6`（共 7 单元），三下至六上每册设 `Unit 1–6`（各 6 单元），合计 37 个单元；书后均附 `More activities`、`Plays`、`Words and expressions`、`Vocabulary`、`Proper nouns`。
    - 三上至五上常规单元栏目结构统一为 `Ready to learn`、`Story time`、`Language in use`、`Let's do it!`、`Phonics`、`Self-check`（五上起 `Ready to learn` 页另附 `In this unit, you will:` 学习目标框）；六上常规单元栏目结构为 `Ready to learn`（附 `In this unit, you will:`）、`Reading time`、`Language in use`、`Let's do it!`、`Everyday English`（含 `Useful expressions` 框）、`Self-check`（六上无独立 `Phonics` 栏目）。
  - **现行版 2 册（provisional）**（五下、六下，封面与扉页标「教育部审定 2013」，书名带「（三年级起点）」，扉页署「主编：刘兆义；编者：朱腊梅、雷军」）：
    - 每册设 `Starter unit`、`Unit 1–3`、`Revision 1`、`Unit 4–6`、`Revision 2`（共 9 个单元/复习模块），书后附 `Supplementary activities`、`Two plays` / `A play`、`Word list`、`Vocabulary`、`Proper names`；单元内按编号活动组织（含对话、故事、阅读、Pairwork/Groupwork、Grammar/Language puzzle 等），无独立 `Phonics` 栏目。这 2 册对应的映射条目 `note` 均以 `provisional：现行版依据，待修订版出版后复核。` 开头。
- 跨册重叠说明：因五下、六下尚未换为 2022 课标修订版，与已修订册次存在明显主题重叠：
  - 现行版五下 `Unit 2 Life in the Arctic` 与修订版五上 `Unit 3 The ice world` 重叠（极地地理与假期故事）；
  - 现行版五下 `Unit 4 In town` 与修订版四上 `Unit 2 In town` 重叠（城镇设施与问路指路）；
  - 现行版五下 `Unit 5 On the beach` 与修订版五上 `Unit 4 I love the sea!` 重叠（海滨现在进行时活动与海洋动物救助故事）；
  - 现行版六下 `Unit 2 Food and health` 与修订版六上 `Unit 1 Good food, good health` 重叠（彩虹饮食、健康膳食与饮食习惯建议）；
  - 现行版六下 `Unit 4 My heroes` 与修订版六上 `Unit 5 Powerful earth` 的英雄人物话题重叠。
  - 映射原则：同主题内容优先落入 2022 课标修订版 6 册；仅在修订版 6 册未覆盖、且现行版五下/六下可见预览页明确呈现的条目（如五下 `Starter` 问所有权与出行方式、`Unit 1` 电话请示与 must/have to、`Unit 3` 频率副词操练，六下 `Starter` 询问来源地与英文书信、`Unit 1` 家庭成员家谱与一般过去时一般疑问句、`Unit 3` 英文日记阅读）落入现行版册次并标 `provisional`。

## 册次与版别清单

| 册次 | 学科 | 学段 | 版别 | 审定/出版信息（封面、扉页或 CIP） | 书名原文 | 出版社 | 内容 ID |
|---|---|---|---|---|---|---|---|
| 三年级上册 | 英语 | 小学 | 2022 课标修订版 | 国家教材委审核通过 2024（2026 年度条目；CIP 在书末未入预览） | （根据2022年版课程标准修订）义务教育教科书·英语 三年级上册 | 外语教学与研究出版社 | `2147a86f-ff8b-dcdb-e1f7-386dd70e66bf` |
| 三年级下册 | 英语 | 小学 | 2022 课标修订版 | 国家教材委审核通过 2024（2025 年度条目；CIP 在书末未入预览） | （根据2022年版课程标准修订）义务教育教科书·英语 三年级 下册 | 外语教学与研究出版社 | `908567fb-3ad3-c299-d075-6129c64f9aa9` |
| 四年级上册 | 英语 | 小学 | 2022 课标修订版 | 国家教材委审核通过 2024（2026 年度条目；CIP 在书末未入预览） | （根据2022年版课程标准修订）义务教育教科书·英语 四年级上册 | 外语教学与研究出版社 | `9d2c353b-1c7f-150b-d59b-9b878d3e8638` |
| 四年级下册 | 英语 | 小学 | 2022 课标修订版 | 国家教材委审核通过 2024（CIP 在书末未入预览） | （根据2022年版课程标准修订）义务教育教科书·英语 四年级下册 | 外语教学与研究出版社 | `9a553639-4521-4cce-aa9f-09281b1a653b` |
| 五年级上册 | 英语 | 小学 | 2022 课标修订版 | 国家教材委审核通过 2024；CIP 2024.10 | （根据2022年版课程标准修订）义务教育教科书·英语 五年级上册 | 外语教学与研究出版社 | `17edec76-0f9d-451d-a131-8bdc41912684` |
| 五年级下册 | 英语 | 小学 | 现行版（provisional） | 教育部审定 2013（CIP 在书末未入预览） | 义务教育教科书·英语（三年级起点）五年级下册 | 外语教学与研究出版社 | `2d8172eb-6fda-4c76-bd93-8af135046d9a` |
| 六年级上册 | 英语 | 小学 | 2022 课标修订版 | 国家教材委审核通过 2024；CIP 2024.6 | （根据2022年版课程标准修订）义务教育教科书·英语 六年级上册 | 外语教学与研究出版社 | `d8309204-6817-4c4f-9e23-6b410a5f55db` |
| 六年级下册 | 英语 | 小学 | 现行版（provisional） | 教育部审定 2013（CIP 在书末未入预览） | 义务教育教科书·英语（三年级起点）六年级下册 | 外语教学与研究出版社 | `aa01baf9-e504-49de-bb89-2d195c1ad391` |

## 外研社版小学英语（刘兆义主编）各册完整目录

以下单元名与栏目结构抄录自各册目录页与可见预览页（不含词表、句型与课文正文）。

### 三年级上册（2022 课标修订版，共 7 单元）

常规单元栏目：`Ready to learn`、`Story time`、`Language in use`、`Let's do it!`、`Phonics`、`Self-check`（`Welcome unit` 直接编号编排，无红底栏目条）；书后附 `More activities`（P55）、`Plays`（P81）、`Words and expressions`（P86）、`Vocabulary`（P93）、`Proper nouns`（P100）。预览止于 P44。

- **Welcome unit Let's begin!**（P2）
- **Unit 1 Hello, hello!**（P6）
- **Unit 2 Colourful world**（P14）
- **Unit 3 Numbers are fun!**（P22）
- **Unit 4 My school things**（P30）
- **Unit 5 In my classroom**（P38；末页 P45 超出预览范围）
- **Unit 6 Meet my family**（P46；超出预览范围，仅依目录与前言概括核对）

### 三年级下册（2022 课标修订版，共 6 单元）

单元栏目：`Ready to learn`、`Story time`、`Language in use`、`Let's do it!`、`Phonics`、`Self-check`；书后附 `More activities`（P51）、`Plays`（P77）、`Words and expressions`（P82）、`Vocabulary`（P89）、`Proper nouns`（P98）。预览止于 P44。

- **Unit 1 All about feelings**（P2）
- **Unit 2 Know your body**（P10）
- **Unit 3 Looking good!**（P18）
- **Unit 4 Rain or sun, it's fun**（P26）
- **Unit 5 Days of the week**（P34）
- **Unit 6 Time to eat!**（P42；预览见 P42–P44，P45 起超出预览范围）

### 四年级上册（2022 课标修订版，共 6 单元）

单元栏目同三下；书后附 `More activities`（P51）、`Plays`（P77）、`Words and expressions`（P82）、`Vocabulary`（P88）、`Proper nouns`（P96）。预览止于 P44。

- **Unit 1 I love sports!**（P2）
- **Unit 2 In town**（P10）
- **Unit 3 Cool jobs**（P18）
- **Unit 4 Let's shop!**（P26）
- **Unit 5 Shapes are fun!**（P34）
- **Unit 6 Our animal friends**（P42；预览见 P42–P44，P45 起超出预览范围）

### 四年级下册（2022 课标修订版，共 6 单元）

单元栏目同四上；书后附 `More activities`（P51）、`Plays`（P77）、`Words and expressions`（P82）、`Vocabulary`（P88）、`Proper nouns`（P94）。预览止于 P44。

- **Unit 1 Around the clock**（P2）
- **Unit 2 All year round**（P10）
- **Unit 3 That's my room**（P18）
- **Unit 4 Friends for life**（P26）
- **Unit 5 A great day out**（P34）
- **Unit 6 Fun times**（P42；预览见 P42–P44，P45 起超出预览范围）

### 五年级上册（2022 课标修订版，共 6 单元）

单元栏目：`Ready to learn`（含 `In this unit, you will:` 目标框）、`Story time`、`Language in use`、`Let's do it!`、`Phonics`、`Self-check`；书后附 `More activities`（P49）、`Plays`（P75）、`Words and expressions`（P82）、`Vocabulary`（P87）、`Proper nouns`（P94）。预览止于 P41。

- **Unit 1 My school is cool**（P1）
- **Unit 2 School activities are fun!**（P9）
- **Unit 3 The ice world**（P17）
- **Unit 4 I love the sea!**（P25）
- **Unit 5 Work it out!**（P33）
- **Unit 6 Big days**（P41；预览仅见首面 P41，P42 起超出预览范围）

### 五年级下册（现行版，provisional，共 7 教学单元 + 2 复习模块）

单元内以编号活动组织（含歌曲歌谣、对话、故事、短文阅读、Pairwork/Groupwork、Grammar/Language puzzle 等），无独立 `Phonics` 栏目；书后附 `Supplementary activities`（P58）、`Two plays`（P68）、`Word list`（P72）、`Vocabulary`（P76）、`Proper names`（P82）。预览止于 P44。

- **Starter unit Join in again**（P2）｜已核预览主题：综合复习（字母歌、家庭、职业、钟点、将来计划、出行方式与所有权问答）
- **Unit 1 Phone calls**（P8）｜已核预览主题：电话用语、手机用途、必须与三单动词语法练习
- **Unit 2 Life in the Arctic**（P14）｜已核预览主题：北极自然与假期故事（与修订版五上 Unit 3 重叠）
- **Unit 3 Television**（P20）｜已核预览主题：电视节目喜好与频率副词表达
- **Revision 1**（P26）｜综合复习
- **Unit 4 In town**（P32）｜已核预览主题：城镇场所与问路指路（与修订版四上 Unit 2 重叠）
- **Unit 5 On the beach**（P38）｜已核预览主题：海滨活动与幼海豹救助故事（与修订版五上 Unit 4 重叠）
- **Unit 6 Adventures**（P44；预览仅见首面无文字动作图，P45 起超出预览范围）
- **Revision 2**（P50；超出预览范围）

### 六年级上册（2022 课标修订版，共 6 单元）

单元栏目：`Ready to learn`（含 `In this unit, you will:` 目标框）、`Reading time`、`Language in use`、`Let's do it!`、`Everyday English`（含 `Useful expressions` 框）、`Self-check`，无独立 `Phonics` 栏目；书后附 `More activities`（P49）、`Plays`（P75）、`Words and expressions`（P82）、`Vocabulary`（P86）、`Proper nouns`（P90）。预览止于 P41。

- **Unit 1 Good food, good health**（P1）
- **Unit 2 Let's travel!**（P9）
- **Unit 3 Call of the wild**（P17）
- **Unit 4 Time flies!**（P25）
- **Unit 5 Powerful earth**（P33）
- **Unit 6 Winter fun**（P41；预览仅见首面 P41，P42 起超出预览范围）

### 六年级下册（现行版，provisional，共 7 教学单元 + 2 复习模块）

单元内以编号活动组织（含诗歌、对话、故事、短文阅读、Pairwork/Groupwork 等），无独立 `Phonics` 栏目；书后附 `Supplementary activities`（P58）、`A play`（P71）、`Word list`（P73）、`Vocabulary`（P77）、`Proper names`（P83）。预览止于 P44。

- **Starter unit Join us**（P2）｜已核预览主题：职业理想、综合词汇复习、来源地问答与英文书信读写
- **Unit 1 My cousins and I**（P8）｜已核预览主题：亲属与家谱、出生地与澳大利亚文化、一般过去时一般疑问句
- **Unit 2 Food and health**（P14）｜已核预览主题：彩虹蔬果与健康饮食建议（与修订版六上 Unit 1 重叠）
- **Unit 3 Mary's diary**（P20）｜已核预览主题：英文日记过去时阅读、城堡故事与周末计划
- **Revision 1**（P26）｜综合复习
- **Unit 4 My heroes**（P32）｜已核预览主题：中外英雄人物事迹与传说故事（与修订版六上 Unit 5 英雄话题重叠）
- **Unit 5 I love reading**（P38）｜已核预览主题：阅读习惯、经典书目与读书海报
- **Unit 6 The world of my dreams**（P44；预览仅见首面理想和平世界主题，P45 起超出预览范围）
- **Revision 2**（P50；超出预览范围）

## 未收录说明

- 小学一、二年级：外研社版小学英语（刘兆义主编）为三年级起点，无一、二年级教材；站内选外研版时，一、二年级回退人教版本体，不误标未覆盖。
- 初中英语（七年级上册至九年级上册）：站内已收录外研社版初中英语（孙有中主编，2022 课标修订新版 5 册，九下未上架），见 `data/mappings/waiyan-english-junior.json`，与本文件同属版本键 `waiyan` 并按学段合并加载；另旧版初中 `waiyan-old`（Module 制）保持独立，与本套小学教材无关联。
- 高中英语：平台虽有外研社版高中英语，但不在本次收录范围内；站内选外研版时，高中段回退人教版本体，不误标未覆盖。
