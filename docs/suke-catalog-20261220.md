# 苏科版初中数学、物理、生物，苏教版初中生物，译林版初中英语目录留档（2026-12-20）

对应 `data/mappings/suke-math-junior.json`、`suke-physics-junior.json`、`suke-biology-junior.json`、`sujiao-biology-junior.json`、`yilin-english-junior.json` 五个映射文件的目录核对依据。

## 来源与核对说明

- 教材来源：国家中小学智慧教育平台电子教材（`tch_material` 匿名索引，全量 3565 条），按版本标签与学段、学科筛选。核对日期：2026-12-20（仅作内部映射核对用途；不上站、不公开下载链接、不入库教材正文）。
- 苏科版（提供方江苏凤凰科学技术出版社）平台恰 14 册：初中数学 6 册（七上至九下）、初中物理 4 册（八上至九下）、初中生物学 4 册（七上至八下）。平台没有苏科版小学与高中册。
- 苏教版生物学（提供方江苏凤凰教育出版社）初中恰 4 册（七上至八下）。苏教版初中数学平台无册（苏教版平台只有小学数学、小学科学、初中生物、高中），映射不动苏教数学口径；小学数学见 `sujiao-math.json`。
- 译林版英语（提供方译林出版社）平台全册构成：小学 8 册（三上至六下）、初中 6 册（七上至九下）、高中 7 册。小学已有 `yilin-english.json`（230 落点），本次新增初中文件，同一版本族扩展学段，高中暂未收录。平台七上、七下、八上有多条重复上架，取更新日期最新的一条。
- 提取说明：详情接口的 `chapter_tree` 为空。各册单元、章、节名抄自电子教材预览图的目录页（译林为 Contents 页，含 Grammar、Pronunciation、Word power 栏），先做图像文字识别，校订后与识别稿逐项比对，存疑处目视原图复核，以原图为准。
- 版本口径：
  - **2022 课标修订版**：苏科数学七上、七下、八上、八下、九上，苏科物理四册，苏科生物四册，苏教生物四册，译林英语七上、七下、八上、八下、九上，平台书名均带「（根据2022年版课程标准修订）」前缀。
  - **现行版**：苏科数学九年级下册、译林英语九年级下册，平台书名无修订标。修订版尚未发行，目录暂按现行版；对应映射条目 `note` 均以 `provisional：现行版依据，待修订版出版后复核。` 开头。苏科数学九下章号（第5至8章）与九上修订版（第1至5章）重叠，以册为准。

## 存疑目录复核结论（以原图为准）

| 存疑项 | 复核结论 |
|---|---|
| 苏科数学八下第9章因式分解是否只有 9.1、9.2 | 目录页原图为 9.1 因式分解的概念、9.2 提公因式法、9.3 公式法，共三节；图像文字识别稿漏了 9.3 |
| 苏科物理八上第二章光现象有无跨学科实践 | 原图只列一至四节，章末无跨学科实践；第一、三、四章章末有 |
| 译林七上 Unit 4 Pronunciation | 原图为 Vowels (III)（p. 49），识别稿作 (II) 有误 |
| 译林七上 Unit 8 Pronunciation | 原图为 /w/ and /v/（p. 99），识别稿作 /w/ and /u/ 有误 |
| 译林七下 Unit 8 Pronunciation | 原图为 Sense groups（p. 99），校订稿原漏抄，已补 |
| 其余 | 校订稿按词与识别稿逐项比对，差异只有识别稿的繁体字形（如「加減」）、空格与「千姿百态」识别为「干姿百态」等识别错误，校订稿正确（涉及苏科数学七上 3.3、八下 10.3、苏教生物七上第4章、八下第17章，及译林八上 Unit 3 的识别错字） |

## 册次与内容 ID

