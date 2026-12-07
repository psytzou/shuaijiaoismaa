# One-time migration: converts the downloaded Squarespace pages into clean static HTML.
# usage: python -I build.py <crawl_dir> <out_dir>
import sys, os, re, json, html as H, urllib.parse
from bs4 import BeautifulSoup, NavigableString, Comment

CRAWL, OUT = sys.argv[1], sys.argv[2]
IMGMAP = json.load(open(os.path.join(CRAWL, 'imgmap.json')))
SITE_ID = '6702f00502530b592b4167d8'
IMG_RE = re.compile(r'(?:https?:)?//images\.squarespace-cdn\.com/content/v1/' + SITE_ID + r'/([^/"\'?&\s]+)/([^"\'?&\s<>)]+?)/?(?:\?[^"\'\s<>)]*)?(?=["\'\s<>)]|$)')

# ---------------------------------------------------------------- pages
PAGES = {}  # url path -> source file
for line in open(os.path.join(CRAWL, 'urls.txt'), encoding='utf-8'):
    u = line.strip()
    if not u: continue
    p = u.replace('https://www.usashja.org', '') or '/'
    f = p.strip('/').replace('/', '__') or 'home'
    PAGES[p] = f
BASE_SCRIPT = ''
SKIP = {'/content', '/donate', '/enroll', '/stream'}   # template placeholder pages (agreed not to copy)

NAV = [('REGISTRATION', '/registration'), ('GIVINIG', '/giving-page'), ('BLOG', '/blog'), ('VIDEOS', '/videos')]
GALLERY = [('SOUTHERN CALIFORNIA UNIVESITY OF HEALTH SCIENCE', '/soth'),
           ('SOUTHERN CALIFORNIA CHINESE CULTURAL ASSOCIATION', '/southern-california-chinese-cultural-association'),
           ('LOS ANGELES SHUAI JIAO TEAM', '/los-angeles-shuai-jiao-team'),
           ('UNIVERSITY OF CALIFORNIA, IRVINE', '/university-of-california-irvine')]
SOCIAL = [('Facebook', 'https://www.facebook.com/UCICW/', 'facebook'), ('X', 'https://x.com/ShuaiJiaoOrg', 'x'),
          ('YouTube', 'https://www.youtube.com/@USALosAngelesShuaiJiaoWrestlin', 'youtube'),
          ('Instagram', 'https://www.instagram.com/usashja/', 'instagram')]

def out_path(p):
    return os.path.join(OUT, 'index.html') if p == '/' else os.path.join(OUT, *urllib.parse.unquote_plus(p).strip('/').split('/'), 'index.html')

def rel(cur, target):
    """relative link from page path cur to site path target (keeps query/hash)."""
    m = re.match(r'^([^?#]*)(.*)$', target); path, tail = m.group(1), m.group(2)
    depth = 0 if cur == '/' else len(cur.strip('/').split('/'))
    pre = '../' * depth
    path = urllib.parse.unquote(path).strip('/')
    if path == '': return (pre or './') + tail
    if path.lower() == 'gallery':                     # original /GALLERY is a redirect to /soth (see GALLERY/index.html)
        return pre + 'GALLERY/' + tail
    if path.startswith('assets/'): return pre + path
    return pre + urllib.parse.quote(path) + '/' + tail

def img_local(url):
    m = IMG_RE.search(url)
    if not m: return None
    key = f"{m.group(1)}/{m.group(2)}"
    return IMGMAP.get(key) or IMGMAP.get(key.rstrip('/'))

def img_src(cur, url):
    l = img_local(url or '')
    return rel(cur, 'assets/img/' + l) if l else url

def fix_href(cur, h):
    if not h: return h
    if h.startswith('/') and not h.startswith('//'): return rel(cur, h)
    if h.startswith('https://www.usashja.org/') or h == 'https://www.usashja.org':
        return h  # absolute links inside content stay as written
    return h

KEEP_ATTR = {'href', 'src', 'alt', 'style', 'target', 'rel', 'colspan', 'rowspan', 'start', 'title'}
def clean(cur, node):
    """return cleaned inner HTML of a rich-text node."""
    node = BeautifulSoup(str(node), 'lxml').find(node.name)
    for c in node.find_all(string=lambda t: isinstance(t, Comment)): c.extract()
    for t in node.find_all(True):
        cls = [c for c in t.get('class', []) if c.startswith('sqsrte-')]
        for a in list(t.attrs):
            if a not in KEEP_ATTR: del t[a]
        if cls: t['class'] = cls
        if t.name == 'a' and t.get('href'): t['href'] = fix_href(cur, t['href'])
        if t.name == 'img':
            t['src'] = img_src(cur, t.get('src') or '')
            t['loading'] = 'lazy'
    return node.decode_contents().strip()

