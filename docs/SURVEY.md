# usashja.org 现状调查（2026-12-06）

来源：sitemap.xml 中的 47 个网址 + 首页，全部下载并逐页解析；关键页面已在 1440px 桌面和 390px 手机两种宽度截全屏图。

## 1. 导航（顺序和文字照原样，包括原有拼写）

顶部：左侧 4 个社交图标（Facebook、X、YouTube、Instagram），中间是 Logo（SHJA USA · WRESTLING · JUDO），Logo 下方一行菜单：

1. REGISTRATION → /registration
2. GIVINIG（原文拼写如此）→ /giving-page
3. BLOG → /blog
4. VIDEOS → /videos
5. GALLERY（下拉菜单）
   - SOUTHERN CALIFORNIA UNIVESITY OF HEALTH SCIENCE（原文拼写如此）→ /soth
   - SOUTHERN CALIFORNIA CHINESE CULTURAL ASSOCIATION → /southern-california-chinese-cultural-association
   - LOS ANGELES SHUAI JIAO TEAM → /los-angeles-shuai-jiao-team
   - UNIVERSITY OF CALIFORNIA, IRVINE → /university-of-california-irvine

手机上：左边是汉堡菜单，Logo 居中。

## 2. 页面清单

### A. 公开页面（在导航或页面链接里能点到）
| # | 页面 | 内容 |
|---|---|---|
| 1 | `/`（首页；`/about` 内容相同） | 黑底。标题“INTERNATIONAL SHUAIJIAO MARTIAL ARTS ASSOCIATION”，下面是简介段落；一张全宽合影；“Coach Guanda He”履历列表配一张照片；照片拼贴；“Los Angeles Shuai Jiao Wrestling Team”介绍段落；“Contact Us”手风琴（Location 列 3 个训练点，Questions 列邮箱和电话） |
| 2 | `/registration` | 标题“Request A Class Package”，三列卡片：FREE TRIAL / 10-DAYS PASS / 30-DAYS PASS，每张卡有时间表和 INQUIRY 按钮（mailto 链接） |
| 3 | `/giving-page` | 全宽横幅照片；“Donate Today”段落；Squarespace 捐款表单（基金：Military and Law Enforcement Appreciation Program / General Fund；金额 $5 / $10 / $25 / $50 / 自定义；一次 / 每周 / 每月；Donate 按钮）；501(c)(3) 说明文字 |
| 4 | `/blog` | 浅灰底，3 列卡片网格，共 9 篇文章（下面另列） |
| 5 | `/videos` | 黑底。“Recent Videos”6 个 YouTube 嵌入，“SHJA® Introduce”12 个嵌入（共 19 个 YouTube 视频，含播放列表） |
| 6 | `/soth` | 图片卡片页：TRAINING / ACHIEVEMENT → 两个相册页 |
| 7 | `/southern-california-chinese-cultural-association` | 卡片：TRAINING / PERFORMANCE / PERFORMANCE VIDEOS → 三个相册页（视频页是 3 张缩略图，点开跳到 YouTube） |
| 8 | `/los-angeles-shuai-jiao-team` | 卡片：TEAM ACHIEVEMENT / TEAM TRAINING / REPORTS / TOURNAMENT → 四个相册页 |
| 9 | `/university-of-california-irvine` | 卡片：TRAINING / VIDEOS → 两个相册页（视频页是缩略图，点开跳到 YouTube） |
| 10–20 | 上面 4 个训练点下的 11 个相册页 | 全宽图片网格，带“上一个 / 下一个”翻页 |

### B. 博客文章（9 篇，按日期倒序）
1. From the U.S. Marines to the World Championship: Mulin He Wins Gold…（10/21/26，Competition Report）
2. New Shuai Jiao and Judo Program（9/13/26）
3. LA Shuai Jiao Team Earns Five Medals at 42nd TCAAT Tournament（9/13/26）
4. 2025 Golden State Open Judo Competition（5/6/25，有 1 个 YouTube Shorts 嵌入）
5. 2025 Spring Judo Tournaments（3/25/25）
6. Military and law enforcement apprecitaion program（12/12/24，正文只有一张图）
7. Wrestling and Judo Class Enrollment（7/31/20，列表卡片直接链接到外部 sccca.org，但站内也有一个文章页）
8. The 30th Annual San Francisco Bay Area Wrestling Championships（3/11/19）
9. Mission of Chinese Wrestling（3/11/19，中英双语）

