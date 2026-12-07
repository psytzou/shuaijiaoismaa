// usage: node shot.js <urls.txt> <outdir> <desktop|mobile> [baseReplace]
const puppeteer = require('puppeteer-core');
const fs = require('fs'), path = require('path');
const [,, list, outdir, mode] = process.argv;
const urls = fs.readFileSync(list, 'utf8').split(/\r?\n/).filter(Boolean);
fs.mkdirSync(outdir, { recursive: true });
const vp = mode === 'mobile'
  ? { width: 390, height: 844, deviceScaleFactor: 1, isMobile: true, hasTouch: true }
  : { width: 1440, height: 900, deviceScaleFactor: 1 };
(async () => {
  const browser = await puppeteer.launch({
    executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
    headless: 'new', args: ['--hide-scrollbars'] });
  for (const line of urls) {
    const [name, url] = line.split(' ');
    const page = await browser.newPage();
    await page.setViewport(vp);
    if (mode === 'mobile') await page.setUserAgent('Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1');
    try {
      await page.goto(url, { waitUntil: 'networkidle2', timeout: 90000 });
      await page.evaluate(() => document.querySelectorAll('img[loading=lazy]').forEach(i => i.loading = 'eager'));
      // scroll to trigger lazy images and scroll animations
      await page.evaluate(async () => {
        for (let y = 0; y < document.body.scrollHeight; y += 400) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 120)); }
        window.scrollTo(0, 0);
      });
      await page.evaluate(() => {
        document.querySelectorAll('.sqs-cookie-banner-v2, .sqs-cookie-banner-v2-wrapper, [class*="cookie-banner"]').forEach(e => e.remove());
        document.querySelectorAll('.preFade,.preSlide,.preScale,.preClip').forEach(e => { e.style.opacity = '1'; e.style.transform = 'none'; e.style.clipPath = 'none'; });
      });
      await page.evaluate(() => Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; setTimeout(r, 8000); }))));
      await new Promise(r => setTimeout(r, 1500));
      await page.screenshot({ path: path.join(outdir, `${name}.png`), fullPage: true });
      console.log('ok', name);
    } catch (e) { console.log('ERR', name, e.message); }
    await page.close();
  }
  await browser.close();
})();