# ---------------------------------------------------------------- icons
ICONS = {
 'facebook': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M13.5 21v-7.6h2.6l.4-3h-3V8.5c0-.9.3-1.5 1.5-1.5h1.6V4.3c-.3 0-1.2-.1-2.3-.1-2.3 0-3.9 1.4-3.9 4v2.2H7.8v3h2.6V21h3.1z"/></svg>',
 'x': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M13.7 10.6 20.2 3h-1.5l-5.7 6.6L8.5 3H3.3l6.9 10-6.9 8h1.6l6-7 4.8 7h5.2l-7.2-10.4zm-2.1 2.5-.7-1L5.4 4.2h2.4l4.5 6.4.7 1 5.8 8.3h-2.4l-4.8-6.8z"/></svg>',
 'youtube': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21.6 7.2a2.5 2.5 0 0 0-1.8-1.8C18.2 5 12 5 12 5s-6.2 0-7.8.4A2.5 2.5 0 0 0 2.4 7.2C2 8.8 2 12 2 12s0 3.2.4 4.8a2.5 2.5 0 0 0 1.8 1.8C5.8 19 12 19 12 19s6.2 0 7.8-.4a2.5 2.5 0 0 0 1.8-1.8c.4-1.6.4-4.8.4-4.8s0-3.2-.4-4.8zM10 15V9l5.2 3L10 15z"/></svg>',
 'instagram': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 4.6c2.4 0 2.7 0 3.6.1 2.4.1 3.6 1.3 3.7 3.7.1.9.1 1.2.1 3.6s0 2.7-.1 3.6c-.1 2.4-1.3 3.6-3.7 3.7-.9.1-1.2.1-3.6.1s-2.7 0-3.6-.1c-2.4-.1-3.6-1.3-3.7-3.7-.1-.9-.1-1.2-.1-3.6s0-2.7.1-3.6c.1-2.4 1.3-3.6 3.7-3.7.9-.1 1.2-.1 3.6-.1zM12 3c-2.4 0-2.7 0-3.7.1-3.3.1-5.1 2-5.2 5.2C3 9.3 3 9.6 3 12s0 2.7.1 3.7c.1 3.3 2 5.1 5.2 5.2 1 .1 1.3.1 3.7.1s2.7 0 3.7-.1c3.3-.1 5.1-2 5.2-5.2.1-1 .1-1.3.1-3.7s0-2.7-.1-3.7c-.1-3.3-2-5.1-5.2-5.2C14.7 3 14.4 3 12 3zm0 4.4a4.6 4.6 0 1 0 0 9.2 4.6 4.6 0 0 0 0-9.2zM12 15a3 3 0 1 1 0-6 3 3 0 0 1 0 6zm4.8-8.9a1.1 1.1 0 1 0 0 2.2 1.1 1.1 0 0 0 0-2.2z"/></svg>',
}
def social_links(cls):
    return ''.join(f'<a class="{cls}" href="{u}" target="_blank" rel="noopener" aria-label="{n}">{ICONS[k]}</a>' for n, u, k in SOCIAL)

ARROW_L = '<svg viewBox="0 0 44 18" aria-hidden="true"><path d="M9.9 1 1.5 9l8.4 8M1.5 9h42" fill="none" stroke="currentColor" stroke-width="2"/></svg>'
ARROW_R = '<svg viewBox="0 0 44 18" aria-hidden="true"><path d="M34.1 1l8.4 8-8.4 8M42.5 9H.5" fill="none" stroke="currentColor" stroke-width="2"/></svg>'
CHEV_L = '<svg viewBox="0 0 9 16" aria-hidden="true"><path d="M8 1 1 8l7 7" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>'
CHEV_R = '<svg viewBox="0 0 9 16" aria-hidden="true"><path d="m1 1 7 7-7 7" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>'

# ---------------------------------------------------------------- header / footer
def header(cur):
    active = lambda p: ' active' if cur == p or cur.startswith(p + '/') else ''
    gal_active = any(cur == p or cur.startswith(p + '/') for _, p in GALLERY)
    items = ''.join(f'<li class="nav-item{active(p)}"><a href="{rel(cur, p)}">{t}</a></li>' for t, p in NAV)
    sub = ''.join(f'<li><a href="{rel(cur, p)}">{t}</a></li>' for t, p in GALLERY)
    items += (f'<li class="nav-item nav-folder{" active" if gal_active else ""}"><button type="button" class="nav-folder-toggle" aria-haspopup="true">GALLERY</button>'
              f'<ul class="nav-folder-content">{sub}</ul></li>')
    m_items = ''.join(f'<li><a href="{rel(cur, p)}">{t}</a></li>' for t, p in NAV)
    m_sub = ''.join(f'<li><a href="{rel(cur, p)}">{t}</a></li>' for t, p in GALLERY)
    logo = rel(cur, 'assets/img/' + IMGMAP['14c54dd8-aeb7-4739-98d1-5b9c9cb635a5/SHJA+LOGO-1.png'])
    return f'''<header class="site-header">
  <div class="header-inner">
    <div class="header-social">{social_links('header-icon')}</div>
    <div class="header-center">
      <a class="header-logo" href="{rel(cur, '/')}"><img src="{logo}" alt="usashja" width="1500" height="611"></a>
      <nav class="header-nav" aria-label="Main"><ul>{items}</ul></nav>
    </div>
    <button class="burger" type="button" aria-label="Open menu" aria-expanded="false"><span></span><span></span></button>
  </div>
  <div class="mobile-menu" hidden>
    <div class="mobile-menu-panel mobile-menu-root">
      <ul>{m_items}<li><button type="button" class="mobile-folder-open">GALLERY {CHEV_R}</button></li></ul>
    </div>
    <div class="mobile-menu-panel mobile-menu-folder">
      <button type="button" class="mobile-folder-back">{CHEV_L} Back</button>
      <ul>{m_sub}</ul>
    </div>
    <div class="mobile-menu-social">{social_links('mobile-icon')}</div>
  </div>
</header>'''

