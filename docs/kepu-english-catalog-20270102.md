# 科普版（科学普及出版社）小学英语目录留档（2027-01-02）

对应 `data/mappings/kepu-english.json`（小学英语）的目录核对依据。科普版为新增版本键 `kepu`。

## 来源与核对说明

- 教材来源：科学普及出版社《义务教育教科书·英语》（三年级起点，北京市现代教学研究所编著、马承主编），三年级上册至六年级下册共 8 册。2027-01-02 通过国家中小学智慧教育平台电子教材匿名索引逐册核对（仅作内部映射核对用途；不上站、不公开下载链接、不入库教材正文）。
- 册次与去重说明：检索版本标签「科普版」、学科「英语」、学段「小学」，共见 12 条记录，归并为 8 册（三年级上册含 2024/2025/2026 年度 3 条记录，取最新 2026 年度条目；三年级下册含 2024/2025 年度 2 条记录，取最新 2025 年度条目；四年级上册含 2024/2026 年度 2 条记录，取最新 2026 年度条目；其余 5 册各 1 条）。小学一、二年级无科普版英语教材。
- 提取说明：各册详情接口的 `chapter_tree` 为空。8 册的版权页（CIP，第 3 页预览图）与目录页（2022 课标修订版 6 册均为第 5–8 页预览图；现行版五下、六下为第 5–6 页预览图及第 4 页前言）均直接目视核对抄录，未经过第三方文本转写。现行版五下、六下预览图共 49 页（覆盖前 7 课，第 8 课及以后与书后词表超出预览范围），后半册仅记目录课名，不编造词表或正文内容。
- 体例说明：
  - **2022 课标修订版 6 册**（三上、三下、四上、四下、五上、六上，高把握度）：三上至四下每册 12 个单元（Unit 1–10 为常规单元，Unit 11 为跨学科主题单元，Unit 12 为 Revision），单元内栏目为 `Get Ready`、`Let's Learn`（A / B）、`Let's Read`、`Letters` / `Phonics` / `Pronunciation`、`Self-assessment`；五上、六上每册 10 个单元（Unit 1–8 为常规单元，Unit 9 为跨学科主题单元，Unit 10 为 Revision），单元内栏目为 `Get Ready`、`Let's Learn`、`Let's Read`、`Let's Challenge`、`Phonics` / `Pronunciation`、`Self-assessment`。目录页以四栏表列出各单元与栏目结构；书后附 `Words in each unit`、`Word list`、`Name list`（六上另附 `List of place names and scenic spots`、`Irregular verbs`）。
  - **现行版 2 册（provisional）**（五下、六下）：书名带「（三年级起点）」且无 2022 课标修订前缀。五下设 12 课（Lesson 1–12，其中 Lesson 6、Lesson 12 为 Revision），六下设 10 课（Lesson 1–10，其中 Lesson 5、Lesson 10 为 Revision）；课内栏目以 `Let's talk`、`Let's learn` / `Listen and say`、`Let's chant` / `Let's sing`、`Read` 为主；目录页仅列课名，书后附 `Words in each lesson`、`Word list`、`Word families`（六下另附 `Irregular verbs`、`Additional word list`）。这 2 册对应的映射条目 `note` 均以 `provisional：现行版依据，待修订版出版后复核。` 开头。
- 跨册重叠说明：因五下、六下尚未换为 2022 课标修订版，与已修订册次存在明显主题重叠：
  - 现行版五下 Lesson 3（There be 数量）与修订版五上 Unit 7 重叠；Lesson 5（职业与工作地）与修订版三下 Unit 9–10 重叠；Lesson 7–8（时刻与星期）与修订版四下 Unit 4/6 重叠；Lesson 9–11（作息与频率）与修订版四下 Unit 5、五上 Unit 2 重叠。
  - 现行版六下 Lesson 1（看病/不适）与修订版五上 Unit 6 重叠；Lesson 2–4（一般过去时周末活动）与修订版六上 Unit 1–2 重叠；Lesson 8（be going to 将来计划）与修订版六上 Unit 5 重叠。
  - 映射原则：同主题内容优先落入 2022 课标修订版册次；仅在修订版 6 册未出现、现行版明确覆盖的条目（如五下 Lesson 2 交通规则与 `must`/`mustn't`、六下 Lesson 6 问路指路与社区场所）落入现行版册次并标 `provisional`。

