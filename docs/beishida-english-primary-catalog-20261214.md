# 北师大版小学英语目录抄录（2026-12-14）

对应 `data/mappings/beishida-english.json`（小学）的依据。

## 来源与接口

来源：国家中小学智慧教育平台电子教材（tch_material），版本标签北师大版，学科英语，学段小学，提供方北京师范大学出版社。没有登录，没有使用令牌，只读平台公开分片和公开预览图。

- 元数据：`https://s-file-2.ykt.cbern.com.cn/zxx/ndrs/resources/tch_material/part_100.json` 至 `part_102.json`、`https://s-file-1.ykt.cbern.com.cn/zxx/ndrs/resources/tch_material/part_103.json`，共 3,565 条记录，2026-12-14 筛选。版本标签北师大版、学段小学、学科英语的记录共 12 条。
- 详情接口：`https://s-file-2.ykt.cbern.com.cn/zxx/ndrv2/resources/tch_material/details/<内容 ID>.json`。12 条记录的详情都取过，`chapter_tree` 为空（与既有北师大目录文档一致），所以没有接口目录。单元名和栏目名读自各册电子教材预览图里的 Contents 页，逐册看过原图，OCR 只用来建索引，抄录以原图为准。
- 预览图：每条记录 `custom_properties.preview` 里有 49 页预览图（Slide01 至 Slide49）。

小学语文是统编版，平台没有北师大版小学语文，本文件与小学语文无关。

## 册次与内容 ID

12 条记录是同一套书的 8 册加重复上架：三年级到六年级的上、下册，其中三年级上册有 3 条、三年级下册有 2 条、四年级上册有 2 条记录，其余各册 1 条。同一册只取一条，取用年度标签最新的一条（三年级下册两条中 2025年度比 2024年度新），其余记在最后一列。

| 册次 | 版别 | 取用的内容 ID | 平台更新时间 | 重复上架的记录 |
|---|---|---|---|---|
| 三年级上册 | 新版 | `90e397d2-df7b-e14d-d50a-f9728d36547d`（2026年度） | 2026-08-26 | `463b7f17-3252-a215-f2b5-3ef2a98bc85d`（2024年度，2026-01-22）、`6a39a134-3ddf-b8c8-4a03-236cfde8d555`（2025年度，2026-01-22） |
| 三年级下册 | 新版 | `6f91cdd6-99b8-63fd-5c1a-7ac5a56be009`（2025年度） | 2026-02-26 | `d580ae4f-d167-44ae-bd33-c842b3f0abf8`（2024年度，2026-01-22） |
| 四年级上册 | 新版 | `20cad53d-664f-d980-2937-54b738d68870`（2026年度） | 2026-08-26 | `ac9053fd-ac1e-4aad-ad21-90e69779ec69`（2024年度，2026-01-22） |
| 四年级下册 | 新版 | `6b109156-89f6-4e9d-8a73-e429f7987df5` | 2026-03-02 | 无 |
| 五年级上册 | 新版 | `acc12d6c-7996-4a76-8d42-cb20b3749496` | 2026-10-03 | 无 |
| 五年级下册 | 旧版 | `414c33cd-2d9d-48bc-a25b-c705a1482730` | 2026-09-04 | 无 |
| 六年级上册 | 新版 | `50ca9a33-30da-45b2-9a71-f969817b2974` | 2026-10-03 | 无 |
| 六年级下册 | 旧版 | `997f42d2-9de3-4c33-9eb0-d841ff277bac` | 2026-03-02 | 无 |

版别依据：

- 新版：平台书名含「根据2022年版课程标准修订」；封面写北师大版，Contents 为 Unit 1 至 Unit 6（第 6 单元是 Review）加 Wonderful world、Word bank。三年级上册版权页写主编陈则航，2024年7月第1版，2026年7月第3次印刷，ISBN 978-7-303-29978-2；四年级上册版权页写 2025年7月第1版，2026年7月第2次印刷，ISBN 978-7-303-30799-9；五年级上册版权页写 2026年7月第1版第1次印刷，ISBN 978-7-303-32005-9；六年级上册版权页写 2026年7月第1版第1次印刷，ISBN 978-7-303-32007-3。三年级下册、四年级下册没有看到版权页（预览图只到 Contents 之后的正文开头），按书名和 Contents 判为新版，这一点是推断，不是版权页证据。
- 旧版：五年级下册、六年级下册平台书名是「义务教育教科书·英语（三年级起点）」，不含 2022 修订字样；封面写「教育部审定 2013」「三年级起点」，单元编号接着上学期排为 Unit 7 至 Unit 12（新版每册都从 Unit 1 起），栏目名与新版也不同（Progress Check、Vocabulary、Word List、Verb Forms）。五年级下册封面主编署王蔷，Ken Methold。这两册与新版小学英语不是同一套编写，按旧版处理，条目 note 以「provisional：旧版依据，待新版上架后复核。」开头。
- 平台没有五年级起点的册，也没有一、二年级的册：北师大版小学英语从三年级开始，一、二年级无此教材。

