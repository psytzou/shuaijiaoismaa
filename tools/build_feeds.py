"""Generate sitemap.xml, robots.txt and the blog RSS feed (blog/rss.xml) from the site's HTML.

Run after adding or changing pages:   python tools/build_feeds.py
(GitHub Actions also runs it on every push, see .github/workflows/pages.yml.)

Everything is read from the HTML itself:
- the blog posts, their order, dates and categories come from blog/index.html (the blog list);
- each post's title and body come from its own blog/<slug>/index.html.
"""
import os, re, subprocess, html, datetime, urllib.parse
from email.utils import format_datetime
from html.parser import HTMLParser

# The site's public address. Links in the sitemap and feed use it.
# It is the organization's own domain, so the files are already right once the domain points here.
SITE_URL = 'https://www.usashja.org'
# Shown as the author of every post in the feed (all current posts are by this author, as on the original site).
AUTHOR = 'he claire'

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SKIP_DIRS = {'.git', '.github', 'tools', 'docs', 'assets', 'node_modules', 'GALLERY'}


def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


def write(path, text):
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)


def page_url(rel_dir):
    """'blog/category/Competition Report' -> https://www.usashja.org/blog/category/Competition%20Report/"""
    if rel_dir in ('', '.'):
        return SITE_URL + '/'
    return SITE_URL + '/' + urllib.parse.quote(rel_dir.replace(os.sep, '/')) + '/'


def last_changed(path):
    """date of the last git commit that touched the file; today if it is not committed yet."""
    try:
        out = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', path], cwd=ROOT,
                             capture_output=True, text=True, timeout=30).stdout.strip()
        if out:
            return out
    except Exception:
        pass
    return datetime.date.today().isoformat()


# ------------------------------------------------------------------ sitemap + robots
def build_sitemap():
    urls = []
    for d, dirs, files in os.walk(ROOT):
        rel = os.path.relpath(d, ROOT)
        top = rel.split(os.sep)[0]
        if top in SKIP_DIRS:
            dirs[:] = []
            continue
        if 'index.html' in files:
            urls.append((page_url('' if rel == '.' else rel), last_changed(os.path.join(d, 'index.html'))))
    urls.sort(key=lambda u: (u[0] != SITE_URL + '/', u[0]))
    body = ''.join(f'  <url>\n    <loc>{html.escape(u)}</loc>\n    <lastmod>{m}</lastmod>\n  </url>\n' for u, m in urls)
    write(os.path.join(ROOT, 'sitemap.xml'),
          '<?xml version="1.0" encoding="UTF-8"?>\n'
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + body + '</urlset>\n')
    write(os.path.join(ROOT, 'robots.txt'), f'User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n')
    return len(urls)


# ------------------------------------------------------------------ RSS
class BlogList(HTMLParser):
    """collects the posts in blog/index.html: link, title, date, categories (in page order)."""
    def __init__(self):
        super().__init__()
        self.posts, self.cur, self.field = [], None, None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = a.get('class', '')
        if tag == 'article' and 'bl-item' in cls:
            self.cur = {'title': '', 'date': '', 'cats': [], 'href': None}
            self.posts.append(self.cur)
        elif self.cur is None:
            return
        elif 'bl-meta' in cls:
            self.field = 'date'
        elif tag == 'a' and self.field == 'date':
            self.field = 'cat'
            self.cur['cats'].append('')
        elif 'bl-title' in cls:
            self.field = 'title'
        elif tag == 'a' and self.field == 'title':
            self.cur['href'] = a.get('href')

    def handle_endtag(self, tag):
        if self.field == 'cat' and tag == 'a':
            self.field = 'date'
        elif tag in ('div', 'h1') and self.field in ('date', 'title'):
            self.field = None
        elif tag == 'article':
            self.cur, self.field = None, None

    def handle_data(self, data):
        if not self.cur or not self.field:
            return
        if self.field == 'date':
            self.cur['date'] += data
        elif self.field == 'cat':
            self.cur['cats'][-1] += data
        elif self.field == 'title':
            self.cur['title'] += data


def post_body(path, base_url):
    """the post's content block (<div class="bi-content">…) with links made absolute."""
    text = read(path)
    m = re.search(r'<div class="bi-content">(.*?)</div></article>', text, re.S)
    body = m.group(1) if m else ''
    body = re.sub(r'<div class="bi-tags">.*?</div>', '', body, flags=re.S)
    return re.sub(r'(\s(?:href|src|poster)=")([^"]+)"',
                  lambda g: g.group(1) + html.escape(urllib.parse.urljoin(base_url, html.unescape(g.group(2)))) + '"', body)


def parse_date(text):
    """'10/21/26' -> datetime (noon UTC; the blog list shows dates only)."""
    m = re.search(r'(\d{1,2})/(\d{1,2})/(\d{2,4})', text)
    if not m:
        return None
    mo, d, y = map(int, m.groups())
    return datetime.datetime(y + 2000 if y < 100 else y, mo, d, 12, 0, tzinfo=datetime.timezone.utc)


def build_rss():
    blog_dir = os.path.join(ROOT, 'blog')
    p = BlogList()
    p.feed(read(os.path.join(blog_dir, 'index.html')))
    items = []
    for post in p.posts:
        href = post['href'] or ''
        title = html.unescape(post['title']).strip().removesuffix('→').strip()
        when = parse_date(post['date'])
        external = re.match(r'^(https?:)?//', href) is not None
        link = href if external else urllib.parse.urljoin(SITE_URL + '/blog/', href)
        desc = ''
        if not external:
            local = os.path.normpath(os.path.join(blog_dir, urllib.parse.unquote(href), 'index.html'))
            if os.path.exists(local):
                desc = post_body(local, link)
        cats = ''.join(f'<category>{html.escape(c.strip())}</category>' for c in post['cats'] if c.strip())
        items.append(
            f'<item><title>{html.escape(title)}</title>{cats}<dc:creator>{html.escape(AUTHOR)}</dc:creator>'
            + (f'<pubDate>{format_datetime(when)}</pubDate>' if when else '')
            + f'<link>{html.escape(link)}</link><guid isPermaLink="true">{html.escape(link)}</guid>'
            + f'<description><![CDATA[{desc.replace("]]>", "]]&gt;")}]]></description></item>\n')
    dates = [parse_date(x['date']) for x in p.posts if parse_date(x['date'])]
    newest = format_datetime(max(dates)) if dates else ''
    write(os.path.join(blog_dir, 'rss.xml'),
          '<?xml version="1.0" encoding="UTF-8"?>\n'
          '<rss version="2.0" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:atom="http://www.w3.org/2005/Atom">\n'
          f'<channel><title>BLOG - usashja</title><link>{SITE_URL}/blog/</link>'
          f'<atom:link href="{SITE_URL}/blog/rss.xml" rel="self" type="application/rss+xml"/>'
          f'<description>International Shuaijiao Martial Arts Association blog</description><language>en-US</language>'
          f'<lastBuildDate>{newest}</lastBuildDate>\n' + ''.join(items) + '</channel></rss>\n')
    return len(items)


if __name__ == '__main__':
    n_pages = build_sitemap()
    n_posts = build_rss()
    print(f'sitemap.xml: {n_pages} pages · blog/rss.xml: {n_posts} posts · robots.txt written')
