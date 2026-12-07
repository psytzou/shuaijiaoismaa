"""Check every local link and image in the built site. usage: python tools/check_links.py [site_dir]"""
import os, sys, re, urllib.parse
from html.parser import HTMLParser
ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
class P(HTMLParser):
    def __init__(s): super().__init__(); s.refs = []
    def handle_starttag(s, tag, a):
        a = dict(a)
        for k in ('href', 'src', 'poster', 'data-embed'):
            if a.get(k): s.refs.append((tag, k, a[k]))
bad, ext, n = [], set(), 0
for d, _, files in os.walk(ROOT):
    if any(x in d for x in ('.git', 'node_modules', 'tools', 'docs')): continue
    for f in files:
        if not f.endswith('.html'): continue
        path = os.path.join(d, f); n += 1
        p = P(); p.feed(open(path, encoding='utf-8').read())
        for tag, k, v in p.refs:
            if v.startswith(('mailto:', 'tel:', '#', 'javascript:', 'data:')): continue
            if re.match(r'^(https?:)?//', v): ext.add(v); continue
            if f == '404.html': continue  # 404 links are resolved against <base> at runtime
            u = urllib.parse.unquote(v.split('#')[0].split('?')[0])
            t = os.path.normpath(os.path.join(d, u))
            if u.endswith('/') or os.path.isdir(t): t = os.path.join(t, 'index.html')
            if not os.path.exists(t): bad.append((os.path.relpath(path, ROOT), v))
print(f'{n} pages checked, {len(bad)} broken local links/images')
for b in bad: print('  BROKEN', *b)
print(f'{len(ext)} distinct external URLs')
if '-v' in sys.argv:
    for e in sorted(ext): print('  ', e)
sys.exit(1 if bad else 0)