| 册次 | 学科 | 学段 | 版本 | 版别 | 平台标题原文 | 出版社 | 内容 ID |
|---|---|---|---|---|---|---|---|
| 七年级上册 | 数学 | 初中 | 苏科版 | 2022 课标修订版 | （根据2022年版课程标准修订）义务教育教科书•数学七年级上册 | 江苏凤凰科学技术出版社 | `01e365c7-9178-4155-8640-c862c5eff5e6` |
| 七年级下册 | 数学 | 初中 | 苏科版 | 2022 课标修订版 | （根据2022年版课程标准修订）义务教育教科书·数学七年级下册 | 江苏凤凰科学技术出版社 | `f156dcad-f112-4937-a4bc-f4fa349beed6` |
| 八年级上册 | 数学 | 初中 | 苏科版 | 2022 课标修订版 | （根据2022年版课程标准修订）义务教育教科书•数学八年级上册 | 江苏凤凰科学技术出版社 | `898de31a-e932-43ea-96af-83df3300020b` |
| 八年级下册 | 数学 | 初中 | 苏科版 | 2022 课标修订版 | （根据2022年版课程标准修订）义务教育教科书·数学八年级下册 | 江苏凤凰科学技术出版社 | `e2eb2248-6d8e-44fc-a1ef-a1eaead72992` |
| 九年级上册 | 数学 | 初中 | 苏科版 | 2022 课标修订版 | （根据2022年版课程标准修订）义务教育教科书·数学九年级上册 | 江苏凤凰科学技术出版社 | `bd633723-cfca-47c7-bea3-7496e1648a91` |
| 九年级下册 | 数学 | 初中 | 苏科版 | 现行版（provisional） | 义务教育教科书·数学九年级下册 | 江苏凤凰科学技术出版社 | `33f1be2a-c063-4669-ba44-341c2b17a091` |
| 八年级上册 | 物理 | 初中 | 苏科版 | 2022 课标修订版 | （根据2022年版课程标准修订）义务教育教科书•物理八年级上册 | 江苏凤凰科学技术出版社 | `6a9ba25f-3f1d-47e0-b578-c4bb7f3caab6` |
| 八年级下册 | 物理 | 初中 | 苏科版 | 2022 课标修订版 | （根据2022年版课程标准修订）义务教育教科书·物理八年级下册 | 江苏凤凰科学技术出版社 | `fb4f5034-b963-4c7b-82ff-391b93b8bcd3` |
| 九年级上册 | 物理 | 初中 | 苏科版 | 2022 课标修订版 | （根据2022年版课程标准修订）义务教育教科书•物理九年级上册 | 江苏凤凰科学技术出版社 | `90a0ff0c-3329-4162-b62f-73220688e0d7` |
| 九年级下册 | 物理 | 初中 | 苏科版 | 2022 课标修订版 | （根据2022年版课程标准修订）义务教育教科书·物理九年级下册 | 江苏凤凰科学技术出版社 | `7ba92096-4a2b-4f7c-84df-ca7fb62fab84` |
| 七年级上册 | 生物学 | 初中 | 苏科版 | 2022 课标修订版 | （根据2022年版课程标准修订）义务教育教科书•生物学七年级上册 | 江苏凤凰科学技术出版社 | `a2696c5a-4dd1-49dc-8248-6bf3c5789cba` |
| 七年级下册 | 生物学 | 初中 | 苏科版 | 2022 课标修订版 | （根据2022年版课程标准修订）义务教育教科书·生物学七年级下册 | 江苏凤凰科学技术出版社 | `19b2c1d4-5c44-4c03-9beb-779bc2dd5f4e` |
| 八年级上册 | 生物学 | 初中 | 苏科版 | 2022 课标修订版 | （根据2022年版课程标准修订）义务教育教科书•生物学八年级上册 | 江苏凤凰科学技术出版社 | `d6640bd0-cc2c-4deb-a2c5-5203dd72e04d` |
| 八年级下册 | 生物学 | 初中 | 苏科版 | 2022 课标修订版 | （根据2022年版课程标准修订）义务教育教科书·生物学八年级下册 | 江苏凤凰科学技术出版社 | `b9417eff-2d0f-4590-ada8-1ec279c73e5e` |
| 七年级上册 | 生物学 | 初中 | 苏教版 | 2022 课标修订版 | （根据2022年版课程标准修订）义务教育教科书•生物学七年级上册 | 江苏凤凰教育出版社 | `d3af85b8-5cf2-41d7-a6ad-3a622f04cb67` |
| 七年级下册 | 生物学 | 初中 | 苏教版 | 2022 课标修订版 | （根据2022年版课程标准修订）义务教育教科书·生物学七年级下册 | 江苏凤凰教育出版社 | `f0c9a086-931f-48d2-9f8f-a3b0e1c81e77` |
| 八年级上册 | 生物学 | 初中 | 苏教版 | 2022 课标修订版 | （根据2022年版课程标准修订）义务教育教科书•生物学八年级上册 | 江苏凤凰教育出版社 | `3bf1f5ed-152e-4f5e-9ca9-e08562b94f21` |
| 八年级下册 | 生物学 | 初中 | 苏教版 | 2022 课标修订版 | （根据2022年版课程标准修订）义务教育教科书·生物学八年级下册 | 江苏凤凰教育出版社 | `b6278637-eb86-47c0-a715-0fa19962aa86` |
| 七年级上册 | 英语 | 初中 | 译林版 | 2022 课标修订版 | （根据2022年版课程标准修订）义务教育教科书·英语 七年级上册 | 译林出版社 | `9f7701cb-d16d-4b3e-c46d-06c3042dec5c` |
| 七年级下册 | 英语 | 初中 | 译林版 | 2022 课标修订版 | （根据2022年版课程标准修订）义务教育教科书·英语 七年级下册 | 译林出版社 | `e87a217b-7e40-4ac1-9531-e6e6fb6cddf3` |
| 八年级上册 | 英语 | 初中 | 译林版 | 2022 课标修订版 | （根据2022年版课程标准修订）义务教育教科书·英语八年级上册 | 译林出版社 | `ec138881-112c-779f-2fdf-c744667107d3` |
| 八年级下册 | 英语 | 初中 | 译林版 | 2022 课标修订版 | （根据2022年版课程标准修订）义务教育教科书·英语八年级下册 | 译林出版社 | `b33b5100-d1f9-427e-a9d6-03336612895a` |
| 九年级上册 | 英语 | 初中 | 译林版 | 2022 课标修订版 | （根据2022年版课程标准修订）义务教育教科书·英语九年级上册 | 译林出版社 | `01b3ebf7-5e9a-471e-a5fe-beb76deb5207` |
| 九年级下册 | 英语 | 初中 | 译林版 | 现行版（provisional） | 义务教育教科书·英语九年级下册 | 译林出版社 | `92286669-0bc5-423e-844c-06c4eddffd2e` |

