# 鲁教版英语目录留档（2026-12-18）

对应 `data/mappings/lujiao-english-junior.json`（初中，五四制）的目录核对依据。

## 来源与核对说明

- 教材来源：国家中小学智慧教育平台电子教材（`tch_material` 匿名索引 part_100–103，共 3,565 条），版本标签「鲁教版」，学科「英语」，学段标签「初中（五•四学制）」，共 11 条记录、7 册（六年级上册 3 条重复上架、六年级下册 2 条、七年级上册 2 条，其余各 1 条；每册取最新一条，重复记录见下表）。全部 7 册提供方均为「山东教育出版社」（已通过详情接口 `provider_list` 逐册核实；版权页出版者为山东教育出版社、人民教育出版社联合出版，八年级下册为人民教育出版社、圣智学习出版公司编著、山东教育出版社出版）。
- 核对日期：2026-12-18（仅作内部映射核对用途；不上站、不公开下载链接、不入库教材正文）。
- 提取说明：平台详情接口的 `chapter_tree` 均为空；每册公开前 49 页预览图，目录（Contents）页与版权页自预览图逐页视觉核对抄录。六年级下册取用记录的版权页预览图平台返回 AccessDenied，该册版次与 ISBN 读自同册重复上架记录的版权页。
- 范围说明：平台鲁教版五四制英语共 7 册，即六年级上册、六年级下册、七年级上册、七年级下册、八年级上册、八年级下册、九年级全一册，全部为初中段（五四制初中为六至九年级）；平台「鲁教版」标签下英语仅此 7 册，无小学段与高中册次，小学和高中暂未收录。九年级为全一册（一整学年一本书），映射里按 9 年级 term 1 记录，册键「九上」，没有九年级下册。
- 版本口径：
  - **2022 课标修订版（6 册）**：六年级上册、六年级下册、七年级上册、七年级下册、八年级上册、九年级全一册，平台书名均带「（根据2022年版课程标准修订）」前缀。六上至七下版权页版次为 2024 年 7 月至 2026 年 1 月第 1 版；八年级上册与九年级全一册版权页版次、ISBN、定价栏为空白（平台上架的是出版前样张），书名带修订标，按修订版处理，正式出版后应复核版次。
  - **现行版 / 旧版（1 册）**：八年级下册，平台书名无「（根据2022年版课程标准修订）」前缀，版权页版次为 2015 年 1 月第 1 版、2020 年 1 月第 2 版。这册对应的映射条目 `note` 均以 `provisional：现行版依据，待修订版出版后复核。` 开头。
- 单元口径：六年级上册有 Bridging Unit 1–3 与 Unit 1–6，其余各册 Unit 编号自 1 起（六下、七上、七下、八上各 7 个单元，八下 8 个单元，九全 11 个单元）；映射 `unit` 照目录写 "Unit N 标题" 或 "Bridging Unit N 标题"，`chapter` 写目录 Grammar / Pronunciation / Vocabulary / Structures 栏名（英文照书），按单元主题对应的写「单元级落点」。
- 选学标记：修订版各册目录注「带星号（*）的为拓展选学内容」，抄录时保留原标记；拓展选学内容（*Project、*Reading Plus 等）默认不落点。

## 册次与内容 ID

