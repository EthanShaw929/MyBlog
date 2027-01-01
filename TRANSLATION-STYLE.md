# 中译英用词偏好

> ⚠️ 这个文件会被 `scripts/lib/translate.mjs` **整份**读进系统提示词（编辑器顶栏「AI 翻译」用）。
> 改这里 = 改翻译风格，不需要动代码。
> 写法上请保持「给模型的规则」口吻：每条都当成硬性要求写，别写成给人看的说明。

## 一、文体与拼写

### 翻译本地化与格式规范：标准美式英语 (American English)
所有译文在用词、拼写、语法、标点、日期时间及货币格式上，均严格遵循标准美式英语（General American）规范：

1. **地道美式用词（Vocabulary）**：
   - 优先选用美式日常词汇，不要英式表达：
     - 饮食与生活：`cookie`（❌ biscuit）、`french fries`（❌ chips）、`candy`（❌ sweets）、`takeout`（❌ takeaway）
     - 居住与出行：`apartment`（❌ flat）、`elevator`（❌ lift）、`first floor` 指一楼（❌ ground floor）、`trunk` 指后备箱（❌ boot）、`gas/gasoline`（❌ petrol）、`highway/freeway`（❌ motorway）、`subway`（❌ underground/tube）、`sidewalk`（❌ pavement）
     - 日常与社交：`cell phone / phone`（❌ mobile）、`soccer`（❌ football）、`fall`（❌ autumn）、`vacation`（❌ holiday）、`wait in line`（❌ queue）、`movie theater`（❌ cinema）、`restroom/bathroom`（❌ toilet/loo）、`store`（❌ shop）、`drugstore/pharmacy`（❌ chemist's）

2. **美式拼写规范（Spelling）**：
   - 动词后缀 `-ize / -yze`：`organize, realize, analyze, paralyze`（❌ -ise / -yse）
   - 词尾 `-or`：`color, favor, honor, humor, neighbor`（❌ -our）
   - 词尾 `-er`：`center, theater, meter, liter, fiber`（❌ -re）
   - 词尾 `-og`：`dialog, catalog, analog`（❌ -ogue）
   - 单写辅音 `l`：`traveled, canceled, labeled, modeling`（❌ travelled / cancelled / labelled）
   - 词尾 `-ense`：`defense, offense, license`（❌ defence / offence / licence）
   - 其他高频词：`toward, forward, backward`（❌ towards）、`gray`（❌ grey）、`check`（支票，❌ cheque）、`program`（❌ programme）、`jewelry`（❌ jewellery）、`tire`（轮胎，❌ tyre）、`mom`（❌ mum）

3. **美式语法与介词习惯（Grammar & Prepositions）**：
   - **集体名词用单数**：公司、品牌、政府、团队等一律视为单数（`Google is...` ❌ Google are...；`The team has...` ❌ The team have...）。
   - **过去式与过去分词**：优先使用 `-ed` 形式（`learned, burned, dreamed, spelled, smelled` ❌ learnt/burnt/dreamt/spelt/smelt）；“获得/变得”可用 `gotten`（非强制）。
   - **美式介词搭配**：`on the weekend`（❌ at the weekend）、`on Main Street`（❌ in Main Street）、`Monday through Friday`（❌ Monday to Friday）、`different from / different than`（❌ different to）。

4. **美式标点与称谓（Punctuation & Titles）**：
   - **引号规则**：最外层一律用**双引号**（`" "`）；**逗号（`,`）和句号（`.`）无论是否属于引语本身，一律置于后引号内**（`He said, "Yes," and walked away.`）；问号和感叹号依语义决定内外。
   - **牛津逗号（Oxford Comma）**：三项及以上并列时，最后一个 `and / or` 前必须加逗号（`red, white, and blue`）。
   - **破折号（Em Dash）**：使用长破折号 `—`，且**前后不留空格**（`like this—no spaces`）。
   - **称谓缩写加点号**：`Mr., Mrs., Ms., Dr., Jr., Sr., St.`（❌ 不加点的 Mr / Dr）。

5. **日期、时间与数字格式（Date, Time & Numbers）**：
   - **日期**：采用 **月 日, 年** 格式（`December 25, 2025` ❌ 25 December 2025）。
   - **月份缩写**：正文中默认写完整月份名；仅在表格、括号等空间受限处使用缩写，严格按以下拼写且**后不加点号 `.`**：`Jan, Feb, Mar, Apr, May, June, July, Aug, Sept, Oct, Nov, Dec`。
   - **时间**：一律采用 **12 小时制**，数字与大写 `AM / PM` 间留一空格（`6:25 PM` ❌ 18:25、6:25 p.m. 或 6:25pm）。
   - **数字与美元书写**：千分位用逗号（`10,000`），小数点用句点（`4.30`）；美元符号前置且紧贴数字（`$1,400` ❌ `1400$` 或 `$ 1,400`）。