详情接口：`https://s-file-2.ykt.cbern.com.cn/zxx/ndrv2/resources/tch_material/details/<内容 ID>.json`。

## 苏科版初中数学各册完整目录

以下章、节照各册预览图目录页抄录（不含正文）；各章末数学探究、小结与思考、复习题、综合与实践栏（无具体主题名）不列。

### 七年级上册（2022 课标修订版）
- 第1章 数学与我们同行：1.1 生活 观察；1.2 活动 思考；1.3 交流 表达
- 第2章 有理数：2.1 正数与负数；2.2 数轴；2.3 绝对值与相反数；2.4 有理数的加法与减法；2.5 有理数的乘法与除法；2.6 有理数的乘方；2.7 有理数的混合运算
- 第3章 代数式：3.1 字母表示数；3.2 代数式的概念；3.3 整式的加减
- 第4章 一元一次方程：4.1 等式与方程；4.2 一元一次方程及其解法；4.3 用一元一次方程解决问题
- 第5章 走进几何世界：5.1 观察 抽象；5.2 运动 想象；5.3 转化 表达
- 第6章 平面图形的初步认识：6.1 直线、射线、线段；6.2 角；6.3 相交线；6.4 平行线；6.5 多边形

### 七年级下册（2022 课标修订版）
- 第7章 幂的运算：7.1 同底数幂的乘法；7.2 幂的乘方与积的乘方；7.3 同底数幂的除法
- 第8章 整式乘法：8.1 单项式乘单项式；8.2 单项式乘多项式；8.3 多项式乘多项式；8.4 乘法公式
- 第9章 图形的变换：9.1 平移；9.2 轴对称；9.3 旋转
- 第10章 二元一次方程组：10.1 二元一次方程；10.2 二元一次方程组的概念；10.3 解二元一次方程组；10.4 三元一次方程组；10.5 用二元一次方程组解决问题
- 第11章 一元一次不等式：11.1 不等式；11.2 一元一次不等式的概念；11.3 解一元一次不等式；11.4 一元一次不等式组；11.5 用一元一次不等式解决问题
- 第12章 定义 命题 证明：12.1 定义；12.2 命题；12.3 证明；12.4 定理

### 八年级上册（2022 课标修订版）
- 第1章 三角形：1.1 三角形中的线段和角；1.2 全等三角形；1.3 全等三角形的判定；1.4 线段垂直平分线与角平分线；1.5 等腰三角形
- 第2章 实数的初步认识：2.1 平方根；2.2 立方根；2.3 实数；2.4 近似值
- 第3章 勾股定理：3.1 勾股定理的探究；3.2 勾股定理的逆定理；3.3 勾股定理的简单应用
- 第4章 平面直角坐标系：4.1 点的位置与坐标表示；4.2 图形变换与坐标变化
- 第5章 一次函数：5.1 变量与函数；5.2 一次函数的概念；5.3 一次函数的图象与性质；5.4 用一次函数解决问题；5.5 一次函数与二元一次方程