## 册次与版别清单

| 册次 | 学科 | 学段 | 版别 | 出版/印次（CIP） | 书名原文 | 出版社 | 内容 ID |
|---|---|---|---|---|---|---|---|
| 三年级上册 | 英语 | 小学 | 2022 课标修订版 | 2024.8（2026.8 重印） | （根据2022年版课程标准修订）义务教育教科书·英语 三年级上册 | 科学普及出版社 | `789e3345-a0cb-6089-45fb-b9de583ddf77` |
| 三年级下册 | 英语 | 小学 | 2022 课标修订版 | 2024.12（2026.1 重印） | （根据2022年版课程标准修订）义务教育教科书·英语 三年级 下册 | 科学普及出版社 | `20ff0bbe-d00b-f588-9ce0-21db5939d570` |
| 四年级上册 | 英语 | 小学 | 2022 课标修订版 | 2025.8（2026.8 重印） | （根据2022年版课程标准修订）义务教育教科书·英语 四年级上册 | 科学普及出版社 | `b65c7453-afa6-f810-bacb-5e6aaa2799eb` |
| 四年级下册 | 英语 | 小学 | 2022 课标修订版 | 2025.12 第1版 | （根据2022年版课程标准修订）义务教育教科书·英语 四年级下册 | 科学普及出版社 | `7a5a93eb-8101-4b7f-8e7d-127fe58c06d5` |
| 五年级上册 | 英语 | 小学 | 2022 课标修订版 | 2026.8 第1版 | （根据2022年版课程标准修订）义务教育教科书·英语 五年级上册 | 科学普及出版社 | `ca569810-c755-4f11-bd55-887b95d64853` |
| 五年级下册 | 英语 | 小学 | 现行版（provisional） | 2015.1（2026.1 重印） | 义务教育教科书·英语（三年级起点）五年级下册 | 科学普及出版社 | `54e434c1-5efe-4997-b2b1-50d31902b792` |
| 六年级上册 | 英语 | 小学 | 2022 课标修订版 | 2026.8 第1版 | （根据2022年版课程标准修订）义务教育教科书·英语 六年级上册 | 科学普及出版社 | `6aef6c68-7f4a-43bf-bd37-6fc0aa153d32` |
| 六年级下册 | 英语 | 小学 | 现行版（provisional） | 2016.1（2026.1 重印） | 义务教育教科书·英语（三年级起点）六年级下册 | 科学普及出版社 | `2f3230fb-ba51-4b7a-a3c4-d830747bf384` |

## 科普版小学英语各册完整目录

以下单元名、课名与栏目结构抄录自各册目录页（不含词表、句型与课文正文）。

### 三年级上册（2022 课标修订版，共 12 单元）

单元栏目：`Get Ready`、`Let's Learn`（A / B）、`Let's Read`、`Letters` / `Phonics`、`Self-assessment`；附 `Words in each unit`（P83）、`Word list`（P87）、`Name list`（P91）。

- **Unit 1 Hello**（P01）
- **Unit 2 My name**（P08）
- **Unit 3 Visit to the farm**（P15）
- **Unit 4 My body**（P22）
- **Unit 5 Animals around us**（P29）
- **Unit 6 My schoolbag**（P36）
- **Unit 7 Colours**（P43）
- **Unit 8 My age**（P50）
- **Unit 9 My family**（P57）
- **Unit 10 My new friends**（P64）
- **Unit 11 Maths in everyday life**（P71，跨学科单元）
- **Unit 12 Revision**（P75）