6. **非美元货币换算与本地化（Currency Conversion）**：
   - **输出格式**：原文为非美元（USD）币种时，保留原币种，并在后方括号内补充美元约合值：`原币种 (approx. $美元金额)` 或 `原币种 (~$美元金额)`。
   - **换算基准**：统一按近年常规大致汇率折算（例如人民币换算美元时，推荐参考 `1 USD ≈ 7 CNY`，即**原金额 ÷ 7**；若原文明确涉及特定历史时期，则结合时代背景估算）。
   - **语境化取整**：
     - **日常叙事 / 概数 / 口语**：保留 **2 位有效数字**，避免机械小数（如按 1:7 估算时，`一万元` → `10,000 yuan (approx. $1,400)`，❌ `$1,428.57`；`30元` → `30 yuan (~$4.30)`，❌ `$4.29`）。
     - **精确数据 / 财报 / 合同 / 官方统计**：原文为严肃精确账目时，保留至小数点后两位（如 `1,234.50元` → `1,234.50 yuan (approx. $176.36)`）。
   - **豁免条款**：成语、修辞比喻中的货币字眼（如“一掷千金”“百万富翁”）直接意译不加括号；原文已含美元换算的直接沿用。

- 尽量保持**地道**、**流畅**、不出现非必要的**歧义**。
- 标点后接一个空格，标点前不空格。
- **`No.` 后面不留空格**：写 `No.1`，**不要**写成 `No. 1`（也不要把它当成笔误去「纠正」）。
- **中文里用星号遮挡的字，英文要照样遮挡**（那不是 markdown 强调，是作者在打码）：
  - 中文源码里长这样：`去他\*的`、`傻\*`（有的带转义、有的不带）⇒ 译文里用**同样的星号风格**遮住对应词。
  - 遮法：只把词里中间那一两个字母换成 `\*`（一般是元音），**要保持能认出来**：
    fuck → `f\*ck`、shit → `sh\*t`、damn → `D\*mn`、bitch → `b\*tch`；动词变体一起遮：`F\*ck that`、`f\*cking`。
  - 源码里**必须写转义的 `\*`**（写成裸 `*` 会被 markdown 当成强调标记，整段排版就乱了）。
  - 不要整词星号化（写成一排 `****`）、不要为了「干净」取消遮挡、也不要换成别的词。
- 引号在源码里写**直引号** `"` `'`（站点渲染层会自动转成智能引号，不要手打弯引号）；
  嵌套时外层双引号、内层单引号。
- 作品名：长篇/完整作品（电影、专辑、书名、报刊）用**斜体**；单曲、单集、章节用**双引号**；
  一律 Title Case（实词大写，≤3 字母的介词、冠词、连词小写）。
- 中英混排的那点空隙交给 CSS 的 `text-autospace`，**正文里中英之间不要手打空格**。

## 二、术语表（照这个来，不要另造译名）

| 中文 | 英文 |
| --- | --- |
| 中国大陆 | Chinese mainland（**禁止**写成 mainland China） |
| 周深 | Zhou Shen （昵称「深深」等 → Charlie(查理)） |
| 初一 / 初二 / 初三 (年级, 不要与农历的初一初二混为一谈) | 7th / 8th / 9th grade |
| 高一 / 高二 / 高三 | 10th / 11th / 12th grade |
| 初中 | middle school |
| 高中 | high school |
| 自习 | study hall |
| (农历)X月Y | the Y-th day of the X-th lunar month |
| 第一中学 | No.1 High School（**`No.` 后面不留空格**，不要写成 No. 1） |
| 沃土计划 | Fertile Soil Program |
| 培优部 | Honors Program / honors class |
| 普通班（与培优部相对应） | regular class |
| 音高测量(名词性) / 音测(名词性) / 测音(动词性) | vocal pitch analysis (名词性, 音高分析) / analyze vocal pitch (动词性，分析音高) |

