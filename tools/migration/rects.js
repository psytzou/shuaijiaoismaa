const puppeteer = require('puppeteer-core');
const [,, url, width, sel] = process.argv;
(async () => {
  const b = await puppeteer.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: 'new' });
  const p = await b.newPage(); const w=+width;
  await p.setViewport({ width: w, height: w < 768 ? 844 : 900, isMobile: w < 768 });
  await p.goto(url, { waitUntil: 'networkidle2', timeout: 90000 });
  await p.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 500) { scrollTo(0, y); await new Promise(r => setTimeout(r, 80)); } scrollTo(0, 0); });
  await new Promise(r => setTimeout(r, 800));
  const r = await p.evaluate((sel) => [...document.querySelectorAll(sel)].map(e => { const r = e.getBoundingClientRect(); const img=e.querySelector('img'); const ir=img?img.getBoundingClientRect():null; return [e.className.split(' ').filter(c=>c.startsWith('fe-block-')||c.startsWith('fe-')).join(' ').slice(0,40), Math.round(r.left), Math.round(r.top+scrollY), Math.round(r.width), Math.round(r.height), ir?`img ${Math.round(ir.left)},${Math.round(ir.top+scrollY)} ${Math.round(ir.width)}x${Math.round(ir.height)}`:'']; }), sel);
  r.forEach(x => console.log(x.join(' ')));
  await b.close();
})();