### 八年级下册（2022 课标修订版）
- 第6章 数据的收集、整理与描述：6.1 普查与抽样调查；6.2 统计图；6.3 统计案例：货比三家；6.4 频数与频率；6.5 频数分布表和频数分布直方图；6.6 统计案例：初中生的视力情况调查
- 第7章 认识概率：7.1 随机事件；7.2 概率；7.3 频率与概率
- 第8章 四边形：8.1 平行四边形；8.2 特殊的平行四边形；8.3 三角形的中位线；8.4 梯形
- 第9章 因式分解：9.1 因式分解的概念；9.2 提公因式法；9.3 公式法
- 第10章 分式：10.1 分式的概念；10.2 分式的基本性质；10.3 分式的加减；10.4 分式的乘除；10.5 分式方程
- 第11章 二次根式：11.1 二次根式的概念；11.2 二次根式的乘除；11.3 二次根式的加减

### 九年级上册（2022 课标修订版）
- 第1章 一元二次方程：1.1 一元二次方程的概念；1.2 一元二次方程的解法；1.3 一元二次方程的根与系数的关系；1.4 用一元二次方程解决问题
- 第2章 反比例函数：2.1 反比例函数的概念；2.2 反比例函数的图象与性质；2.3 用反比例函数解决问题
- 第3章 圆：3.1 圆的相关概念；3.2 确定圆的条件；3.3 圆的对称性；3.4 圆周角；3.5 点与圆、直线与圆的位置关系；3.6 正多边形与圆；3.7 扇形
- 第4章 数据的集中趋势和离散程度：4.1 平均数；4.2 中位数与众数；4.3 四分位数和箱线图；4.4 数据的离散程度
- 第5章 等可能条件下的概率：5.1 等可能性；5.2 求等可能条件下的概率；5.3 概率的应用——抽签方法合理吗？；5.4 概率的应用——概率帮你做估计

### 九年级下册（现行版（provisional））
- 第5章 二次函数：5.1 二次函数；5.2 二次函数的图像和性质；5.3 用待定系数法确定二次函数表达式；5.4 二次函数与一元二次方程；5.5 用二次函数解决问题
- 第6章 图形的相似：6.1 图上距离与实际距离；6.2 黄金分割；6.3 相似图形；6.4 探索三角形相似的条件；6.5 相似三角形的性质；6.6 图形的位似；6.7 用相似三角形解决问题
- 第7章 锐角三角函数：7.1 正切；7.2 正弦、余弦；7.3 特殊角的三角函数；7.4 由三角函数值求锐角；7.5 解直角三角形；7.6 用锐角三角函数解决问题
- 第8章 统计和概率的简单应用：8.1 中学生的视力情况调查；8.2 货比三家；8.3 统计分析帮你做预测；8.4 抽签方法合理吗；8.5 概率帮你做估计；8.6 收取多少保险费才合理

## 苏科版初中物理各册完整目录

以下章、节照各册预览图目录页抄录（不含正文）；引言三节、各章末跨学科实践栏（无具体主题名）与附录一并列出，映射不落点。

### 八年级上册（2022 课标修订版）
- 引言：一、奇妙的物理现象；二、物理学与科技强国；三、体验科学探究
- 第一章 声现象：一、声音是什么；二、声音的特性；三、噪声及其控制；四、人耳听不到的声音；跨学科实践
- 第二章 光现象：一、光的色彩；二、光的直线传播；三、平面镜；四、光的反射
- 第三章 光的折射 透镜：一、光的折射；二、透镜；三、凸透镜成像的规律；四、透镜的应用；五、人眼看不见的光；跨学科实践
- 第四章 物态变化：一、物质的三态 温度的测量；二、汽化和液化；三、熔化和凝固；四、升华和凝华；五、水循环；跨学科实践
- 第五章 物体的运动：一、长度与时间的测量；二、速度；三、直线运动；四、运动的相对性

### 八年级下册（2022 课标修订版）
- 第六章 物质的物理属性：一、质量及其测量；二、密度；三、密度知识的应用；四、物质的物理属性；跨学科实践
- 第七章 力：一、力 弹力；二、重力 力的示意图；三、摩擦力；四、力的作用是相互的
- 第八章 力与运动：一、二力平衡；二、牛顿第一定律；三、力与运动的关系；跨学科实践
- 第九章 压强和浮力：一、压强；二、液体的压强；三、气体的压强；四、浮力；五、物体的浮与沉；跨学科实践
- 第十章 从粒子到宇宙：一、走进分子世界；二、静电现象；三、探索更小的微粒；四、日心说与太阳系；五、宇宙探秘

