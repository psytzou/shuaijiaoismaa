# 迁移报告：usashja.org（Squarespace）→ 静态网站（GitHub Pages）

日期：2026-12-06
新网站：https://psytzou.github.io/shuaijiaoismaa/
原网站：https://www.usashja.org （未做任何改动：域名、DNS、Squarespace 账号都没动）

## 1. 迁移范围

| 内容 | 数量 | 说明 |
|---|---|---|
| 页面 | 46 | 首页、/about、注册、捐款、视频、博客列表、9 篇博客文章、10 个分类页、4 个标签页、4 个训练点目录页、11 个相册页、404 页、GALLERY 跳转页 |
| 图片 | 179 | 全部从原网站下载到 `assets/img/`，不再引用 Squarespace CDN。尺寸与原网站实际提供的最大尺寸相同（最长边 2500px） |
| Squarespace 自己托管的视频 | 2 | 在博客 “2025 Spring Judo Tournaments” 里。已下载为 MP4，放在 `assets/video/` |
| YouTube 嵌入 | 19 | 沿用原来的 YouTube 地址，19 个都确认可以访问 |
| 文字 | 全部 | 由原网页直接转换，没有改写。原有拼写也照样保留，例如 “GIVINIG”、“UNIVESITY”、“apprecitaion” |
| 字体 | — | 原网站用的是系统自带的 Times New Roman 和 Georgia，没有用授权字体，所以不需要替换。另外加了 Google Fonts 的 **Tinos** 作为备用字体，它和 Times New Roman 的字形尺寸兼容，在没有 Times New Roman 的安卓或 Linux 设备上显示效果一样 |

**按约定没有迁移的**：`/content`、`/donate`、`/enroll`、`/stream` 这 4 个隐藏页。它们不在导航里，内容是 Squarespace 模板占位文字（Lorem ipsum、虚构讲师等）。

**检查结果**：46 个页面，本地链接和图片 0 个失效（`python tools/check_links.py`）；外部链接全部能打开；网页里已经没有任何 squarespace 地址。

## 2. 对比截图

`docs/comparison/` 里每个页面都有一张左右对比图：左边是原网站，右边是新网站（GitHub Pages 线上版本）。
- 桌面版（1440px 宽）：[docs/comparison/desktop/](comparison/desktop/)
- 手机版（390px 宽）：[docs/comparison/mobile/](comparison/mobile/)，另有手机菜单对比图 `menu.jpg`

桌面版页面总高度对比（px，正数表示新网站更高）：

| 页面 | 原网站 | 新网站 | 差 |
|---|---|---|---|
| 首页 / about | 3429 | 3421 | −8 |
| registration | 1121 | 1132 | +11 |
| giving-page | 1810 | 1783 | −27 |
| videos | 2850 | 2849 | −1 |
| blog | 2621 | 2605 | −16 |
| 训练点目录页（4 个） | 1153–1760 | 1137–1728 | −16 至 −32 |
| 相册页（11 个） | — | — | 每页 −13 至 −40，排版相同；la-reports 为 +44（瀑布流分列略有不同） |
| 博客文章（9 篇） | — | — | −160 至 −610，主要原因是没有复刻 Squarespace 的评论框（约 370px），见下文 |

## 3. 差异清单（做不到完全一样的地方和原因）