重复记录只用来补充语法栏的依据（见下文），不改变取用 ID。重复记录的预览图：`463b7f17`、`6a39a134`、`ac9053fd` 只下载并读了 Slide01 至 Slide10；`d580ae4f` 下载了完整 49 页。带 Grammar 栏的 Contents 只在 `463b7f17`（三上，2024年度）和 `d580ae4f`（三下，2024年度）里见到；`6a39a134`（三上，2025年度）和 `ac9053fd`（四上，2024年度）的前 10 页没有语法栏，其余重复记录和各册取用记录都没有。

## 核对范围

预览图每册 49 页。前面是封面、版权页、致同学、人物介绍、Contents、Let's begin 和第一单元标题页，之后是正文，只公开前面一小段，其余平台没有给：

| 册次 | 正文公开到 | 没公开的部分 |
|---|---|---|
| 三年级上册 | Unit 4 第 3 课开头（Slide49） | Unit 4 第 3 课后半、Unit 5、Unit 6、Wonderful world |
| 三年级下册 | Unit 4 第 3 课 | Unit 5、Unit 6、Wonderful world。另外取用记录紧接 Unit 1 标题页（Slide07）的 Slide08、Slide09 是 XML 错误文件，不是图片，读不了，Unit 1 第 1 课的内容没有核对到 |
| 四年级上册 | Unit 4 第 3 课 | Unit 5 My holiday、Unit 6 |
| 四年级下册 | Unit 4 第 3 课 | Unit 5 Weather and us、Unit 6 |
| 五年级上册 | Unit 4 第 3 课 | Unit 5 Living in a community、Unit 6 |
| 五年级下册（旧版） | Unit 10 第 2 课（Slide49 为 p48） | Unit 11 Weather、Unit 12 Review |
| 六年级上册 | Unit 4 第 3 课（Slide49 为 p42） | Unit 5 Feeling the art、Unit 6 |
| 六年级下册（旧版） | Unit 10 Review 1 开头（Slide49 为 p47） | Unit 10 之后 |

核对方法：每册 Contents 页看原图抄录（OCR 对出版社名等有错字，以原图为准）；公开正文页先用 OCR 建索引，落点所依据的课文、句型页再看原图。看过原图的页包括每册 Contents，三年级上册 Slide16（字母表）、三年级下册 Slide15 / Slide27 / Slide39（a、e、i 的语音页）、四年级上册 Slide28（What's new 与语调）、四年级下册 Slide15（What's new 与 ee/ea/ir/ur）和 Slide39（a_e、i_e、u_e）、六年级上册 Slide28（fl、pl、bl）等。没有读过的页和没有公开的页不写进落点依据。

本套书每单元大致分 4 课（Lesson 1 至 Lesson 4），另有 What's new（语法点归纳）、Sounds and words（语音）、Story、Reading time、Project、What do you know 等栏目。Contents 页只列到单元，**没有语法栏名**，所以新版册落点的 chapter 一律不写，依据写在 note 里（单元名加课题或 What's new 页的原句）。

**语法栏名只有一个来源：三年级上册和三年级下册的重复记录。** 这两条较早印次的记录（三上 `463b7f17-3252-a215-f2b5-3ef2a98bc85d`，三下 `d580ae4f-d167-44ae-bd33-c842b3f0abf8`）在 Slide04 有一页 Grammar 目录，按单元列出栏目名和例句。取用记录（较新印次）没有这一页。较早印次的单元名与取用记录不完全相同（三上的 Unit 2 在较早印次叫 School life，取用记录叫 Going to school；较早印次 Contents 末尾是 Wonder Magazine p71），所以这些栏目名只能说明较早印次的内容，不能保证新印次不变。落点用到它们时，chapter 写栏目名，note 写明「依据较早印次（2024年度记录）语法栏」「新印次正文未公开，待复核」。其余六册（四上至六下）没有这样的页，不写 chapter。

## 目录

括号里是页码。新版册 Unit 6 都是 Review，页码 61。

### 三年级上册（新版，6 单元）

- Unit 1 Family（1）
- Unit 2 Going to school（13）
- Unit 3 Learning（25）
- Unit 4 Friends（37）
- Unit 5 My home（49）
- Unit 6 Review（61）
- Wonderful world（71）；Word bank（76）；Stick or match（79）

较早印次（`463b7f17`）Slide04 的语法栏（单元编号对应，单元名与取用记录不同）：

- Unit 1：Meeting and greeting（Hello. Hi. What's your name? My name is … I'm …）；Introducing family members（This is my dad. Who's …?）
- Unit 2：Talking about school things（Is this your …? Yes, it is. / No, it isn't.）；Introducing people, activities and places at school（This/That is … Let's …）
- Unit 3：Talking about school subjects and preferences（Do you like maths? Yes, I do. / No, I don't.）
- Unit 4：Describing appearances（What does she look like? She has …）；Talking about preferences（Do you like oranges? …）；Expressing injury（My … hurts.）
- Unit 5：Talking about the location（Where is …? Is he in …? Yes, he is. / No, he isn't.）；Talking about toys（What's this? It's …）