### 九年级上册（2022 课标修订版）
- 第十一章 简单机械和功：一、杠杆；二、滑轮；三、功；四、功率；五、机械效率；跨学科实践
- 第十二章 机械能和内能：一、机械能；二、内能 热传递；三、物质的比热容；四、机械能与内能的相互转化
- 第十三章 简单电路：一、初识家用电器和电路；二、电路连接的基本方式；三、电流和电流表；四、电压和电压表；五、串、并联电路的特点；跨学科实践
- 第十四章 欧姆定律：一、电阻；二、变阻器；三、欧姆定律；四、欧姆定律的应用；跨学科实践

### 九年级下册（2022 课标修订版）
- 第十五章 电功和电热：一、电功；二、电功率；三、电流的热效应 焦耳定律；四、家庭电路与安全用电；跨学科实践
- 第十六章 电和磁：一、磁体与磁场；二、电流的磁场；三、磁场对电流的作用 电动机；四、电磁感应 发电机；跨学科实践
- 第十七章 电磁波与现代通信：一、信息与信息传播；二、电磁波及其传播；三、现代通信
- 第十八章 能源与可持续发展：一、能源利用与社会发展；二、核能 太阳能；三、能量转化的基本规律；四、能源与可持续发展；跨学科实践

## 苏科版初中生物学各册完整目录

以下单元、章、节照各册预览图目录页抄录（不含正文）；单元序号贯通四册，同一单元可跨册，行首写「单元·章」，跨册续接处不另标。

### 七年级上册（2022 课标修订版）
- 第1单元 走进生命世界·第1章 生物学——研究生命的科学：第1节 生物与生物学；第2节 生物学研究的基本方法
- 第2单元 我们生活的生物圈·第2章 生物与环境：第1节 生物生存依赖一定的环境；第2节 生物对环境的适应和影响
- 第2单元 我们生活的生物圈·第3章 生态系统和生物圈：第1节 多种多样的生态系统；第2节 生态系统中不同生物之间的食物关系；第3节 维护生态系统的稳定
- 第3单元 生物体的结构层次·第4章 生物体有相同的基本结构：第1节 细胞是生物体结构和功能的基本单位；第2节 单细胞生物
- 第3单元 生物体的结构层次·第5章 生物体有相似的结构层次：第1节 细胞的分裂与分化；第2节 多细胞生物的结构层次
- 第4单元 生物的多样性·第6章 生物的命名与分类：第1节 生物的命名；第2节 生物的分类

### 七年级下册（2022 课标修订版）
- 第4单元 生物的多样性·第7章 藻类与植物类群：第1节 藻类；第2节 苔藓植物与蕨类植物；第3节 种子植物
- 第4单元 生物的多样性·第8章 动物的主要类群：第1节 无脊椎动物；第2节 脊椎动物
- 第4单元 生物的多样性·第9章 微生物：第1节 病毒与细菌；第2节 真菌
- 第4单元 生物的多样性·第10章 保护生物多样性：第1节 认识生物多样性；第2节 保护生物多样性 我们在行动
- 第5单元 植物的生活·第11章 植物的生命周期：第1节 种子的萌发；第2节 植物的生长；第3节 植物的开花和结果
- 第5单元 植物的生活·第12章 植物维持生物圈的稳定：第1节 植物是生物圈中的生产者；第2节 植物维持生物圈中的碳氧平衡；第3节 植物参与生物圈中的水循环

### 八年级上册（2022 课标修订版）
- 第6单元 人体的生理活动·第13章 人体对营养物质的获取：第1节 饮食与营养；第2节 人体对食物的消化和吸收；第3节 科学的饮食
- 第6单元 人体的生理活动·第14章 人体内的物质运输：第1节 血液；第2节 血管与心脏；第3节 血液循环
- 第6单元 人体的生理活动·第15章 人体的气体交换与废物排出：第1节 人体与外界进行气体交换；第2节 人体内废物和多余水的排出
- 第6单元 人体的生理活动·第16章 人体生命活动的调节：第1节 人体的神经调节；第2节 人体的感觉；第3节 人体的激素调节；第4节 人体的运动