# ---------------------------------------------------------------- fluid engine
def parse_fe_css(style_text):
    """returns {container_class: {...}, block_class: {...}} from Squarespace fluid-engine <style> text."""
    info = {}
    # strip nested @media(max-width) blocks inside block rules (empty in practice)
    t = re.sub(r'@media \(max-width: 767px\) \{\s*\}', '', style_text)
    # container
    for m in re.finditer(r'\.(fe-[0-9a-f]{24})\s*\{([^}]*)\}', t):
        body = m.group(2)
        c = info.setdefault(m.group(1), {})
        rows = re.search(r'grid-template-rows: repeat\((\d+),minmax\(([^,]+), auto\)\)', body)
        if 'repeat(24' in body:
            c['d_rows'] = int(rows.group(1)) if rows else c.get('d_rows')
            f = re.search(r'--row-height-scaling-factor: ([\d.]+)', body)
            if f: c['factor'] = f.group(1)
        elif rows:
            c['m_rows'] = int(rows.group(1)); c['m_rowh'] = rows.group(2)
        for g in ('row-gap', 'column-gap'):
            gm = re.search(g + r': ([\d.]+px)', body)
            if gm: c[('d_' if 'repeat(24' in body else 'm_') + g] = gm.group(1)
        gutter = re.search(r'--grid-gutter: calc\(var\(--sqs-(?:mobile-)?site-gutter, [\d.]+vw\) - ([\d.]+px)\)', body)
        if gutter: c[('d_' if 'repeat(24' in body else 'm_') + 'gutter_sub'] = gutter.group(1)
    # blocks: mobile rule then desktop rule inside @media(min-width)
    parts = re.split(r'@media \(min-width: 768px\) \{', t)
    def blocks(txt, key):
        for m in re.finditer(r'\.(fe-block-[\w-]+)\s*\{\s*grid-area: ([\d/ -]+);\s*z-index: (\d+);', txt):
            b = info.setdefault(m.group(1), {}); b[key + 'area'] = m.group(2).strip(); b[key + 'z'] = m.group(3)
        for m in re.finditer(r'\.(fe-block-[\w-]+) \.sqs-block \{\s*justify-content: ([\w-]+);', txt):
            info.setdefault(m.group(1), {})[key + 'justify'] = m.group(2)
        for m in re.finditer(r'\.(fe-block-[\w-]+) \.sqs-block-alignment-wrapper \{\s*align-items: ([\w-]+);', txt):
            info.setdefault(m.group(1), {})[key + 'align'] = m.group(2)
    # every block's mobile rule sits before its own "@media (min-width" chunk; desktop inside it
    blocks(parts[0], 'm_')
    for p in parts[1:]:
        # desktop rule is at the start of the chunk (until the closing of the media block)
        depth, end = 1, 0
        for i, ch in enumerate(p):
            if ch == '{': depth += 1
            elif ch == '}':
                depth -= 1
                if depth == 0: end = i; break
        blocks(p[:end], 'd_')
        blocks(p[end:], 'm_')
    return info

def fe_styles(fe_id, c, blocks):
    css = [f'.{fe_id}{{--m-rows:{c.get("m_rows", 1)};--d-rows:{c.get("d_rows", 1)};--row-factor:{c.get("factor", "0.0215")};'
           f'--m-row-gap:{c.get("m_row-gap", "0px")};--m-col-gap:{c.get("m_column-gap", "0px")};'
           f'--d-row-gap:{c.get("d_row-gap", c.get("m_row-gap", "0px"))};--d-col-gap:{c.get("d_column-gap", c.get("m_column-gap", "0px"))};'
           f'--m-gutter-sub:{c.get("m_gutter_sub", "0px")};--d-gutter-sub:{c.get("d_gutter_sub", "0px")}}}']
    mob, desk = [], []
    for bid, b in blocks:
        if 'm_area' in b:
            mob.append(f'.{bid}{{grid-area:{b["m_area"]};z-index:{b["m_z"]}}}')
            if b.get('m_justify'): mob.append(f'.{bid}>.blk{{justify-content:{b["m_justify"]}}}')
            if b.get('m_align'): mob.append(f'.{bid}>.blk{{align-items:{b["m_align"]}}}')
        if 'd_area' in b:
            desk.append(f'.{bid}{{grid-area:{b["d_area"]};z-index:{b["d_z"]}}}')
            desk.append(f'.{bid}>.blk{{justify-content:{b.get("d_justify", "flex-start")};align-items:{b.get("d_align", "stretch")}}}')
    return '\n'.join(css + mob) + '\n@media (min-width:768px){' + '\n'.join(desk) + '}'