### 三年级下册（新版，6 单元）

- Unit 1 More about me（1）
- Unit 2 We are different（13）
- Unit 3 Going outdoors（25）
- Unit 4 Travelling around（37）
- Unit 5 I love China（49）
- Unit 6 Review（61）
- Wonderful world（70）；Word bank（75）；Stick or match（79）

较早印次（`d580ae4f`）Slide04 的语法栏：

- Unit 1：Asking about ages（How old are you? I'm …）；Talking about preferences and hobbies（What colour do you like? Do you like reading? …）
- Unit 2：Talking about family members' jobs and hobbies（What does he/she like? Does he/she like …? What does he/she do? He/She is …）；Expressing feelings（I'm … Let me give you a hug.）
- Unit 3：Asking information about a farm（What animals do you have? I have …）；Describing routes（Go over …）；Talking about favourite season（What's your favourite season? My favourite season is … I like …）
- Unit 4：Giving suggestions and reasons（Let's go by … It's …）；Asking and showing the way（How can we go there? Is there …? Where is …? Walk along the street …）
- Unit 5：Introducing China（In my eyes, it's red. It's big and beautiful.）；Treating guests（Would you like …? Yes, please.）

### 四年级上册（新版，6 单元）

- Unit 1 Back to school（1）
- Unit 2 The animal world（13）
- Unit 3 Playing and having fun（25）
- Unit 4 Places around us（37）
- Unit 5 My holiday（49）
- Unit 6 Review（61）
- Wonderful world（70）；Word bank（75）

### 四年级下册（新版，6 单元）

- Unit 1 People I love（1）
- Unit 2 Sports（13）
- Unit 3 We can do it（25）
- Unit 4 Using the time（37）
- Unit 5 Weather and us（49）
- Unit 6 Review（61）
- Wonderful world（70）；Word bank（75）

### 五年级上册（新版，6 单元）

- Unit 1 Welcoming seasons（1）
- Unit 2 Staying healthy（13）
- Unit 3 A better me（25）
- Unit 4 Doing chores（37）
- Unit 5 Living in a community（49）
- Unit 6 Review（61）
- Wonderful world（70）；Word bank（75）

### 五年级下册（旧版，6 单元，编号 Unit 7 至 Unit 12）

- Unit 7 Days of the Week（3）
- Unit 8 Time（17）
- Unit 9 Day and Night（31）
- Unit 10 Activities（45）
- Unit 11 Weather（59）
- Unit 12 Review（73）
- Progress Check（82）；Vocabulary（86）；Word List（88）

### 六年级上册（新版，6 单元）

- Unit 1 Growing（1）
- Unit 2 Changes（13）
- Unit 3 Into space（25）
- Unit 4 Travelling（37）
- Unit 5 Feeling the art（49）
- Unit 6 Review（61）
- Wonderful world（70）；Word bank（75）；Table of verbs（78）

### 六年级下册（旧版，6 单元，编号 Unit 7 至 Unit 12）

- Unit 7 Vacation（3）
- Unit 8 Music（17）
- Unit 9 The Year 2050（31）
- Unit 10 Review 1（45）
- Unit 11 Review 2（53）
- Unit 12 Review 3（61）
- Vocabulary（69）；Word List（71）；Verb Forms（73）

8 册共 48 个单元，每册 6 个。

## 学期记法

grade、term 按北师大版的实际册次记：三上 3/1，三下 3/2，四上 4/1，四下 4/2，五上 5/1，五下 5/2，六上 6/1，六下 6/2（term 1 为上册，2 为下册）。不按知识点本体里的年级挪（本体里 cne_p067 描述朋友标四年级，北师大版把外貌描述放在三年级上册 Unit 4，就记 3/1）。unit 写 Unit 标题，如 `Unit 1 Family`；旧版册 unit 写 `Unit 7 Days of the Week`，沿用书上的编号。chapter 只在有较早印次语法栏名时写，其余不写。一、二年级没有北师大版教材，没有条目。

同一知识点在多册都有对应时，只取最早一册，其余册次在 note 里提一句，不重复落点。「最早一册」指内容确实讲到这个知识点的最早一册，只部分相关的更早册次不算（例如 cne_p130 的 Is there 句型，三年级下册 Unit 4 第 3 课只有问路里的一句 Is there a shop near here?，落在讲存在句型的四年级上册 Unit 4）。

## 落点

共 154 点，英语小学知识点共 275 点（`cne_p*`），落点率 56.0%，覆盖题数 616 题（每点 4 题，按 `data/questions.json` 里落点知识点的题目数合计）。

按依据分：公开页已核对 127 点，按单元主题对应的「单元级落点」23 点（其中只按单元标题的 2 点），只有较早印次语法栏或词汇表可依据、新印次正文未公开的 4 点。