### 八年级下册（2022 课标修订版）
- 第7单元 健康地生活·第17章 人类对疾病的抵御：第1节 人体的免疫防线；第2节 传染病的预防
- 第7单元 健康地生活·第18章 现代生活与人类的健康：第1节 选择健康的生活方式；第2节 用药与急救；第3节 远离烟酒 拒绝毒品
- 第8单元 遗传与进化·第19章 生物通过生殖产生后代：第1节 动物的生殖；第2节 人的生殖
- 第8单元 遗传与进化·第20章 遗传信息控制生物的性状：第1节 生物的性状与基因；第2节 基因的传递；第3节 人的性别遗传；第4节 生物的变异
- 第8单元 遗传与进化·第21章 生命的起源与生物的进化：第1节 生物来自共同的祖先；第2节 多种多样的生物是长期进化的结果；第3节 人类的起源与进化

## 苏教版初中生物学各册完整目录

以下单元、章、节照各册预览图目录页抄录（不含正文）；单元序号贯通四册，同一单元可跨册，行首写「单元·章」，跨册续接处不另标。

### 七年级上册（2022 课标修订版）
- 第1单元 生物体的结构层次·第1章 认识细胞：第1节 走进生物学实验室；第2节 动物细胞的结构与功能；第3节 植物细胞的结构与功能
- 第1单元 生物体的结构层次·第2章 生物体的组成：第1节 细胞的分裂和分化；第2节 单细胞生物；第3节 多细胞生物
- 第2单元 生物的多样性·第3章 形形色色的藻类和植物：第1节 藻类和苔藓植物、蕨类植物；第2节 种子植物
- 第2单元 生物的多样性·第4章 千姿百态的动物：第1节 无脊椎动物；第2节 脊椎动物
- 第2单元 生物的多样性·第5章 无处不在的微生物：第1节 真菌、细菌和病毒；第2节 微生物和人类的关系
- 第2单元 生物的多样性·第6章 生物的分类和多样性保护：第1节 生物的分类；第2节 生物的多样性；第3节 生物资源的保护

### 七年级下册（2022 课标修订版）
- 第3单元 生物与环境·第7章 生态系统：第1节 生态系统的构成；第2节 食物链和食物网；第3节 生物圈
- 第3单元 生物与环境·第8章 生态系统的自我调节和生态安全：第1节 生态系统的自我调节；第2节 生态安全
- 第4单元 植物的生活·第9章 绿色开花植物的生命周期：第1节 种子的萌发；第2节 植物的生长；第3节 植物的繁殖
- 第4单元 植物的生活·第10章 植物的营养与物质运输：第1节 植物的营养器官；第2节 生物圈中的水循环
- 第4单元 植物的生活·第11章 植物的光合作用和呼吸作用：第1节 植物的光合作用；第2节 植物的呼吸作用；第3节 光合作用和呼吸作用原理的应用；第4节 植物在生物圈中的重要作用

### 八年级上册（2022 课标修订版）
- 第5单元 人体生理与健康·第12章 消化系统：第1节 食物中的营养物质；第2节 消化和吸收；第3节 合理膳食与食品安全
- 第5单元 人体生理与健康·第13章 循环系统：第1节 血液、血管和心脏；第2节 血液循环
- 第5单元 人体生理与健康·第14章 呼吸系统：第1节 肺与外界的气体交换；第2节 人体内的气体交换
- 第5单元 人体生理与健康·第15章 泌尿系统：第1节 肾脏与尿液形成；第2节 人体排泄的途径
- 第5单元 人体生理与健康·第16章 人体生命活动的调节：第1节 神经系统的调节；第2节 人体的感觉和感觉器官；第3节 内分泌系统的调节；第4节 青春期发育

### 八年级下册（2022 课标修订版）
- 第5单元 人体生理与健康·第17章 传染病和免疫：第1节 人体的免疫功能；第2节 传染病的传播和控制
- 第5单元 人体生理与健康·第18章 健康生活：第1节 癌症和心血管疾病；第2节 健康的生活方式；第3节 常用的急救方法
- 第6单元 遗传与进化·第19章 生物的生殖：第1节 生物的无性生殖；第2节 生物的有性生殖
- 第6单元 遗传与进化·第20章 生物的遗传和变异：第1节 生物的遗传物质；第2节 生物性状的决定；第3节 人的性别决定；第4节 生物的变异；第5节 杂交育种与转基因育种
- 第6单元 遗传与进化·第21章 生命起源和生物进化：第1节 生命起源的探索；第2节 生物进化的证据；第3节 生物进化的理论；第4节 人类的起源与进化

## 译林版初中英语各册完整目录