def block_html(cur, blk):
    cls = blk.get('class', [])
    if 'html-block' in cls:
        content = blk.select_one('.sqs-html-content')
        bg = ' has-bg' if 'sqs-background-enabled' in cls else ''
        return f'<div class="blk text-blk{bg}"><div class="rte">{clean(cur, content) if content else ""}</div></div>'
    if 'image-block' in cls:
        img = blk.find('img')
        if not img: return ''
        src = img_src(cur, img.get('data-src') or img.get('src'))
        fit = 'fit' if blk.select_one('.content-fit') else 'fill'
        a = blk.find('a', href=True)
        alt = H.escape(img.get('alt', ''), quote=True)
        inner = f'<img src="{src}" alt="{alt}" loading="lazy">'
        if a: inner = f'<a href="{fix_href(cur, a["href"])}">{inner}</a>'
        card = blk.select_one('figcaption.image-card-wrapper .image-card')
        if card and card.get_text(strip=True):
            pos = 'right' if blk.select_one('.image-position-right') else 'left'
            parts = ''.join(f'<div class="{c}">{clean(cur, x)}</div>' for c, x in
                            (('card-title', card.select_one('.image-title')), ('card-subtitle', card.select_one('.image-subtitle')), ('card-desc', card.select_one('.image-description'))) if x)
            return f'<div class="blk img-card img-card-{pos}"><div class="card-img">{inner}</div><div class="card-text rte">{parts}</div></div>'
        cap = blk.select_one('.image-caption, figcaption')
        capt = f'<div class="img-caption rte">{clean(cur, cap)}</div>' if cap and cap.get_text(strip=True) else ''
        return f'<div class="blk img-blk img-{fit}">{inner}{capt}</div>'
    if 'video-block' in cls or 'embed-block' in cls:
        return '<div class="blk video-blk">' + video_inner(cur, blk) + '</div>'
    if 'accordion-block' in cls:
        items = []
        for li in blk.select('li.accordion-item'):
            title = li.select_one('.accordion-item__title').get_text(strip=True)
            desc = li.select_one('.accordion-item__description')
            items.append(f'<details class="acc-item"><summary><span class="acc-title">{H.escape(title)}</span><span class="acc-icon" aria-hidden="true"></span></summary>'
                         f'<div class="acc-body rte">{clean(cur, desc) if desc else ""}</div></details>')
        return '<div class="blk acc-blk"><div class="acc">' + ''.join(items) + '</div></div>'
    if blk.select_one('.donation-form'):
        return '<div class="blk donation-blk">' + donation_form(blk) + '</div>'
    if 'newsletter-block' in cls or blk.select_one('.newsletter-form'):
        return '<div class="blk newsletter-blk">' + newsletter(blk) + '</div>'
    if 'socialaccountlinks-v2-block' in cls or blk.select_one('.sqs-svg-icon--list'):
        return f'<div class="blk social-blk"><div class="social-row">{social_links("social-icon")}</div></div>'
    if 'button-block' in cls:
        a = blk.find('a')
        return f'<div class="blk btn-blk"><a class="btn" href="{fix_href(cur, a.get("href", "#"))}">{H.escape(a.get_text(strip=True))}</a></div>' if a else ''
    if 'horizontalrule-block' in cls:
        return '<div class="blk hr-blk"><hr></div>'
    if 'spacer-block' in cls:
        return '<div class="blk"></div>'
    if 'gallery-block' in cls:
        return '<div class="blk">' + gallery_block(cur, blk) + '</div>'
    print('  !! unknown block', cls)
    return ''

def video_inner(cur, blk):
    w = blk.select_one('.sqs-video-wrapper') or blk.select_one('[data-html]')
    cap = blk.select_one('.video-caption')
    capt = f'<div class="video-caption rte">{clean(cur, cap)}</div>' if cap and cap.get_text(strip=True) else ''
    if w and w.get('data-html'):
        m = re.search(r'src="([^"]+)"', w['data-html'])
        src = H.unescape(m.group(1)) if m else ''
        if 'embedly' in src:   # unwrap embedly wrapper -> plain YouTube embed
            q = urllib.parse.parse_qs(urllib.parse.urlparse(src).query)
            src = q.get('src', [src])[0]
        if src.startswith('//'): src = 'https:' + src
        title = H.escape(cap.get_text(' ', strip=True) if cap else 'YouTube video', quote=True)
        thumb = blk.select_one('img')
        if thumb and img_local(thumb.get('data-src') or thumb.get('src') or ''):
            dims = (thumb.get('data-image-dimensions') or '').split('x')
            ar = f'{dims[0]}/{dims[1]}' if len(dims) == 2 else '16/9'
            sep = '&' if '?' in src else '?'
            return (f'<div class="video-thumb" style="aspect-ratio:{ar}" data-embed="{H.escape(src + sep + "autoplay=1", quote=True)}" data-title="{title}">'
                    f'<img src="{img_src(cur, thumb.get("data-src") or thumb.get("src"))}" alt="" loading="lazy">'
                    f'<button type="button" class="video-play" aria-label="Play video"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg></button></div>{capt}')
        return (f'<div class="video-frame"><iframe src="{src}" title="{title}" loading="lazy" frameborder="0" '
                f'allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" '
                f'referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div>{capt}')
    nv = blk.select_one('[data-config-video]')
    if nv:
        cfg = json.loads(H.unescape(nv['data-config-video']))
        vid = re.search(r'/([0-9a-f-]{36})/', cfg['alexandriaUrl']).group(1)
        pl = blk.select_one('.native-video-player')
        m2 = re.search(r'aspect-ratio:\s*([\d./ ]+)', pl.get('style', '') if pl else '')
        ar = m2.group(1).strip() if m2 else '16/9'
        return (f'<div class="native-video" style="aspect-ratio:{ar}"><video controls playsinline preload="metadata" '
                f'poster="{rel(cur, "assets/video/" + vid + ".jpg")}" src="{rel(cur, "assets/video/" + vid + ".mp4")}"></video></div>{capt}')
    return capt

