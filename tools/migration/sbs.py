# side-by-side: python sbs.py <oldDir> <newDir> <outDir> [maxH] [scale]
import sys, os
from PIL import Image, ImageDraw
old, new, out = sys.argv[1:4]
maxh = int(sys.argv[4]) if len(sys.argv) > 4 else 6000
scale = float(sys.argv[5]) if len(sys.argv) > 5 else 0.5
os.makedirs(out, exist_ok=True)
for f in sorted(os.listdir(new)):
    if not f.endswith('.png') or not os.path.exists(os.path.join(old, f)): continue
    a, b = Image.open(os.path.join(old, f)).convert('RGB'), Image.open(os.path.join(new, f)).convert('RGB')
    a = a.crop((0, 0, a.width, min(a.height, maxh))); b = b.crop((0, 0, b.width, min(b.height, maxh)))
    w, h = a.width + b.width + 30, max(a.height, b.height) + 40
    c = Image.new('RGB', (w, h), (255, 80, 80))
    c.paste(a, (0, 40)); c.paste(b, (a.width + 30, 40))
    d = ImageDraw.Draw(c); d.text((10, 10), 'OLD (Squarespace) ' + f, fill='white'); d.text((a.width + 40, 10), 'NEW (static) ' + f, fill='white')
    c = c.resize((int(c.width * scale), int(c.height * scale)))
    c.save(os.path.join(out, f.replace('.png', '.jpg')), quality=80)
    print(f, a.size, b.size)