以下 Unit 名与 Grammar、Pronunciation、Word power 栏照各册 Contents 页原图抄录（不含正文）；九年级下册只有 4 个 Unit，语法栏为复习性的 Uses of it、Tenses、Sentences。

### 七年级上册（2022 课标修订版）
- Unit 1 This is me!：Grammar: Simple present tense (I)；Pronunciation: Vowels (I)
- Unit 2 Hobbies：Grammar: Simple present tense (II)；Pronunciation: Vowels (II)
- Unit 3 Welcome to our school!：Grammar: A Personal pronouns (subject form)；Grammar: B Personal pronouns (object form)；Pronunciation: Consonants (I)
- Unit 4 School days：Grammar: A Prepositions of time；Grammar: B Adverbs of frequency；Pronunciation: Vowels (III)
- Unit 5 A healthy lifestyle：Grammar: Countable and uncountable nouns；Pronunciation: Consonants (II)
- Unit 6 My clothes, my style：Grammar: Asking questions；Pronunciation: Vowels (IV)
- Unit 7 Be wise with money：Grammar: A Using some/any；Grammar: B Using there be；Pronunciation: Consonants (III)
- Unit 8 Let's celebrate!：Grammar: Present continuous tense；Pronunciation: /w/ and /v/

### 七年级下册（2022 课标修订版）
- Unit 1 Home：Grammar: A Cardinal numbers；Grammar: B Ordinal numbers；Pronunciation: Syllables in words
- Unit 2 Neighbourhood：Grammar: A Simple future tense with will；Grammar: B Simple future tense with be going to；Pronunciation: Linking sounds
- Unit 3 My hometown：Grammar: A Using a, an and the；Grammar: B Prepositions of place；Pronunciation: Stress in a word
- Unit 4 Chinese folk art：Grammar: A Noun + 's；Grammar: B Possessive adjectives and pronouns；Pronunciation: Stress in sentences
- Unit 5 Animal friends：Grammar: A Using adjectives；Grammar: B Using can, could and may；Pronunciation: Poetry and rhyme
- Unit 6 Beautiful landscapes：Grammar: A Using indefinite pronouns；Grammar: B Using what and how to express strong feelings；Pronunciation: Intonation
- Unit 7 Outdoor fun：Grammar: Simple past tense (I)；Pronunciation: The -ed ending
- Unit 8 Wonderland：Grammar: Simple past tense (II)；Pronunciation: Sense groups

### 八年级上册（2022 课标修订版）
- Unit 1 Friendship：Grammar: Comparative and superlative adjectives；Word power: The suffixes -ful and -less
- Unit 2 School life：Grammar: A Comparing the amount of things；Grammar: B Using as ... as；Word power: The suffixes -ish, -ian, -ese and -n
- Unit 3 To be a good learner：Grammar: A Comparative and superlative adverbs；Grammar: B Reflexive pronouns；Word power: The suffixes -er, -or and -ist
- Unit 4 DIY fun：Grammar: A Imperative sentences；Grammar: B Using should and had better；Word power: The prefixes un-, in- and im-
- Unit 5 Wild animals：Grammar: A Using verbs + to-infinitives；Grammar: B Using to-infinitives to express purpose；Grammar: C Using verbs + objects + infinitives with/without to；Word power: The suffixes -ing, -ness and -ion
- Unit 6 Seasons：Grammar: A Verbs and sentence structures (I)；Word power: The suffix -y
- Unit 7 The natural world：Grammar: A Verbs and sentence structures (II)；Grammar: B Using and, but, or and so；Word power: The suffix -ly
- Unit 8 Safe and sound：Grammar: Past continuous tense；Word power: Creating new words

### 八年级下册（2022 课标修订版）
- Unit 1 Past and present：Grammar: Present perfect tense
- Unit 2 Amazing China：Grammar: A Using have/has been and have/has gone；Grammar: B Verbs with for and since
- Unit 3 The world at one click：Grammar: Simple past tense and present perfect tense
- Unit 4 A good read：Grammar: Using question words + to-infinitives
- Unit 5 Good manners：Grammar: A Using enough and too；Grammar: B Using enough to and too ... to
- Unit 6 Sunshine for all：Grammar: A It is + adjective + to-infinitive；Grammar: B It is + adjective + for ... + to-infinitive；Grammar: C It is + adjective + of ... + to-infinitive
- Unit 7 Charities：Grammar: Passive voice in the simple present and past tenses
- Unit 8 A green world：Grammar: Passive voice in the simple future tense

