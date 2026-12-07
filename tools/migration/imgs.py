import re,glob,os,json,urllib.parse,sys
pat=re.compile(r'(?:https?:)?//images\.squarespace-cdn\.com/content/v1/6702f00502530b592b4167d8/([^/"\'?&\s]+)/([^"\'?&\s<>)]+)')
found={}
for fn in glob.glob('html/*.html'):
    h=open(fn,encoding='utf-8').read().replace('&amp;','&')
    for m in pat.finditer(h):
        d,f=m.group(1),m.group(2).rstrip('/')
        found[(d,f)]=1
def local(d,f):
    name=urllib.parse.unquote(urllib.parse.unquote(f)).replace('+',' ')
    name=re.sub(r'[^A-Za-z0-9._-]+','-',name).strip('-').lower()
    if '.' not in name[-5:]: name+='.jpg'
    return f"{d[:13].lower()}-{name}"
m={f"{d}/{f}":local(d,f) for d,f in found}
json.dump(m,open('imgmap.json','w'),indent=0)
print(len(m))