chapter 只出现在三年级上册、下册，共 45 点，栏目名来自较早印次（2024年度重复记录）Slide04 的语法栏，新印次目录没有这一栏；其余六册没有 chapter。

| 册次 | 版别 | 落点数 | 其中单元级落点 |
|---|---|---|---|
| 三年级上册 | 新版 | 32 | 6 |
| 三年级下册 | 新版 | 35 | 6 |
| 四年级上册 | 新版 | 17 | 2 |
| 四年级下册 | 新版 | 23 | 2 |
| 五年级上册 | 新版 | 16 | 3 |
| 五年级下册 | 旧版（provisional） | 1 | 0 |
| 六年级上册 | 新版 | 19 | 1 |
| 六年级下册 | 旧版（provisional） | 11 | 3 |
| 合计 | | 154 | 23 |

旧版册（五年级下册、六年级下册）共 12 点，note 都以「provisional：旧版依据，待新版上架后复核。」开头，新版上架后复核。

同一知识点只落最早一册：154 个落点没有重复知识点，同一知识点在后面册次再出现的，不重复落点。「最早一册」指内容确实讲到这个点的最早一册，只部分相关的更早册次只在 note 里提一句，不落点。五年级下册、六年级下册旧版 Unit 7 至 Unit 10 讲的星期、时刻、always/often/sometimes、Shall we 等，对应的知识点大多已经落在更早的新版册（四年级上册、四年级下册、五年级上册），所以旧版册落点很少。

北师大版新总计：原有 7 个映射文件 950 个落点、3,950 题覆盖，加上本文件 154 点、616 题，现为 8 个文件 1,104 个落点、4,566 题覆盖。

### 三年级上册（32 点）

- Unit 1 Family
  - cne_p001 英语字母表：公开页已核对
  - cne_p002 字母的大写和小写：公开页已核对
  - cne_p004 辅音字母 b 的开头音（单元级）：按单元主题，公开页只对上主题
  - cne_p005 问候用语：Meeting and greeting（较早印次语法栏，公开页已核对）
  - cne_p006 be 动词 am：Meeting and greeting（较早印次语法栏，公开页已核对）
  - cne_p007 问候、告别和致谢：Meeting and greeting（较早印次语法栏，公开页已核对）
  - cne_p008 读懂自我介绍：公开页已核对
  - cne_p035 家庭成员：Introducing family members（较早印次语法栏，公开页已核对）
  - cne_p036 Who is 询问是谁：Introducing family members（较早印次语法栏，公开页已核对）
  - cne_p014 This is 与 That is：Introducing family members（较早印次语法栏，公开页已核对）
  - cne_p037 介绍家人：Introducing family members（较早印次语法栏，公开页已核对）
- Unit 2 Going to school
  - cne_p063 书包里的文具：Talking about school things（较早印次语法栏，公开页已核对）
  - cne_p064 谈论书包里有什么（单元级）：按单元主题，公开页只对上主题
  - cne_p065 读懂书包里的物品（单元级）：按单元主题，公开页只对上主题
  - cne_p059 Let's 建议句：Introducing people, activities and places at school（较早印次语法栏，公开页已核对）
  - cne_p152 祈使句：公开页已核对
  - cne_p248 It's time to 该做什么：公开页已核对
  - cne_p084 学校场所：Introducing people, activities and places at school（较早印次语法栏，公开页已核对）
- Unit 3 Learning
  - cne_p021 I like 表达喜好：Talking about school subjects and preferences（较早印次语法栏，公开页已核对）
  - cne_p051 Do you like 一般疑问句：Talking about school subjects and preferences（较早印次语法栏，公开页已核对）
- Unit 4 Friends
  - cne_p013 身体部位：Expressing injury（较早印次语法栏，公开页已核对）
  - cne_p016 读懂五官介绍（单元级）：按单元主题，公开页只对上主题
  - cne_p067 描述朋友：Describing appearances（较早印次语法栏，公开页已核对）
  - cne_p068 He has 与 I have：Describing appearances（较早印次语法栏，公开页已核对）
  - cne_p069 介绍朋友：Describing appearances（较早印次语法栏，公开页已核对）
  - cne_p020 食物（单元级）：按单元主题，公开页只对上主题
  - cne_p050 水果：Talking about preferences（较早印次语法栏，公开页已核对）
  - cne_p053 读懂水果喜好：Talking about preferences（较早印次语法栏，公开页已核对）
- Unit 5 My home
  - cne_p072 家里的房间（单元级）：较早印次依据，新印次正文未公开
  - cne_p025 玩具和礼物：Talking about toys（较早印次语法栏）
  - cne_p044 房间里的物品：较早印次依据，新印次正文未公开
  - cne_p046 询问位置：Talking about the location（较早印次语法栏）

### 三年级下册（35 点）