def donation_form(blk):
    sel = blk.select('select')
    funds = ''.join(f'<option>{H.escape(o.get_text(strip=True))}</option>' for o in sel[0].find_all('option')) if sel else ''
    rec = ''.join(f'<option>{H.escape(o.get_text(strip=True))}</option>' for o in sel[1].find_all('option')) if len(sel) > 1 else ''
    opts = []
    for i, lab in enumerate([l for l in blk.select('.radio-label') if l.get_text(strip=True)]):
        t = lab.get_text(strip=True)
        val = 'custom' if 'Custom' in t else t.replace('$', '')
        opts.append(f'<label class="don-opt"><input type="radio" name="amount" value="{val}"{" checked" if i == 0 else ""}><span class="don-mark"></span><span>{H.escape(t)}</span></label>')
    first = blk.select_one('.radio-label').get_text(strip=True)
    note = blk.select_one('.sqs-donation-block-disclaimer-text')
    note = f'<p class="don-note">{H.escape(note.get_text(strip=True))}</p>' if note else ''
    return f'''<form class="donation-form" data-placeholder="donation">
  <div class="don-select"><select name="fund" aria-label="Fund">{funds}</select></div>
  <div class="don-amounts">{''.join(opts)}</div>
  <div class="don-custom" hidden><label>Please enter an amount</label><div class="don-custom-input"><span>$</span><input type="number" min="1" step="0.01" name="custom"></div></div>
  <div class="don-select"><select name="frequency" aria-label="Frequency">{rec}</select></div>
  <div class="don-total"><strong>Total</strong><strong class="don-total-val">{H.escape(first)}</strong></div>
  <div class="don-submit"><button type="submit" class="btn btn-donate">Donate</button></div>
  {note}
</form>'''

def newsletter(blk):
    title = blk.select_one('.newsletter-form-header-title')
    t = f'<h2>{H.escape(title.get_text(strip=True))}</h2>' if title else ''
    btn = blk.select_one('.newsletter-form-button-label, .newsletter-form-button')
    btxt = btn.get_text(strip=True) if btn else 'SUBSCRIBE'
    return (f'<div class="newsletter">{t}<form class="newsletter-form" data-placeholder="newsletter">'
            f'<input type="email" name="email" placeholder="Email Address" aria-label="Email Address" required>'
            f'<button type="submit" class="btn">{H.escape(btxt)}</button></form>'
            f'<p class="newsletter-thanks" hidden>Thank you!</p></div>')

def section_attrs(sec):
    cls = sec.get('class', [])
    theme = next((c for c in cls if c in ('black', 'white', 'light', 'dark', 'bright', 'white-bold', 'light-bold', 'dark-bold', 'black-bold', 'bright-inverse')), '')
    height = next((c for c in cls if c.startswith('section-height--')), '')
    valign = next((c for c in cls if c.startswith('vertical-alignment--')), '')
    st = []
    if sec.get('style'): st.append(re.sub(r'(^|;\s*)min-height:', r'--min-h:', sec['style'].strip()))
    cw = sec.select_one('.content-wrapper')
    pad = (cw.get('style') or '').strip() if cw else ''
    pt = re.search(r'padding-top: calc\(([\d.]+)vmax / 10\)', pad)
    pb = re.search(r'padding-bottom: calc\(([\d.]+)vmax / 10\)', pad)
    if pt: st.append(f'--pad-top:calc({pt.group(1)}vmax / 10)')
    if pb: st.append(f'--pad-bottom:calc({pb.group(1)}vmax / 10)')
    return theme, height, valign, '; '.join(x.rstrip(';') for x in st if x)

def section_bg(cur, sec):
    bg = sec.select_one('.section-background img')
    if not bg: return ''
    ov = sec.select_one('.section-background-overlay')
    op = re.search(r'opacity: ([\d.]+)', (ov.get('style') or '')) if ov else None
    fp = bg.get('data-image-focal-point') or '0.5,0.5'
    try: fx, fy = [float(x) * 100 for x in fp.split(',')]
    except Exception: fx, fy = 50, 50
    o = f'<div class="section-overlay" style="opacity:{op.group(1)}"></div>' if op and float(op.group(1)) > 0 else ''
    return f'<div class="section-bg"><img src="{img_src(cur, bg.get("data-src") or bg.get("src"))}" alt="" style="object-position:{fx:.1f}% {fy:.1f}%">{o}</div>'