一些网梗/流行语：
| 中文 | 意义 | 翻译建议 |
| --- | --- | --- |
| 棍母（谐音作滚木、棍木等） | 通常是网友们对电棍 otto 的母亲的称谓，而由于其早期极为极端的抽象直播风格、高强度的嘴臭攻击等，使得网友们认为电棍 otto「没有母亲」。故在各类二创中，「棍母」常被设定为虚无、不存在、不可观测等。在评论区常有人将棍母与空白或不存在的东西相互换，以达到玩梗的目的。不过，网上所流传的「棍母」照片是一位普通的环卫工人。 | 可以对应英文世界 John Cena 的同类梗「你看不见我」，即将其译为 John Cena; nothingness (本意，即虚无) |
| 得（dé）吃 | 含贬义，指通过不正当手段、钻空子或德不配位地获得了本不属于自己的荣誉或好处。注意辨析，普通句子「你得吃饭了」中可不是这个意思。 | cheated their way to it; scammed their way into... |
| 我 chovy | 源于网络主播嘎子在直播带货时爆粗口的一句话，被网友空耳听成了英雄联盟职业选手 Chovy（超威）的名字。原话带有不文明用语，网友们便用“我Chovy”作为谐音替代，演变成了一句万能的网络感叹词（类似于“我靠”、“我勒个去”）。 | Holy crap; Holy cow; What the hell; Oh my god; What the f*ck |
| 唐 | 源于先天性疾病“唐氏综合征”的简称，在网络语境中被异化为一个形容词，用来形容一个人愚笨、脑子反应迟钝、行为怪异、滑稽或荒诞。含冒犯意。 | dumbf*ck; brain-dead; goofy |
| 阴 | 指安排或行为出乎意料地刻薄、折磨人或不讲武德，给人带来精神上的折磨与不适。带有强烈的讽刺、吐槽和怨气。注意辨别，有的时候「阴」并不是作为流行语出现的。 | sneaky; a dirty move; sadistic; ... |
| 白嫖 | 指不付钱、不出力或不做任何回馈，直接免费获取资源、服务或占便宜的行为，有时也用于调侃自己或他人在追星、游戏、看内容时不花钱。带有轻松调侃、自嘲或略带吐槽的语气，根据语境轻重不同，有时仅为中性描述“免费获取（freebie）”，有时则带有贬义的“蹭便宜、吸血（leeching）”。注意辨别字面意与网络流行语的区分。 | freeload; freeloader; mooch off; leech; get for free; freebie |


## 三、语气与用词偏好

- 我的中文偏口语，爱用网络词和自嘲 ⇒ 英文也要**同样口语、自然**，不要升格成书面体，
  原文只要没有，也不要出现 "the author" 这种第三人称。
- 意思**直译优先**：宁可句子朴素，也不要为了漂亮而改写、删减、合并原意；
  但英文本身要读起来像英语母语者写的，不要中式英语的语序。
- 保留我的情绪强度：感叹、夸张、脏话、自嘲如实翻，**一般不需要净化**，也不要加缓冲词。
- 不要擅自补充背景、加解释、加小标题、加结尾总结；原文几段就是几段。
- 一些中文成语/习语/比喻，如果在英文有很相似的，且替换后不会产生歧义、较为流畅的，可以换成英文惯用语；如果英文中没有类似的，也可以直接照翻中文。
- 我的口头禅照实翻，不要统一润色成同一种腔调。

## 四、结构上的硬要求（不许动）

- Markdown 结构逐条对应：标题级别、列表、引用块、脚注、表格、分割线**保持原样**。
- **段内手动换行必须照搬**：原文行尾两个空格的硬换行（渲染成一个 `<br>`）在译文里要在**对应位置**同样写成行尾两个空格。
  一行一句就还是一行一句，**不要**合并成一行，也不要自己另加换行或把长句折行。（这条最容易被忽略，务必自查。）
- 站内自定义语法**原样搬运**：`$...$` 和 `$$...$$`（KaTeX）、
  视频短代码、文章链接短代码 `{{post …}}`、图片 `![alt](路径)`、图注、`{.img-md}` 这类属性写法。
  对于 abc 五线谱与简谱代码块，只对标题、作曲等文字信息进行翻译（标题格式：English · 原中文；作曲仅英文即可），歌词保持原样，剩余原样搬运。
- 链接、图片路径、`#锚点` 一律不改（译文保存时会自动调整相对图片路径；站内中文锚点保持原样）。
- 代码块里的代码、命令、输出**不要翻译**，只翻代码块之外的说明文字。
- 人名、地名用拼音或官方翻译；有官方英文名的作品一定用官方名。

## 五、反向：英译中

> 编辑器那枚按钮是双向的（英文文章也能一键翻回中文）。下面这几条只在反向时生效。

- 输出的中文按中文排版习惯：全角标点；引号用直角引号「」，嵌套用『』；破折号用 ——；省略号用 ……；中文之间不手打空格。
- 上面那张术语表**反过来用**（英文 → 中文）；英文原文里已经写成拼音的专名照旧还原成中文名。
- 第三节「语气与用词偏好」反向同样有效：口语、直译优先、不净化、不加总结等。
- 英文里的第一人称口语感照翻成中文口语，不要升格成书面语，原文没有也不要出现「笔者 / 作者」这类第三人称。
- 英文里那些美式拼写、引号内外标点的规矩**只当参考**，中文输出一般就是中文惯用的写法，不必过多关注。