- Unit 1 More about me
  - cne_p009 颜色：公开页已核对
  - cne_p011 询问颜色（单元级）：Talking about preferences and hobbies（较早印次语法栏）
  - cne_p012 看图认颜色（单元级）：按单元主题，公开页只对上主题
  - cne_p027 询问年龄：Asking about ages（较早印次语法栏，公开页已核对）
  - cne_p024 1 到 10（单元级）：Asking about ages（较早印次语法栏）
  - cne_p167 爱好：Talking about preferences and hobbies（较早印次语法栏，公开页已核对）
  - cne_p029 短元音 a：公开页已核对
  - cne_p057 a-e 的读音：公开页已核对
- Unit 2 We are different
  - cne_p080 职业：Talking about family members' jobs and hobbies（较早印次语法栏，公开页已核对）
  - cne_p081 询问职业与 his、her：Talking about family members' jobs and hobbies（较早印次语法栏，公开页已核对）
  - cne_p082 介绍家人的职业：Talking about family members' jobs and hobbies（较早印次语法栏，公开页已核对）
  - cne_p083 读懂家人职业：Talking about family members' jobs and hobbies（较早印次语法栏，公开页已核对）
  - cne_p168 does 与第三人称单数：Talking about family members' jobs and hobbies（较早印次语法栏，公开页已核对）
  - cne_p172 What does he do：Talking about family members' jobs and hobbies（较早印次语法栏，公开页已核对）
  - cne_p175 感受：Expressing feelings（较早印次语法栏，公开页已核对）
  - cne_p177 询问感受并建议（单元级）：Expressing feelings（较早印次语法栏）
  - cne_p034 短元音 e：公开页已核对
  - cne_p076 长元音 e：公开页已核对
- Unit 3 Going outdoors
  - cne_p096 农场：Asking information about a farm（较早印次语法栏，公开页已核对）
  - cne_p252 农场动物与作物：Asking information about a farm（较早印次语法栏，公开页已核对）
  - cne_p017 动物（单元级）：按单元主题，公开页只对上主题
  - cne_p028 读懂数量：Asking information about a farm（较早印次语法栏，公开页已核对）
  - cne_p099 读懂农场短文（单元级）：按单元主题，公开页只对上主题
  - cne_p137 季节：Talking about favourite season（较早印次语法栏，公开页已核对）
  - cne_p138 谈论最喜欢的季节：Talking about favourite season（较早印次语法栏，公开页已核对）
  - cne_p139 读懂季节短文：Talking about favourite season（较早印次语法栏，公开页已核对）
  - cne_p260 季节活动词汇：Talking about favourite season（较早印次语法栏，公开页已核对）
  - cne_p220 季节里的活动：Talking about favourite season（较早印次语法栏，公开页已核对）
  - cne_p039 短元音 i：公开页已核对
  - cne_p062 i-e 的读音：公开页已核对
- Unit 4 Travelling around
  - cne_p159 交通工具：Giving suggestions and reasons（较早印次语法栏，公开页已核对）
  - cne_p161 说明出行方式：Giving suggestions and reasons（较早印次语法栏，公开页已核对）
  - cne_p156 左转、右转和直行：Asking and showing the way（较早印次语法栏，公开页已核对）
  - cne_p157 问路和指路：Asking and showing the way（较早印次语法栏，公开页已核对）
- Unit 5 I love China
  - cne_p078 Would you like 用餐：Treating guests（较早印次语法栏）

### 四年级上册（17 点）

- Unit 1 Back to school
  - cne_p126 There is 与 There are：公开页已核对
  - cne_p113 星期：公开页已核对
  - cne_p114 have 与 on Mondays：公开页已核对
  - cne_p117 读懂一周课程：公开页已核对
- Unit 2 The animal world
  - cne_p026 How many 问数量：公开页已核对
  - cne_p054 11 到 20：公开页已核对
  - cne_p055 How many 与 11 到 20：公开页已核对
  - cne_p040 大小和高矮（单元级）：按单元主题，公开页只对上主题
  - cne_p041 用形容词说大小高矮：公开页已核对
  - cne_p052 可数名词复数：公开页已核对
  - cne_p122 can 表示能力：公开页已核对
- Unit 3 Playing and having fun
  - cne_p148 现在进行时：公开页已核对
  - cne_p268 现在分词变化：公开页已核对
  - cne_p150 读懂正在做的事：公开页已核对
- Unit 4 Places around us
  - cne_p130 Is there 与 Are there：公开页已核对
  - cne_p155 城市场所：公开页已核对
  - cne_p214 社区场所（单元级）：按单元主题，公开页只对上主题

Unit 5 My holiday 和 Unit 6 Review 没有落点：Unit 5 正文未公开，标题 My holiday 与现有知识点没有确定的对应，不硬凑。

### 四年级下册（23 点）