### 三年级下册（2022 课标修订版，共 12 单元）

单元栏目同三上；附 `Words in each unit`（P84）、`Word list`（P87）、`Name list`（P90）。

- **Unit 1 Animals in the zoo**（P01）
- **Unit 2 My room**（P08）
- **Unit 3 Gifts**（P15）
- **Unit 4 Toys**（P22）
- **Unit 5 My clothes**（P29）
- **Unit 6 Learning about the body**（P37）
- **Unit 7 My house**（P44）
- **Unit 8 Vegetables**（P51）
- **Unit 9 Jobs**（P58）
- **Unit 10 Work places**（P65）
- **Unit 11 Clothes and green living**（P72，跨学科单元）
- **Unit 12 Revision**（P76）

### 四年级上册（2022 课标修订版，共 12 单元）

单元栏目同三年级；附 `Words in each unit`（P92）、`Word list`（P95）、`Name list`（P98）。

- **Unit 1 Healthy eating and drinking**（P01）
- **Unit 2 I can**（P09）
- **Unit 3 Fruits**（P17）
- **Unit 4 Subjects**（P25）
- **Unit 5 Numbers around us**（P33）
- **Unit 6 My school**（P41）
- **Unit 7 Helping**（P49）
- **Unit 8 Playing sports**（P57）
- **Unit 9 Our teachers and classmates**（P65）
- **Unit 10 Following rules**（P73）
- **Unit 11 Sports**（P81，跨学科单元）
- **Unit 12 Revision**（P85）

### 四年级下册（2022 课标修订版，共 12 单元）

单元栏目同四上，语音栏由 `Phonics` 过渡至 `Pronunciation`；附 `Words in each unit`（P92）、`Word list`（P95）、`Name list`（P98）。

- **Unit 1 Foods**（P01）
- **Unit 2 Healthy foods and drinks**（P09）
- **Unit 3 Amazing animals**（P17）
- **Unit 4 Numbers and time**（P25）
- **Unit 5 A day's activities**（P33）
- **Unit 6 My weekdays at school**（P41）
- **Unit 7 Seasons**（P49）
- **Unit 8 Weather**（P57）
- **Unit 9 Clothes**（P65）
- **Unit 10 Helping at home**（P73）
- **Unit 11 Healthy eating**（P81，跨学科单元）
- **Unit 12 Revision**（P85）

### 五年级上册（2022 课标修订版，共 10 单元）

单元栏目：`Get Ready`、`Let's Learn`、`Let's Read`、`Let's Challenge`、`Phonics`、`Self-assessment`；附 `Words in each unit`（P92）、`Word list`（P96）、`Name list`（P99）。

- **Unit 1 Festivals**（P01）
- **Unit 2 Activities and habits**（P11）
- **Unit 3 Helping hands at home**（P21）
- **Unit 4 Using money the right way**（P31）
- **Unit 5 Doing the right thing**（P41）
- **Unit 6 Healthy living**（P51）
- **Unit 7 Helpers**（P61）
- **Unit 8 Animals and plants**（P71）
- **Unit 9 Homes for people and animals**（P81，跨学科单元）
- **Unit 10 Revision**（P86）

### 五年级下册（现行版，provisional，共 12 课）

课内栏目：`Let's talk`、`Let's learn`、`Let's chant` / `Let's sing`、`Read` 等；书后附 `Words in each lesson`（P76）、`Word list`（P79）、`Word families`（P82）。目录页仅列课名；第 1–7 课已核对预览页对话与句型，第 8–12 课与书后词表超出预览范围（仅抄录目录课名）。