### 九年级上册（2022 课标修订版）
- Unit 1 Know yourself：Grammar: A Connecting ideas；Grammar: B Object clauses introduced by that
- Unit 2 Teenage problems：Grammar: A Object clauses introduced by if or whether；Grammar: B Object clauses introduced by question words
- Unit 3 Never give up：Grammar: A Using before, after, when and while；Grammar: B Using since, till and until；Grammar: C Using as soon as and whenever
- Unit 4 Life is beautiful：Grammar: A Using verb-ing；Grammar: B Using verb-ed
- Unit 5 Music speaks：Grammar: A Giving reasons with because and for；Grammar: B Giving reasons with since and as
- Unit 6 The art of the brush：Grammar: A Defining relative clauses；Grammar: B Relative pronouns
- Unit 7 The big screen：Grammar: A Using although/though；Grammar: B Using so ... that and such ... that；Grammar: C Using so that
- Unit 8 The world of literature：Grammar: A Using if；Grammar: B Using unless

### 九年级下册（现行版（provisional））
- Unit 1 Asia：Grammar: Uses of it
- Unit 2 Great people：Grammar: Tenses
- Unit 3 Robots：Grammar: Sentences (I)
- Unit 4 Life on Mars：Grammar: Sentences (II)

## 译林版单元级落点所据单元主题

单元级落点（词汇、功能、读写按单元主题落）所据的 Welcome to the unit 与 Reading 栏题名，照各册 Contents 页原图：

- 译林七上 Unit 1 This is me!：Welcome to the unit: Greetings；Reading: Welcome to Class 1, Grade 7!
- 译林七上 Unit 2 Hobbies：Welcome to the unit: What do you like to do?；Reading: A fan of science
- 译林七上 Unit 3 Welcome to our school!：Welcome to the unit: Places at school；Reading: Our wonderful school
- 译林七上 Unit 4 School days：Welcome to the unit: A day at school；Reading: School days
- 译林七上 Unit 5 A healthy lifestyle：Welcome to the unit: All kinds of food；Reading: Lifestyle: healthy or not?
- 译林七上 Unit 7 Be wise with money：Welcome to the unit: Gifts around the world；Reading: Family money management
- 译林七上 Unit 8 Let's celebrate!：Welcome to the unit: Festivals around the world；Reading: Happy New Year
- 译林七下 Unit 1 Home：Welcome to the unit: Different types of houses；Reading: Homes around the world
- 译林七下 Unit 5 Animal friends：Welcome to the unit: Animal facts；Reading: Poems about pets
- 译林七下 Unit 6 Beautiful landscapes：Welcome to the unit: Different landscapes；Reading: Four main landscapes
- 译林七下 Unit 7 Outdoor fun：Welcome to the unit: Let's have fun；Reading: A cycling trip
- 译林七下 Unit 8 Wonderland：Welcome to the unit: A world of fantasy stories；Reading: Down the rabbit hole
- 译林八上 Unit 3 To be a good learner：Welcome to the unit: Learning to learn；Reading: A love of learning
- 译林八上 Unit 6 Seasons：Welcome to the unit: Weather and seasons；Reading: A poem about seasons
- 译林八下 Unit 1 Past and present：Welcome to the unit: Transport at different times；Reading: The rise of Shenzhen
- 译林八下 Unit 4 A good read：Welcome to the unit: Choosing what to read；Reading: Gulliver in Lilliput
- 译林八下 Unit 5 Good manners：Welcome to the unit: Doing the right things；Reading: When in Rome, do as the Romans do
- 译林八下 Unit 6 Sunshine for all：Welcome to the unit: People in need；Reading: A volunteering experience
- 译林八下 Unit 8 A green world：Welcome to the unit: Four types of pollution；Reading: A green country
- 译林九上 Unit 1 Know yourself：Welcome to the unit: Different personalities；Reading: People who are happy with their jobs
- 译林九上 Unit 2 Teenage problems：Welcome to the unit: Common teenage problems；Reading: What should I do?
- 译林九上 Unit 5 Music speaks：Welcome to the unit: Musical instruments around the world；Reading: Tan Dun's music
- 译林九上 Unit 7 The big screen：Welcome to the unit: Films for every taste；Reading: A great film star
- 译林九下 Unit 4 Life on Mars：Welcome to the unit: Life in space；Reading: Life on another planet

## 未收录

- 苏科版小学、高中：平台无册。
- 苏教版初中数学：平台无册；苏教版高中：本次未收录。
- 译林版高中 7 册：本次未收录。