- Unit 1 People I love
  - cne_p030 国家和来自哪里：公开页已核对
  - cne_p031 I am from 说明来自哪里：公开页已核对
  - cne_p032 询问来自哪里：公开页已核对
  - cne_p033 读懂来自哪里：公开页已核对
  - cne_p109 性格和外貌：公开页已核对
  - cne_p110 What is he like：公开页已核对
  - cne_p101 Whose 与名词所有格：公开页已核对
  - cne_p212 朋友的品质：公开页已核对
- Unit 2 Sports
  - cne_p246 must 与 mustn't 说班规：公开页已核对
- Unit 3 We can do it
  - cne_p121 能力动词：公开页已核对
  - cne_p123 谈论会做的事：公开页已核对
  - cne_p124 读懂能力短文：公开页已核对
  - cne_p071 u-e 的读音：公开页已核对
- Unit 4 Using the time
  - cne_p088 一天中的活动：公开页已核对
  - cne_p089 What time is it：公开页已核对
  - cne_p090 说时刻和该做的事：公开页已核对
  - cne_p091 读懂作息时刻：公开页已核对
  - cne_p133 一天的活动：公开页已核对
  - cne_p134 When do you 询问时间：公开页已核对
  - cne_p135 谈论作息：公开页已核对
  - cne_p136 读懂一天的作息：公开页已核对
  - cne_p249 读懂作息时间表（单元级）：按单元主题，公开页只对上主题
- Unit 5 Weather and us
  - cne_p092 天气（单元级）：只按单元标题，正文未公开

### 五年级上册（16 点）

- Unit 1 Welcoming seasons
  - cne_p140 月份：公开页已核对
  - cne_p261 Why 与 because 说理由：公开页已核对
  - cne_p262 读懂季节与理由短文：公开页已核对
- Unit 2 Staying healthy
  - cne_p176 should 提建议：公开页已核对
  - cne_p178 读懂感受和建议：公开页已核对
  - cne_p235 健康生活词汇（单元级）：按单元主题，公开页只对上主题
  - cne_p236 健康习惯建议：公开页已核对
  - cne_p237 读懂健康生活短文（单元级）：按单元主题，公开页只对上主题
- Unit 3 A better me
  - cne_p181 形容词比较级：公开页已核对
  - cne_p182 用 than 比较：公开页已核对
  - cne_p184 读懂比较短文：公开页已核对
- Unit 4 Doing chores
  - cne_p209 家务活动：公开页已核对
  - cne_p210 帮忙做家务：公开页已核对
  - cne_p258 频率词 often usually sometimes：公开页已核对
  - cne_p116 用 often 谈论日常：公开页已核对
- Unit 5 Living in a community
  - cne_p215 社区里人们做什么（单元级）：只按单元标题，正文未公开

### 五年级下册（1 点，旧版，provisional）

- Unit 7 Days of the Week
  - cne_p115 周末活动：公开页已核对

Unit 8 至 Unit 10 的内容（时刻、always/often/sometimes、Shall we）对应的知识点已落在更早的新版册，Unit 11 Weather、Unit 12 Review 正文未公开，所以旧版五年级下册只有 1 点。

### 六年级上册（19 点）

- Unit 1 Growing
  - cne_p185 规则动词过去式：公开页已核对
  - cne_p189 不规则动词过去式：公开页已核对
  - cne_p193 was 与 were：公开页已核对
  - cne_p144 序数词：公开页已核对
- Unit 2 Changes
  - cne_p186 Did 提问：公开页已核对
  - cne_p192 过去和现在：公开页已核对
  - cne_p194 比较过去和现在：公开页已核对
  - cne_p195 读懂今昔对比：公开页已核对
  - cne_p108 开头辅音连缀 bl、cl、fl：公开页已核对
- Unit 3 Into space
  - cne_p190 谈论去过哪里：公开页已核对
  - cne_p204 太空词汇：公开页已核对
  - cne_p206 读懂太空短文：公开页已核对
  - cne_p240 谈论太空探索：公开页已核对
- Unit 4 Travelling
  - cne_p191 读懂旅行日记：公开页已核对
  - cne_p197 读懂一封短信（单元级）：按单元主题，公开页只对上主题
  - cne_p224 Where did you go 问去向：公开页已核对
  - cne_p225 What did you do 问活动：公开页已核对
  - cne_p227 谈论假期旅行：公开页已核对
  - cne_p228 读懂假期旅行短文：公开页已核对

Unit 5 Feeling the art、Unit 6 Review 正文未公开，标题与现有知识点没有确定的对应，没有落点。

### 六年级下册（11 点，旧版，provisional）

- Unit 7 Vacation
  - cne_p241 周末活动词汇：公开页已核对
  - cne_p242 Did you 问周末活动：公开页已核对
  - cne_p243 How was your weekend：公开页已核对
  - cne_p187 谈论上周末：公开页已核对
  - cne_p223 假期活动词汇：公开页已核对
  - cne_p226 怎么去的与和谁去的：公开页已核对
