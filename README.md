# ISMAA 网站（usashja.org 静态版）

International Shuaijiao Martial Arts Association (ISMAA) 网站的自托管静态版本，从原 Squarespace 网站 https://www.usashja.org 原样复刻而来。

- **线上预览**：https://psytzou.github.io/shuaijiaoismaa/
- **迁移报告**（差异清单、功能替换清单、对比截图）：[docs/MIGRATION_REPORT.md](docs/MIGRATION_REPORT.md)
- **原网站调查记录**：[docs/SURVEY.md](docs/SURVEY.md)

整个网站都是纯 HTML/CSS，只用了一个很小的 JS 文件，不需要构建工具，也不需要服务器程序。GitHub Pages 会直接发布 `main` 分支上的文件，推送后 1–2 分钟上线。

## 文件结构

```
index.html                 首页
about/                     /about（内容与首页相同）
registration/              REGISTRATION
giving-page/               GIVINIG（捐款页）
blog/                      博客列表
blog/<文章网址>/            每篇博客文章
blog/category/…, blog/tag/…  分类页、标签页
videos/                    VIDEOS
soth/ …, los-angeles-shuai-jiao-team/ …,
southern-california-chinese-cultural-association/ …,
university-of-california-irvine/ …   GALLERY 下的各训练点和相册页
GALLERY/                   跳转到 soth/（与原网站行为相同）
404.html                   找不到页面时显示
assets/css/site.css        全站样式（颜色、字体、版式都在这里）
assets/js/site.js          手机菜单、注册卡片轮播、相册排版、表单占位
assets/img/                全部图片（从原网站下载）
assets/video/              原来托管在 Squarespace 上的 2 段视频
tools/check_links.py       坏链接 / 缺图检查
tools/migration/           一次性迁移用的脚本（日常修改用不到）
docs/                      迁移报告、调查记录、对比截图
```

每个页面就是对应文件夹里的 `index.html`。页头（Logo、导航）和页脚在每个页面里各有一份。

## 怎么修改内容

### 最简单的方法：直接在 GitHub 网页上改
1. 打开 https://github.com/psytzou/shuaijiaoismaa ，进入要改的页面文件夹，例如 `registration/index.html`。
2. 点右上角的铅笔图标（Edit）。
3. 用 Ctrl+F 找到要改的文字，直接修改。只改标签之间的文字，`<p>`、`<a href="…">` 这类标签不要动。
4. 页面底部点 **Commit changes**。1–2 分钟后线上网站就会更新。

### 常见修改
- **改文字**：在对应页面的 `index.html` 里找到这段文字直接改。
- **换图片**：把新图片上传到 `assets/img/`（GitHub 网页上用 Add file → Upload files），再把页面里 `src="…assets/img/旧文件名"` 改成新文件名。最好用英文小写文件名，不要有空格。
- **改导航或页脚**：每个页面都有一份，要全部改一遍。在电脑上可以用 VS Code 的“在文件中替换”（Ctrl+Shift+H），一次改完所有 `index.html`。
- **改颜色或字体**：只改 `assets/css/site.css` 顶部的 `:root { … }`，例如 `--accent`（按钮和链接的浅蓝色）。
- **加 YouTube 视频**：复制一个现有的 `<div class="video-frame"><iframe src="https://www.youtube.com/embed/视频ID…"></iframe></div>`，把视频 ID 换掉。

### 发一篇新博客
1. 复制一个现有文章文件夹，例如 `blog/new-shuai-jiao-and-judo-program/`，改成新的网址名（英文小写，用连字符），例如 `blog/2027-spring-tournament/`。
2. 在新文件夹的 `index.html` 里改 `<title>`、`<h1 class="bi-title">`，以及 `<div class="bi-content">` 里的正文和图片。
3. 在 `blog/index.html` 的 `<div class="blog-grid">` 最前面复制一个 `<article class="bl-item">…</article>`，改好日期、标题、图片和链接。
4. 如果需要，调整相邻文章底部的 “上一篇 / 下一篇” 链接（`<nav class="item-pagination">`）。

### 在自己电脑上预览（可选）
```
python -m http.server 8000
```
然后浏览器打开 http://localhost:8000 。修改后可以运行坏链接检查：
```
python tools/check_links.py
```

## 以后切换到 usashja.org 域名（现在还不要做）
现在网站只在 `psytzou.github.io/shuaijiaoismaa/` 上运行。usashja.org 的域名、DNS 和 Squarespace 账号都没有改动。以后确定要切换时：
1. 在仓库 Settings → Pages → Custom domain 填 `www.usashja.org`（会自动生成 `CNAME` 文件）。
2. 在域名服务商那里把 DNS 指向 GitHub Pages（`www` 加 CNAME 记录指向 `psytzou.github.io`；根域名加 4 条 A 记录，地址见 GitHub 文档）。
3. 确认新网站正常后再取消 Squarespace。取消前先把捐款、订阅等功能换好，见迁移报告里的“功能替换清单”。

页面里的链接都是相对路径，所以换域名不需要改任何文件。