def fe_section(cur, sec, fe_css, first=False):
    theme, height, valign, style = section_attrs(sec)
    fe = sec.select_one('.fluid-engine')
    fe_id = next(c for c in fe['class'] if re.match(r'fe-[0-9a-f]{24}$', c))
    blocks, body = [], []
    for b in fe.select(':scope > .fe-block'):
        bid = next(c for c in b['class'] if c.startswith('fe-block-'))
        blk = b.select_one('.sqs-block')
        blocks.append((bid, fe_css.get(bid, {})))
        body.append(f'<div class="fe-block {bid}">{block_html(cur, blk) if blk else ""}</div>')
    divider = '<div class="section-divider" aria-hidden="true"></div>' if 'has-section-divider' in sec.get('class', []) else ''
    styles = fe_styles(fe_id, fe_css.get(fe_id, {}), blocks)
    return (f'<style>{styles}</style>\n<section class="page-section fe-section {theme} {height} {valign}{" has-divider" if divider else ""}{" first-section" if first else ""}"' + (f' style="{style}"' if style else '') + '>'
            + section_bg(cur, sec) + f'<div class="content-wrapper"><div class="fe {fe_id}">' + '\n'.join(body) + '</div></div>' + divider + '</section>')

# ---------------------------------------------------------------- other section types
def user_items_section(cur, sec):
    theme, height, valign, style = section_attrs(sec)
    title = sec.select_one('.list-section-title')
    items = []
    for li in sec.select('li.list-item'):
        img = li.find('img')
        t = li.select_one('.list-item-content__title')
        d = li.select_one('.list-item-content__description')
        a = li.select_one('a.list-item-content__button')
        items.append('<li class="ul-item">' +
            (f'<div class="ul-media"><img src="{img_src(cur, img.get("data-src") or img.get("src"))}" alt="{H.escape(img.get("alt", ""), quote=True)}" loading="lazy"></div>' if img else '') +
            (f'<h2 class="ul-title">{H.escape(t.get_text(strip=True))}</h2>' if t else '') +
            (f'<div class="ul-desc rte">{clean(cur, d)}</div>' if d else '') +
            (f'<div class="ul-btn"><a class="btn btn-small" href="{fix_href(cur, a["href"])}">{H.escape(a.get_text(strip=True))}</a></div>' if a else '') +
            '</li>')
    head = f'<div class="ul-head rte">{clean(cur, title)}</div>' if title and title.get_text(strip=True) else ''
    return (f'<section class="page-section ul-section {theme}"' + (f' style="{style}"' if style else '') + '><div class="content-wrapper">' + head +
            '<div class="ul-carousel"><ul class="ul-list">' + ''.join(items) + '</ul>'
            f'<div class="ul-arrows"><button type="button" class="ul-prev" aria-label="Previous">{ARROW_L}</button><button type="button" class="ul-next" aria-label="Next">{ARROW_R}</button></div></div></div></section>')

def gallery_section(cur, sec):
    g = sec.select_one('[data-props]')
    props = json.loads(H.unescape(g['data-props'])) if g else {}
    masonry = bool(sec.select_one('.gallery-masonry'))
    cols = props.get('numColumns') or props.get('columns') or (g.get('data-columns') if g else 1) or 1
    gutter = props.get('gutter', 20)
    ar = {'four-three': '4/3', 'widescreen': '16/9', 'square': '1/1', 'three-two': '3/2', 'three-four': '3/4', 'two-three': '2/3', 'nine-sixteen': '9/16'}.get(props.get('aspectRatio', ''), 'auto')
    figs = []
    for f in sec.select('figure'):
        img = f.find('img')
        if not img: continue
        a = f.find('a', href=True)
        el = f'<img src="{img_src(cur, img.get("data-src") or img.get("src"))}" alt="{H.escape(img.get("alt", ""), quote=True)}" loading="lazy">'
        if a and not a['href'].startswith('#'): el = f'<a href="{fix_href(cur, a["href"])}" target="_blank" rel="noopener">{el}</a>'
        figs.append(f'<figure>{el}</figure>')
    kind = 'masonry' if masonry else 'grid'
    return (f'<section class="page-section gallery-section"><div class="content-wrapper">'
            f'<div class="gallery gallery-{kind}" style="--cols:{cols};--gutter:{gutter};--ar:{ar}">' + ''.join(figs) + '</div></div></section>')

def gallery_block(cur, blk):
    imgs, seen = [], set()
    for i in blk.select('img'):
        if i.find_parent('noscript'): continue
        k = img_local(i.get('data-src') or i.get('src') or '')
        if k in seen: continue
        seen.add(k); imgs.append(i)
    cont = blk.select_one('.sqs-gallery-container')
    ccls = ' '.join(cont.get('class', [])) if cont else ''
    m = re.search(r'sqs-gallery-thumbnails-per-row-(\d+)', ccls)
    per = int(m.group(1)) if m else 4
    ar = '2/3' if 'standard-vertical' in ccls else ('1/1' if 'square' in ccls else ('16/9' if 'widescreen' in ccls else '4/3'))
    gp = cont.get('data-props') if cont else None
    figs = ''.join(f'<figure><img src="{img_src(cur, i.get("data-src") or i.get("src"))}" alt="{H.escape(i.get("alt", ""), quote=True)}" loading="lazy"></figure>' for i in imgs)
    return f'<div class="gallery-block" style="--per-row:{per};--ar:{ar}">{figs}</div>'