- **Lesson 1 May I speak to Mary?**（P2）｜已核预览主题：电话用语、礼貌请求
- **Lesson 2 We mustn't cross the street now.**（P8）｜已核预览主题：交通信号灯、道路通行规则与标识
- **Lesson 3 How many pupils are there?**（P14）｜已核预览主题：教室物品与数量问答（与修订版五上 Unit 7 重叠）
- **Lesson 4 Where do you live?**（P20）｜已核预览主题：询问国籍与居住地、第三人称单数
- **Lesson 5 What do you do?**（P26）｜已核预览主题：职业与工作地点（与修订版三下 Unit 9–10 重叠）
- **Lesson 6 Revision**（P32）
- **Lesson 7 It's seven thirty-five.**（P38）｜已核预览主题：时刻表达与放学时间、星期（与修订版四下 Unit 4/6 重叠）
- **Lesson 8 What day is it today?**（P44，仅目录课名）
- **Lesson 9 Do you always have lunch at twelve?**（P50，仅目录课名）
- **Lesson 10 Does she always come before six thirty?**（P56，仅目录课名）
- **Lesson 11 When do you usually get up?**（P62，仅目录课名）
- **Lesson 12 Revision**（P68，仅目录课名）

### 六年级上册（2022 课标修订版，共 10 单元）

单元栏目：`Get Ready`、`Let's Learn`、`Let's Read`、`Let's Challenge`、`Pronunciation`、`Self-assessment`；附 `Words in each unit`（P92）、`Word list`（P95）、`List of place names and scenic spots`（P98）、`Name list`（P98）、`Irregular verbs`（P99）。

- **Unit 1 Learning from life**（P01）
- **Unit 2 Travelling**（P11）
- **Unit 3 How we feel**（P21）
- **Unit 4 Then and now**（P31）
- **Unit 5 Weekend plans**（P41）
- **Unit 6 Wonderful places in China**（P51）
- **Unit 7 Fun at school**（P61）
- **Unit 8 Healthy habits**（P71）
- **Unit 9 Learning about space**（P81，跨学科单元）
- **Unit 10 Revision**（P86）

### 六年级下册（现行版，provisional，共 10 课）

课内栏目：`Let's talk`、`Listen and say`、`Let's learn`、`Let's sing`、`Read` 等；书后附 `Words in each lesson`（P64）、`Word list`（P67）、`Irregular verbs`（P69）、`Word families`（P70）、`Additional word list`（P73）。目录页仅列课名；第 1–7 课已核对预览页对话，第 8–10 课与书后词表超出预览范围（仅抄录目录课名，前言提及本册后半部分含总复习及中国传统文化故事阅读片段）。

- **Lesson 1 I'm not feeling well.**（P2）｜已核预览主题：身体不适与看医生（与修订版五上 Unit 6 重叠）
- **Lesson 2 Did you play basketball yesterday?**（P8）｜已核预览主题：一般过去时一般疑问句与周末活动（与修订版六上 Unit 1 重叠）
- **Lesson 3 Did you go boating last Sunday?**（P14）｜已核预览主题：一般过去时与动物园/珍稀动物保护（与修订版六上 Unit 1–2 重叠）
- **Lesson 4 What did you do last Saturday?**（P20）｜已核预览主题：一般过去时特殊疑问句与周末购物出行（与修订版六上 Unit 1 重叠）
- **Lesson 5 Revision**（P26）
- **Lesson 6 Is there a library near here?**（P32）｜已核预览主题：社区场所、问路与指路及乡村地貌
- **Lesson 7 Where do the tigers come from?**（P38）｜已核预览主题：野生动物栖息地、食性与保护
- **Lesson 8 Who are you going to play?**（P44，仅目录课名；与修订版六上 Unit 5 重叠）
- **Lesson 9 I helped a deaf man to get home.**（P50，仅目录课名）
- **Lesson 10 Revision**（P56，仅目录课名）

## 未收录

- 小学一、二年级：科普版小学英语为三年级起点，无一、二年级教材。
- 初中英语（七年级上册至九年级下册）：平台另有科普版初中英语，不在本次小学收录范围内；站内选科普版时，初中段回退人教版本体，不误标未覆盖。
- 高中英语：平台无科普版高中英语册；站内选科普版时，高中段回退人教版本体，不误标未覆盖。