| 册次 | 学段 | 版别 | 平台标题原文 | 出版社 | 内容 ID | 平台更新时间 | 版次 | ISBN |
|---|---|---|---|---|---|---|---|---|
| 六年级上册 | 初中（五四制） | 2022 课标修订版 | （根据2022年版课程标准修订）义务教育教科书 英语 六年级上册 | 山东教育出版社 | `22aeb099-00b3-d489-a905-007083a5470f` | 2026-08-13 | 2024年7月第1版，2026年7月第3次印刷 | 978-7-5701-3016-0 |
| 六年级下册 | 初中（五四制） | 2022 课标修订版 | （根据2022年版课程标准修订）义务教育教科书·英语 六年级 下册 | 山东教育出版社 | `7e2320b6-ca51-9980-0eea-a53d8c364a10` | 2026-03-02 | 2025年1月第1版，2025年1月第1次印刷 | 978-7-5701-3042-9 |
| 七年级上册 | 初中（五四制） | 2022 课标修订版 | （根据2022年版课程标准修订）义务教育教科书 英语 七年级上册 | 山东教育出版社 | `04d6e76b-40c8-71f6-d94f-7070135e570c` | 2026-10-29 | 2025年7月第1版，2026年7月第2次印刷 | 978-7-5701-3629-2 |
| 七年级下册 | 初中（五四制） | 2022 课标修订版 | （根据2022年版课程标准修订）义务教育教科书（五•四学制）·英语七年级下册 | 山东教育出版社 | `3aa28c0b-c2df-4662-b474-055e5e2f7689` | 2026-03-02 | 2026年1月第1版，2026年1月第1次印刷 | 978-7-5701-4127-2 |
| 八年级上册 | 初中（五四制） | 2022 课标修订版 | （根据2022年版课程标准修订）义务教育教科书 英语 八年级上册 | 山东教育出版社 | `68bbb81e-75e7-4fb4-a266-07607fc9a6a6` | 2026-08-13 | 版次栏空白（出版前样张） | 978-7-5701-（未填） |
| 八年级下册 | 初中（五四制） | 现行版（旧版） | 义务教育教科书（五•四学制）·英语八年级下册 | 山东教育出版社 | `4e9dbc63-e230-4aea-84e4-b8a295079303` | 2026-03-02 | 2015年1月第1版，2020年1月第2版，2026年1月第12次印刷 | 978-7-5328-8585-5 |
| 九年级全一册 | 初中（五四制） | 2022 课标修订版 | （根据2022年版课程标准修订）义务教育教科书 英语 九年级全一册 | 山东教育出版社 | `830ebaf5-86d4-417d-b4f0-c17e757d733d` | 2026-08-13 | 版次栏空白（出版前样张） | 978-7-5701-（未填） |

重复上架记录（未取用）：六年级上册 `f22855a6-876c-8865-1340-b06c17aef138`（2024年度）、`389692e9-3214-96ea-e311-d26d867677dd`（2025年度）；六年级下册 `713c659a-6ee5-4dc0-a6e4-4f92ce2503b5`（2024年度，版次信息读自此记录）；七年级上册 `14068cd3-4615-45db-9e21-ecdd28306a3b`（2024年度）。重复记录册次相同，目录未逐页比对。

详情接口：`https://s-file-2.ykt.cbern.com.cn/zxx/ndrv2/resources/tch_material/details/<内容 ID>.json`。

## 各册完整目录

以下单元、Grammar / Pronunciation / Vocabulary / Structures 栏与标示页码均照各册预览图《Contents》页原样抄录（不含正文）。

### 六年级上册（2022课标修订版）
- Bridging Unit 1 Hello! (p.1) Pronunciation: 26 letters；Key Sentences: Hi./Hello./Good morning. How are you? Nice to meet you. What's your name? How do you spell your name?
- Bridging Unit 2 Keep Tidy! (p.9) Pronunciation: a, e, i, o, u (1)；Key Sentences: What do you have in your schoolbag? What colour is the cap? What colour are the rulers? Some books are in/on/under the box.
- Bridging Unit 3 Welcome! (p.17) Pronunciation: a, e, i, o, u (2)；Key Sentences: What's this/that? What are these/those? How many rabbits do they have?
- Unit 1 You and Me (p.25) Pronunciation: /i:/, /ɪ/; /e/, /æ/ Contractions；Grammar: Simple present tense (be), Subject pronouns (I, you, he, she, it, we, they)
- Unit 2 We're Family! (p.33) Pronunciation: /ɜ:/, /ə/; /ʌ/, /ɑ:/ Word stress (1)；Grammar: Simple present tense (do), Possessive ('s)
- Unit 3 My School (p.41) Pronunciation: /ɔ:/, /ɒ/; /u:/, /ʊ/ Word stress (2)；Grammar: There be structure, Prepositions of position (in front of, behind, between, next to, across from)
- Unit 4 My Favourite Subject (p.49) Pronunciation: /eɪ/, /aɪ/, /ɔɪ/; /əʊ/, /aʊ/; /ɪə/, /eə/, /ʊə/ Linking；Grammar: Conjunctions (and, but, because)
- Unit 5 Fun Clubs (p.57) Pronunciation: /p/, /b/; /t/, /d/; /k/, /g/; /f/, /v/ Incomplete plosion；Grammar: Modal verb for ability (can)
- Unit 6 Touring the World (p.65) Pronunciation: /e/, /i:/, /eɪ/, /aɪ/, /əʊ/, /ɪə/, /ɜ:/, /k/, /v/, /g/ Linking；Grammar: Simple present tense (be & do) review
- 书后：*Reading Plus p.73, Listening Scripts p.85, Pronunciation p.93, Grammar p.95, Vocabulary in Each Unit p.105, Vocabulary A-Z p.111, Vocabulary from Primary School in Each Unit p.117, Reference Word List p.124。带星号(*)的为拓展选学内容