- Unit 8 Music
  - cne_p254 周末计划词汇（单元级）：按单元主题，公开页只对上主题
  - cne_p255 用 will 说周末打算：公开页已核对
  - cne_p256 讨论精彩周末计划（单元级）：按单元主题，公开页只对上主题
  - cne_p257 读懂周末计划短文（单元级）：按单元主题，公开页只对上主题
- Unit 9 The Year 2050
  - cne_p205 用 will 说未来的太空生活：公开页已核对

## 没有落点的知识点

共 121 点，没有从记忆补写。分五类：语法 16 点，语音 7 点，词汇 20 点，日常表达 37 点，读写 41 点。

### 语法点（16 点）

- cne_p010 It is 说明颜色：三年级下册 Unit 1 公开页是 What colour do you like? 与颜色词，没有 It is 加颜色的句型。
- cne_p045 in、on、under：公开页没有这三个介词；三年级上册 Unit 5 较早印次语法栏是 Where is …? Is he in …?，只涉及 in，新印次正文未公开。
- cne_p073 is 和 are 说明人在哪里：较早印次三上 Unit 5 语法栏只有 Is he in …? 的单数问答，没有 are，新印次正文未公开。
- cne_p085 楼层与 first、second：目录和公开页没有楼层、序数词的讲解。
- cne_p093 It is 描述天气：天气只有四年级下册 Unit 5 Weather and us 的标题，正文未公开（该单元只落了 cne_p092 单元级）。
- cne_p097 These are 与 Those are：公开页没有 these、those。
- cne_p105 How much 询问价格：目录和公开页没有价格、购物类栏目。
- cne_p141 in 加月份：五年级上册 Unit 1 的月份课（cne_p140）没有讲 in 加月份；Reading time 的 Planting 里有 In July or August，只是文中用到，没有作为句型讲，不落点。
- cne_p147 名词性物主代词：公开页没有核对到 mine、yours 一类的讲解。
- cne_p160 must 与交通规则：四年级下册 Unit 2 的 must/mustn't 是安全提示，已落 cne_p246；交通规则情境没有核对到。
- cne_p164 be going to 一般将来时：六年级上册公开页的单元用的是过去时，旧版六年级下册 Unit 8、Unit 9 讲的是 will，没有 be going to。
- cne_p199 家规：have to 与 can't：目录和公开页没有 have to；四年级下册 Unit 2 的 must/mustn't 已落 cne_p246。
- cne_p202 用 hundred 和 thousand 说价格：目录没有价格、金钱类栏目。
- cne_p253 There be 说农场有什么：三年级下册 Unit 3 的农场课讲 What animals do you have? I have…，不是 There be；There be 句型已落在四年级上册（cne_p126、cne_p130）。
- cne_p265 更多序数词：六年级上册 Unit 1 的日期里有 22nd、6th、9th，序数词本身的讲解已落在 cne_p144；更多序数词未核对。
- cne_p271 Keep 与 No 类规则：公开页没有核对到这类规则标识。

### 其他类型

新版北师大版小学英语的单元主题（Family、Going to school、Learning、Back to school、The animal world 等）与人教 PEP 知识点本体的单元主题差异大。本体里的词汇、日常表达、读写三类点是按人教单元主题设计的，大多对不上北师大版单元；公开页只到每册 Unit 4 第 3 课，Unit 5、Unit 6 正文都没有公开。这些点只在公开页确实讲到、或单元主题确实相同且目录标题明确时才落点，其余不写，没有从记忆补写。

- 语音（7 点）：cne_p003、cne_p043、cne_p048、cne_p049、cne_p066、cne_p179、cne_p198
- 词汇（20 点）：cne_p058、cne_p077、cne_p100、cne_p104、cne_p118、cne_p125、cne_p129、cne_p151、cne_p163、cne_p171、cne_p180、cne_p196、cne_p200、cne_p201、cne_p207、cne_p229、cne_p232、cne_p238、cne_p263、cne_p270
- 日常表达（37 点）：cne_p015、cne_p018、cne_p022、cne_p060、cne_p074、cne_p086、cne_p094、cne_p098、cne_p102、cne_p106、cne_p111、cne_p119、cne_p127、cne_p131、cne_p142、cne_p145、cne_p149、cne_p153、cne_p165、cne_p169、cne_p173、cne_p183、cne_p213、cne_p216、cne_p218、cne_p230、cne_p233、cne_p239、cne_p244、cne_p250、cne_p259、cne_p264、cne_p266、cne_p269、cne_p272、cne_p273、cne_p274
- 读写（41 点）：cne_p019、cne_p023、cne_p038、cne_p042、cne_p047、cne_p056、cne_p061、cne_p070、cne_p075、cne_p079、cne_p087、cne_p095、cne_p103、cne_p107、cne_p112、cne_p120、cne_p128、cne_p132、cne_p143、cne_p146、cne_p154、cne_p158、cne_p162、cne_p166、cne_p170、cne_p174、cne_p188、cne_p203、cne_p208、cne_p211、cne_p217、cne_p219、cne_p221、cne_p222、cne_p231、cne_p234、cne_p245、cne_p247、cne_p251、cne_p267、cne_p275

