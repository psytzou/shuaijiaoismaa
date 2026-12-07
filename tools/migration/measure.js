// usage: node measure.js <url> <width> <selectors json array> [vars json array]
const puppeteer = require('puppeteer-core');
const [,, url, width, selsJson, varsJson] = process.argv;
(async () => {
  const b = await puppeteer.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: 'new' });
  const p = await b.newPage();
  const w = +width;
  await p.setViewport({ width: w, height: w < 768 ? 844 : 900, isMobile: w < 768, hasTouch: w < 768 });
  await p.goto(url, { waitUntil: 'networkidle2', timeout: 60000 });
  await p.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 500) { scrollTo(0, y); await new Promise(r => setTimeout(r, 80)); } scrollTo(0, 0); });
  await new Promise(r => setTimeout(r, 1000));
  const out = await p.evaluate((sels, vars) => {
    const root = getComputedStyle(document.documentElement);
    const v = {}; (vars || []).forEach(k => v[k] = root.getPropertyValue(k).trim());
    const props = ['fontSize','lineHeight','letterSpacing','fontFamily','fontWeight','fontStyle','textTransform','textAlign','color','backgroundColor','padding','margin','borderRadius','border','textDecorationLine','gap','gridTemplateColumns','display','objectFit','aspectRatio'];
    const res = sels.map(s => {
      const els = [...document.querySelectorAll(s)];
      if (!els.length) return { s, n: 0 };
      const e = els[0], r = e.getBoundingClientRect(), c = getComputedStyle(e);
      const o = { s, n: els.length, x: Math.round(r.left), y: Math.round(r.top + scrollY), w: Math.round(r.width), h: Math.round(r.height) };
      props.forEach(k => o[k] = c[k]);
      return o;
    });
    return { vars: v, res, docH: document.documentElement.scrollHeight };
  }, JSON.parse(selsJson), JSON.parse(varsJson || '[]'));
  console.log(JSON.stringify(out, (k, val) => (val === 'normal' || val === 'none' || val === '0px' || val === 'rgba(0, 0, 0, 0)') ? undefined : val));
  await b.close();
})();