### 六年级下册（2022课标修订版）
- Unit 1 A Day in the Life (p.1) Pronunciation: Sentence stress；Grammar: Time expressions, Wh-questions (what time, when, what)
- Unit 2 Happy Birthday! (p.9) Pronunciation: Intonation；Grammar: Ordinal numbers, Wh-questions review
- Unit 3 Animal Friends (p.17) Pronunciation: Unstressed words；Grammar: Wh-questions; Adjectives; Plurals
- Unit 4 No Rules, No Order (p.25) Pronunciation: Sentence stress；Grammar: Imperatives; Modal verbs (can, have to, must)
- Unit 5 Keep Fit (p.33) Pronunciation: Stress patterns；Grammar: Possessive pronouns; Adverbs of frequency
- Unit 6 Eat Well (p.41) Pronunciation: Intonation in alternative questions；Grammar: Alternative questions, Countable and uncountable nouns
- Unit 7 Go Shopping (p.49) Pronunciation: Intonation；Grammar: Simple present tense review, Wh-questions review
- 书后：*Reading Plus p.57, Listening Scripts p.71, Pronunciation p.79, Grammar p.84, Vocabulary in Each Unit p.91, Vocabulary A-Z p.97, Vocabulary from Primary School in Each Unit p.103, Vocabulary from Primary School p.105, Reference Word List p.114

### 七年级上册（2022课标修订版）
- Unit 1 Here and Now (p.1) Pronunciation: Sentence stress；Grammar: Present continuous tense (1)
- Unit 2 Rain or Shine (p.11) Pronunciation: Rhythm；Grammar: Present continuous tense (2)
- Unit 3 A Day to Remember (p.21) Pronunciation: Contractions in negative forms；Grammar: Simple past tense (1)
- Unit 4 Once upon a Time (p.31) Pronunciation: Assimilation；Grammar: Simple past tense (2)
- Unit 5 Happy Holiday (p.41) Pronunciation: Rhythm；Grammar: Indefinite pronouns, A review of the simple past tense
- Unit 6 Home Sweet Home (p.51) Pronunciation: Sense groups and pauses；Grammar: Can/Could for polite requests and permission
- Unit 7 Avoid Danger, Keep Safe (p.61) Pronunciation: Sentence stress；Grammar: Present continuous tense, Simple past tense review, Can/Could for polite requests and permission
- 书后：*Reading Plus p.71, Listening Scripts p.80, Pronunciation p.88, Grammar p.93, Vocabulary in Each Unit p.99, Vocabulary A-Z p.106, Vocabulary from Primary School p.114, Irregular Verbs p.116

### 七年级下册（2022课标修订版）
- Unit 1 Same or Different? (p.1) Pronunciation: intonation；Grammar: Comparatives with -(i)er and more; as ... as；Vocabulary: Words related to comparison
- Unit 2 Amazing Plants and Animals (p.13) Pronunciation: Sentence stress；Grammar: Superlatives with -(i)est and most；Vocabulary: Noun suffixes (-ance, -(t)ion, -ness, -ity)
- Unit 3 What a Delicious Meal! (p.25) Pronunciation: Intonation and pauses；Grammar: Exclamatory sentences; countable/uncountable nouns；Vocabulary: Adverbs of sequence, Words related to food and cooking, Measure words
- Unit 4 Plan for Yourself (p.37) Pronunciation: weak forms；Grammar: Future with be going to; infinitives as objects；Vocabulary: Words related to jobs
- Unit 5 When Tomorrow Comes (p.49) Pronunciation: Intonation；Grammar: Simple future tense (will)；Vocabulary: Quantities with more, less, fewer; Opposite words
- Unit 6 Let's Communicate! (p.61) Pronunciation: pronunciation review；Grammar: Zero and first conditionals；Vocabulary: Words related to communication, Noun suffixes (-er, -or, -th, -ment, -ship)
- Unit 7 For Fun For Health For Spirit (p.73) Pronunciation: A poem；Grammar: Review；Vocabulary: Words related to physical education
- 书后：*Reading Plus p.85, Listening Scripts p.95, Pronunciation p.103, Grammar p.105, Vocabulary in Each Unit p.110, Vocabulary A-Z p.119, Vocabulary from Primary School p.128, Irregular Verbs p.129