def pagination(cur, sec):
    if not sec: return ''
    out = []
    for a in sec.select('a.item-pagination-link'):
        prev = 'prev' in ' '.join(a['class'])
        t = a.select_one('.item-pagination-title').get_text(strip=True)
        icon = f'<span class="pag-icon">{CHEV_L if prev else CHEV_R}</span>'
        inner = f'{icon}<span class="pag-title">{H.escape(t)}</span>' if prev else f'<span class="pag-title">{H.escape(t)}</span>{icon}'
        out.append(f'<a class="pag-link pag-{"prev" if prev else "next"}" href="{fix_href(cur, a["href"])}"><span class="visually-hidden">{"Previous" if prev else "Next"}</span>{inner}</a>')
    return '<nav class="item-pagination">' + ''.join(out) + '</nav>'

def portfolio_section(cur, sec):
    g = sec.select_one('.portfolio-grid-basic')
    st = g.get('style', '')
    items = []
    for a in g.select('a.grid-item'):
        img = a.find('img')
        t = a.select_one('.portfolio-title').get_text(strip=True)
        items.append(f'<a class="pf-item" href="{fix_href(cur, a["href"])}"><div class="pf-img"><img src="{img_src(cur, img.get("data-src") or img.get("src"))}" alt="{H.escape(img.get("alt", ""), quote=True)}" loading="lazy"></div><h3 class="pf-title">{H.escape(t)}</h3></a>')
    return f'<section class="page-section portfolio-section"><div class="content-wrapper"><div class="portfolio-grid" style="{" ".join(st.split())}">' + ''.join(items) + '</div></div></section>'

def blog_list_section(cur, sec):
    items = []
    for art in sec.select('article.blog-basic-grid--container'):
        a = art.select_one('a.image-wrapper')
        img = art.select_one('img')
        title = art.select_one('.blog-title a')
        href = fix_href(cur, title['href'])
        ext = not title['href'].startswith('/')
        tgt = ' target="_blank" rel="noopener"' if ext else ''
        date = art.select_one('.blog-meta-primary .blog-date') or art.select_one('.blog-date')
        cats = art.select('.blog-meta-primary .blog-categories')
        meta = H.escape(date.get_text(strip=True)) if date else ''
        if cats: meta += '<span class="meta-delim"></span>' + ', '.join(f'<a href="{fix_href(cur, c["href"])}">{H.escape(c.get_text(strip=True))}</a>' for c in cats)
        arrow = ' →' if ext else ''
        im = f'<a class="bl-img" href="{href}"{tgt}><img src="{img_src(cur, img.get("data-src") or img.get("src"))}" alt="" loading="lazy"></a>' if img else ''
        items.append(f'<article class="bl-item">{im}<div class="bl-text"><div class="bl-meta">{meta}</div>'
                     f'<h1 class="bl-title"><a href="{href}"{tgt}>{H.escape(title.get_text(strip=True))}{arrow}</a></h1></div></article>')
    return '<section class="page-section blog-list-section light"><div class="content-wrapper"><div class="blog-grid">' + ''.join(items) + '</div></div></section>'

def sqs_layout(cur, layout):
    """classic 12-column block layout used inside blog posts."""
    def render(el):
        out = []
        for ch in el.find_all(recursive=False):
            c = ch.get('class', [])
            if 'row' in c:
                out.append('<div class="row">' + render(ch) + '</div>')
            elif 'col' in c:
                span = next((int(x.split('-')[1]) for x in c if re.match(r'span-\d+$', x)), 12)
                out.append(f'<div class="col" style="--span:{span}">' + render(ch) + '</div>')
            elif 'sqs-block' in c:
                out.append(block_html(cur, ch))
        return ''.join(out)
    return '<div class="sqs-layout">' + render(layout) + '</div>'

def blog_item_section(cur, sec):
    art = sec.select_one('article.entry')
    title = art.select_one('.entry-title').get_text(strip=True)
    cats = art.select('.blog-item-top-wrapper .blog-meta-item--categories a, .blog-item-top-wrapper .blog-categories')
    cat_html = ''.join(f'<a href="{fix_href(cur, c["href"])}">{H.escape(c.get_text(strip=True))}</a>' for c in cats)
    layout = art.select_one('.blog-item-content .sqs-layout')
    body = sqs_layout(cur, layout) if layout else ''
    tags = art.select('.blog-meta-item--tags a')
    tag_html = ('<div class="bi-tags">' + ', '.join(f'<a href="{fix_href(cur, t["href"])}">{H.escape(t.get_text(strip=True))}</a>' for t in tags) + '</div>') if tags else ''
    pag = pagination(cur, sec.select_one('.item-pagination'))
    return (f'<section class="page-section blog-item-section light"><div class="content-wrapper"><article class="blog-item">'
            f'<header class="bi-top"><h1 class="bi-title">{H.escape(title)}</h1>' + (f'<div class="bi-meta">{cat_html}</div>' if cat_html else '') +
            f'</header><div class="bi-content">{body}{tag_html}</div></article>{pag}</div></section>')