另外还有：分类页 10 个（只有“Competition Report”下有文章，其余是空的）、标签页 4 个（Game Releases、Hot Take 等是模板默认留下的标签）。

### C. 没放进导航、但 sitemap 里能访问的页面（内容是 Squarespace 模板占位文字）
- `/content`：“Online Training / Club Member $10.00”、Lorem ipsum、讲师“Monet Goode”等，全是模板示例内容
- `/donate`：“Send a tip”，正文是模板默认的 “It all begins with an idea…”
- `/enroll`：“Choose Your Package”加模板引言
- `/stream`：只有 1 个真实 YouTube 视频，“Upcoming Streams”列表全是占位的 “Stream Name + Link Goes Here”

**建议：这 4 页不复刻**（复刻了等于把模板占位内容带过来）。如果你希望完全一致，我也可以照搬。

## 3. 设计要点
- **字体**：全站标题、正文、导航都是 **Times New Roman**（系统自带字体），按钮用 **Georgia**。没有用 Squarespace 或 Adobe 授权字体，所以不用换字体。为了在没有 Times New Roman 的设备上（安卓、Linux）显示一致，我打算加上 Google Fonts 的 **Tinos** 作为备用字体，它和 Times New Roman 的字形尺寸完全兼容。
- **配色**：页头白底；主体大多是**黑底白字**（首页、注册、捐款、视频页）；博客和相册目录页是**浅灰底 #EAEAEE、黑字**；强调色是浅蓝 **#8DB4DC**，用在按钮和链接上；捐款表单控件是深蓝 #145F9B。页脚黑底。
- **标题样式**：字重 400，字距加宽（约 0.1em），单词首字母大写；h2 约 30px。部分标题加了下划线（Coach Guanda He、Los Angeles Shuai Jiao Wrestling Team）。
- **按钮**：浅蓝实心方角按钮，深色粗体小号大写字（INQUIRY、SUBSCRIBE、Donate）。
- **页脚**：3 列。EXPLORE（VIDEOS / BLOG / GALLERY / GIVING，带下划线的浅蓝链接）、STAY IN THE LOOP（邮箱输入框 + SUBSCRIBE）、FOLLOW（4 个社交图标）。页脚顶部是圆角。
- **手机版**：汉堡菜单；所有多列布局变成单列；首页的照片拼贴改成堆叠排列。

## 4. 功能和外部资源
- **图片**：本站 Squarespace CDN 上共 180 张不重复图片，全部下载到仓库。
- **视频**：19 个 YouTube 嵌入，加上若干缩略图链接到 YouTube，全部保留原链接。
- **社交链接**：Facebook https://www.facebook.com/UCICW/ 、X https://x.com/ShuaiJiaoOrg 、YouTube https://www.youtube.com/@USALosAngelesShuaiJiaoWrestlin 、Instagram https://www.instagram.com/usashja/
- **联系方式**：usashjaorg@gmail.com，(626) 399-9985
- **Squarespace 专属功能（要先用占位）**：
  1. 捐款表单（/giving-page）：保留原样式，Donate 按钮先用占位，以后换成 Zeffy（免手续费）或 PayPal Giving Fund
  2. 邮件订阅（页脚）：现有网站上这个表单本身就没设置存储位置（后台提示 “needs a storage option”），也就是说目前订阅不会被保存。复刻时先放占位，以后换成 Mailchimp、Buttondown 或 Google Form
  3. 报名（/registration）：INQUIRY 按钮本来就是 mailto 链接，照原样保留，以后可以换成 Google Form
- **原网站本身的问题**（照原样保留还是顺手修，请你决定）：
  - 页脚的 GALLERY 链接指向 /GALLERY（后来确认：原网站会把它跳转到 /soth，并不是坏链接）
  - 导航拼写：“GIVINIG”“UNIVESITY”
  - 首页“Coach Guanda He”链接到 /videos