### 八年级上册（2022课标修订版）
- Unit 1 Time to Relax (p.1) Grammar: Infinitives as adverbials and object complements；Vocabulary: Collocations related to free-time activities
- Unit 2 Stay Healthy (p.13) Grammar: Modal verbs for advice (should, could), Reflexive pronouns；Vocabulary: Words describing health problems, Word endings (-self/-selves, -less, -ache)
- Unit 3 Growing Up (p.25) Grammar: Conjunctions (although, until, so that)；Vocabulary: Positive and negative adjectives about feelings and emotions
- Unit 4 The Wonders of Nature (p.37) Grammar: Comparative and superlative adjectives/adverbs (review), Large numbers；Vocabulary: Opposite words, How + adjective/adverb
- Unit 5 Nature's Temper (p.49) Grammar: Past continuous tense；Vocabulary: Collocations related to natural disasters, Compound words
- Unit 6 Crossing Cultures (p.61) Grammar: Conjunctions (so ... that, unless, as soon as)；Vocabulary: Prefixes (un-, in-/im-), Adjectives (-ing, -ed)
- Unit 7 To Spend or to Save (p.73) Grammar: Review of adverbial clauses and modal verbs (should, could)；Vocabulary: Words related to spending and saving money
- 书后：*Reading Plus p.85, Listening Scripts p.97, Grammar p.105, Vocabulary in Each Unit p.109, Vocabulary A-Z p.118, Vocabulary from Primary School p.127, Irregular Verbs p.128

### 八年级下册（现行版/旧版，provisional）
- Unit 1 When was he born? (Page 1) Topics: People we admire；Functions: Talk about famous people；Structures: Passive voice, Adverbial clauses with when, When/how long questions
- Unit 2 It's a nice day, isn't it? (Page 9) Topics: Small talk；Functions: Make small talk；Structures: Tag questions
- Unit 3 Where would you like to visit? (Page 17) Topics: Vacations；Functions: Talk about places you would like to visit；Structures: would like to and hope to for expressing desires
- Unit 4 How can we become good learners? (Page 25) Topics: Learning how to learn；Functions: Talk about how to study；Structures: Verb + by with gerund
- Unit 5 I think that mooncakes are delicious! (Page 33) Topics: Festivals；Functions: Give a personal reaction；Structures: Objective clauses with that, if and whether, Exclamatory statements
- Unit 6 Could you please tell me where the restrooms are? (Page 41) Topics: Getting around；Functions: Ask for information politely, Follow directions；Structures: Objective clauses with wh-questions
- Unit 7 I used to be afraid of the dark (Page 49) Topics: How we have changed；Functions: Talk about what you used to be like；Structures: Used to
- Unit 8 What are the shirts made of? (Page 57) Topics: Things made in China；Functions: Talk about what products are made of and where they were made；Structures: Passive voice (present tense)
- 书后：Notes on the Text Page 65, Tapescripts Page 76, Grammar Page 87, Words and Expressions in Each Unit Page 91, Vocabulary Index Page 100, Irregular Verbs Page 108

### 九年级全一册（2022课标修订版）
- Unit 1 Power of Ideas (p.1) Grammar: Passive voice with simple present and past tenses；Vocabulary: Words related to inventions
- Unit 2 Beyond Earth (p.13) Grammar: Passive voice with simple future tense；Vocabulary: Compound words, Words to describe space exploration
- Unit 3 Feel the Rhythm (p.25) Grammar: Relative clauses with that, which, and who；Vocabulary: Words related to music
- Unit 4 More than a Game (p.37) Grammar: Subject-verb agreement；Vocabulary: Words related to sports events
- Unit 5 Let's Celebrate! (p.49) Grammar: Simple, compound, and complex sentences；Vocabulary: Words related to festivals
- Unit 6 A Look into the Past (p.61) Grammar: Modal verbs for possibilities；Vocabulary: Nouns and verbs with the same form, Words related to historical objects and sites
- Unit 7 A Taste of Art (p.73) Grammar: A review of infinitives as the object, adverbial, and object complement；Vocabulary: Words related to art
- Unit 8 Reduce, Reuse, Recycle (p.85) Grammar: A review of adverbial clauses and object clauses；Vocabulary: Words related to pollution and solutions
- Unit 9 Travel Around (p.97) Grammar: A review of different tenses (1)
- Unit 10 Symbols of China (p.109) Grammar: Review the passive voice
- Unit 11 Open to New Beginnings (p.121) Grammar: A review of different tenses (2)
- 书后：*Reading Plus p.133, *Drama p.150, Listening Scripts p.164, Grammar p.178