1. **博客评论框没有复刻**：每篇文章底部 “Comments (0) / Post Comment…” 是 Squarespace 的评论系统，需要服务器，静态网站做不了，所以文章页比原来短 300–600px。目前所有文章都是 0 条评论，不会丢内容。以后需要的话可以接 Giscus 或 Disqus。
2. **滚动淡入动画**：原网站图片滚动到可见区域时会淡入，新网站直接显示，不影响内容和排版。
3. **个别页面高度差几十像素**：瀑布流相册的分列、捐款表单控件的内部间距，与 Squarespace 的脚本略有不同。
4. **捐款表单的控件样式是近似复刻**：下拉框、单选方框、按钮的样式和颜色仿照原样，但已经不是 Squarespace 的组件（见第 4 节）。
5. **博客里那两段视频的播放器**：原来是 Squarespace 播放器，现在是浏览器自带播放器（同一段视频，外观略有不同）。
6. **网址末尾多了斜杠**：例如 `/registration` 现在是 `/registration/`。GitHub Pages 会自动把不带斜杠的地址跳转过去，旧链接仍然可用。分类页 `/blog/category/Competition+Report` 现在是 `/blog/category/Competition%20Report/`（网站内部链接本来就是这种写法）。
7. **博客的 `?author=` 筛选**：原网站点作者名会按作者筛选。现在点了会显示全部文章；目前只有一位作者，所以结果一样。
8. **404 页面**：原 404 页有一个 “搜索网站” 链接（Squarespace 站内搜索），静态网站没有搜索功能，所以只保留了“返回首页”。
9. **Cookie 提示条**：原网站有 Squarespace 的 Cookie 提示条，新网站本身不设 Cookie，所以没有这个提示条。不过 YouTube 嵌入和 Google Fonts 仍然是第三方服务。
10. **`/GALLERY` 链接**：页脚的 GALLERY 在原网站会跳转到 `/soth`，新网站做了同样的跳转页。之前调查时我以为这是坏链接，实际不是。
11. **YouTube 嵌入在部分网络环境下显示“视频不可用”**：这是 YouTube 那边的地区或网络限制，原网站用的是同一批视频，行为相同。
12. **RSS 地址**：原来是 `/blog?format=rss`，现在是 `/blog/rss.xml`。静态网站无法让旧地址继续输出 RSS。网站地图 `sitemap.xml` 也是新生成的，地址都带末尾斜杠。

## 4. 功能替换清单（目前是占位，以后需要换成什么）

| 原 Squarespace 功能 | 位置 | 现在的做法 | 以后建议换成 |
|---|---|---|---|
| **捐款表单**（基金选择、金额、一次 / 每周 / 每月） | /giving-page | 外观保留。点 Donate 会打开一封发到 usashjaorg@gmail.com 的邮件，自动填好金额、频率和基金。**目前不能在线付款** | **Zeffy**（对非营利组织免手续费，支持定期捐款，自动开 501(c)(3) 收据），或 PayPal Giving Fund / Donorbox。换好后把 Donate 按钮链接到捐款页，或嵌入对方的表单 |
| **邮件订阅**（页脚 STAY IN THE LOOP） | 所有页面页脚 | 外观保留。点 SUBSCRIBE 会打开一封发到 usashjaorg@gmail.com 的“订阅请求”邮件。注意：原网站这个表单本来就没有设置存储位置，订阅其实从来没被保存过 | Mailchimp（免费档够用）、Buttondown，或者 Google Form 加 Google Sheet |
| **报名咨询**（INQUIRY 按钮） | /registration | 原来就是 mailto 邮件链接，照原样保留 | Google Form（收集姓名、年龄、想上的课），或者 Calendly 预约免费试课 |
| **博客评论** | 每篇博客文章 | 没有复刻 | Giscus（免费，用 GitHub 账号评论）或 Disqus；也可以不加 |
| **站内搜索** | 404 页面 | 没有 | 需要的话可以加 Pagefind（免费，纯静态） |
| **访问统计** | 全站 | 没有（Squarespace 后台统计不能迁移） | GoatCounter（免费，适合非营利组织）、Plausible 或 Google Analytics |
| **可视化编辑后台** | — | 在 GitHub 网页上直接改 HTML（见 README） | 以后需要不懂代码的人发博客的话，可以接 Decap CMS 或改用 Jekyll / Eleventy 模板 |
| **Squarespace 托管的视频** | 博客 “2025 Spring Judo Tournaments” | 已下载为 MP4，随网站一起发布 | 也可以上传到 YouTube 再嵌入 |

## 5. 切换域名前要做的事（建议）
1. 先把捐款换成 Zeffy 或 PayPal 等真实的在线捐款（第 4 节第一项）。这是取消 Squarespace 前唯一必须完成的功能替换。
2. 决定邮件订阅用什么服务。
3. 按 README 里“以后切换到 usashja.org 域名”一节绑定域名，确认新网站正常后再取消 Squarespace。