逐类说明：

- 语音：三年级下册 Sounds and words 页公开了 a、a_e、e、i、i_e，四年级下册公开了 ee/ea/ir/ur（本体没有对应点）和 a_e/i_e/u_e（a_e、i_e 已在三年级下册落点，u_e 落在四年级下册），六年级上册公开了 fl/pl/bl（落 cne_p108）；短元音 o、o-e、短元音 u、元音字母归纳、五个短元音复习在公开页里没有。cne_p198（ai 和 ay）：六年级上册 Unit 2 的 Sounds 页听写栏里有 ay 结尾的词，但不是 ai/ay 读音的讲解。cne_p179（陈述句和疑问句的语调）：四年级上册 Unit 2 Sounds 页的问句旁有带箭头的标记，页上没有文字说明，不落点。
- 词汇：本册词汇常按课文主题出现，且公开页只给出词的一部分。能确定对应的已落点（家庭成员、颜色、动物、水果、职业、季节等）。cne_p058（教室物品）：三年级上册的 classroom 已落在 cne_p084（学校场所），window、door、blackboard 的词表未核对。cne_p129（自然公园）：三年级下册 Unit 3 Lesson 2 有 lake、river、hill、forest，本点词表未核对。cne_p125（房间里的东西）：较早印次三上 Unit 5 词汇表的 Things in a room 已落 cne_p044，本点是五年级的同主题点，新印次正文未公开，不再重复。服饰、商店、规则、家规、餐食、农场活动、金钱、能源等主题公开页没有对应单元。
- 日常表达：北师大版的会话句型常出现在课文里，只有句型和本点完全对上才落点。cne_p018（用 This is a 介绍动物）：本册只见 This is my dad，没有 This is a 加动物。cne_p022（表达想吃什么）：三年级上册 Unit 4 是 Do you like…? 问喜好（已落 cne_p051），没有 Have some。cne_p060（教室里的建议）：Let's 句型已落 cne_p059，教室建议的情境没有核对。cne_p213（介绍并选择朋友）：四年级下册 Unit 1 Lesson 2 是介绍朋友，选择朋友的情境没有核对。cne_p094、cne_p218（天气）：天气只有四年级下册 Unit 5 标题。cne_p163、cne_p165、cne_p166（六年级上册的周末计划）：同组语法点是 be going to（cne_p164），北师大版公开页没有；cne_p239（谈论存钱计划）：金钱主题没有对应单元。cne_p145（说出日期）：六年级上册 Unit 1 只核对到日记里书写的日期，没有说日期的句型。
- 读写：读写点是读一小段与某个单元主题绑定的短文。能确定同一单元主题且公开页读过相应课文的才落点；其余按本体设计的短文题材（衣服价签、天气预报、规则、购物、农场劳动等）在公开页没有对应单元。

带「旧版课时」标签的点：小学本体的点没有该标签，不另分。

## 目录里没有知识点对应的栏目

下面这些栏目或句型在公开页或较早印次语法栏里看到，没有对应的现有知识点，没有新增知识点。

- 三年级上册：Unit 3 的学科名称（Chinese、maths 等）与课表；Unit 4 的 Expressing injury（My arm hurts，只用来对应身体部位词 cne_p013）；CLIL 页和各单元的 Story。
- 三年级下册：较早印次 Unit 3 的 Describing routes（Go over …）、Unit 5 的 Introducing China（颜色、食物、地点的介绍）；Unit 1 的 Project This is ME。
- 四年级上册：Unit 1 的 What day is it today? It's Thursday. 问星期；Unit 2 的 What animal is that? It looks/sounds like …；Unit 4 的 in front of、behind、beside、between、near 位置词。
- 四年级下册：Unit 3 的 be good at；Unit 2 的 You must/mustn't（只对应 cne_p246）；Unit 1 的 He can do anything 等。
- 五年级上册：Unit 2 的 a lot of、some、enough、not too much 量词，以及 Does he have breakfast every day? No, he doesn't.；Unit 3 的 superlatives（the fastest、the best）；Sounds 页的 oy/oi、ow/ou。
- 六年级上册：Unit 1 的 -ed 词尾发音；Unit 2 的 Was it …? Were there …? 问答（只对应 cne_p193、cne_p192）。
- 旧版五年级下册：Unit 10 的 Shall we …? Great idea!。
- 各册 Wonderful world、Word bank、Stick or match、Table of verbs、Verb Forms、Vocabulary、Word List、Progress Check 以及 Unit 6 Review（Unit 10 至 12 Review）是综合、词表和复习栏目，按约定不落点。

## 北师大版没有对应册次

一年级、二年级平台没有北师大版小学英语，教材从三年级起，所以这两个年级没有条目；知识点本体里也没有一、二年级的英语点，不影响落点。小学语文是统编版，没有北师大版。