# ---------------------------------------------------------------- footer
FOOTER_HTML = None
def footer(cur, soup, fe_css):
    f = soup.find('footer')
    secs = f.select('section.page-section')
    return '<footer class="site-footer">' + ''.join(fe_section(cur, s, fe_css) for s in secs) + '</footer>'

# ---------------------------------------------------------------- page
def page(cur, src, special=None):
    soup = BeautifulSoup(open(os.path.join(CRAWL, 'html', src + '.html'), encoding='utf-8').read(), 'lxml')
    fe_css = parse_fe_css('\n'.join(t.get_text() for t in soup.find_all('style')))
    title = soup.title.get_text(strip=True)
    desc = soup.find('meta', attrs={'name': 'description'})
    desc = desc['content'] if desc and desc.get('content') else ''
    main = soup.find('main')
    parts = []
    if special == '404':
        parts.append('<section class="page-section light notfound"><div class="content-wrapper"><div class="rte notfound-text">'
            "<p>We couldn't find the page you were looking for. This is either because:</p>"
            '<ul><li><p>There is an error in the URL entered into your web browser. Please check the URL and try again.</p></li>'
            '<li><p>The page you are looking for has been moved or deleted.</p></li></ul>'
            f'<p>You can return to our homepage by <a href="{rel(cur, "/")}">clicking here</a>.</p></div></div></section>')
        main = BeautifulSoup('<main></main>', 'lxml').main
    first = True
    for sec in main.select('section.page-section, section.item-pagination'):
        if sec.find_parent('section', class_='page-section'): continue
        c = sec.get('class', [])
        if 'item-pagination' in c:
            if not sec.find_parent(class_='blog-item-wrapper'): parts.append(pagination(cur, sec))
        elif sec.select_one('.fluid-engine'): parts.append(fe_section(cur, sec, fe_css, first))
        elif 'user-items-list-section' in c: parts.append(user_items_section(cur, sec))
        elif 'gallery-section' in c: parts.append(gallery_section(cur, sec))
        elif sec.select_one('.portfolio-grid-basic'): parts.append(portfolio_section(cur, sec))
        elif sec.select_one('.blog-item-wrapper'): parts.append(blog_item_section(cur, sec))
        elif sec.select_one('.blog-basic-grid'): parts.append(blog_list_section(cur, sec))
        elif sec.select_one('.blog-list') or 'light' in c:
            parts.append('<section class="page-section blog-list-section light"><div class="content-wrapper"><div class="blog-grid"></div></div></section>')
        else:
            print('  !! unknown section', c)
        first = False
    css = rel(cur, 'assets/css/site.css'); js = rel(cur, 'assets/js/site.js')
    fav = rel(cur, 'assets/img/' + IMGMAP['809a2593-b384-4cfb-8b5f-5164e0826854/favicon.ico'])
    doc = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{BASE_SCRIPT if special == '404' else ''}<title>{H.escape(title)}</title>
<meta name="description" content="{H.escape(desc, quote=True)}">
<link rel="icon" href="{fav}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Tinos:ital,wght@0,400;0,700;1,400;1,700&display=swap">
<link rel="alternate" type="application/rss+xml" title="BLOG - usashja" href="{rel(cur, 'blog/rss.xml') if special != '404' else 'blog/rss.xml'}">
<link rel="stylesheet" href="{css}">
</head>
<body>
{header(cur)}
<main>
{chr(10).join(parts)}
</main>
{footer(cur, soup, fe_css)}
<script src="{js}" defer></script>
</body>
</html>
'''
    p = os.path.join(OUT, '404.html') if special == '404' else out_path(cur)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8', newline='\n').write(doc)
    return p

for path, src in PAGES.items():
    if path in SKIP: continue
    print(path)
    page(path, src)
page('/', 'home')
# 404 page: links are resolved from the site root via <base> (works on *.github.io/<repo>/ and on a custom domain)
BASE_SCRIPT = ('<script>(function(){var p=location.pathname.split("/");var repo=location.hostname.endsWith("github.io")&&p[1]?"/"+p[1]+"/":"/";'
               "document.write('<base href=\"'+repo+'\">');})();</script>\n")
page('/', '_404', special='404')
# /GALLERY on the original site redirects to /soth
os.makedirs(os.path.join(OUT, 'GALLERY'), exist_ok=True)
open(os.path.join(OUT, 'GALLERY', 'index.html'), 'w', encoding='utf-8', newline='\n').write(
    '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>usashja</title>'
    '<meta http-equiv="refresh" content="0; url=../soth/"><link rel="canonical" href="../soth/"></head>'
    '<body><p><a href="../soth/">Continue to the gallery</a></p></body></html>\n')
