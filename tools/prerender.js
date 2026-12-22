const { chromium } = require('/opt/node-tools/node_modules/playwright');
const fs = require('fs');
(async () => {
  const base = process.argv[2], out = process.argv[3];
  const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome', args: ['--host-resolver-rules=MAP * ^NOTFOUND, EXCLUDE 127.0.0.1'] });
  const p = await (await b.newContext({ viewport: { width: 1440, height: 900 } })).newPage();
  const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto(base + '/'); await p.waitForTimeout(800);
  const routes = await p.evaluate(() => ['', 'projects', 'contact', 'mind', 'services/all', 'files', ...FILES.map(f => 'files/' + f.id), ...Object.keys(byId), ...STRATEGIES.map(s => 'mind/' + s.id)]);
  const res = [];
  for (const l of ['en', 'ar']) for (const h of routes) {
    const url = '/' + (l === 'ar' ? 'ar' + (h ? '/' : '') : '') + h;
    await p.goto(base + url); await p.waitForTimeout(700);
    const r = await p.evaluate(() => {
      const m = (s) => { const e = document.head.querySelector(s); return e ? (e.getAttribute('content') || e.getAttribute('href')) : null; };
      return { title: document.title, lang: document.documentElement.lang, dir: document.documentElement.dir,
        desc: m('meta[name="description"]'), ogt: m('meta[property="og:title"]'), ogd: m('meta[property="og:description"]'), ogu: m('meta[property="og:url"]'), ogi: m('meta[property="og:image"]'), ogl: m('meta[property="og:locale"]'),
        can: m('link[rel="canonical"]'), en: m('link[hreflang="en"]'), ar: m('link[hreflang="ar"]'), main: document.getElementById('main').innerHTML, path: location.pathname };
    });
    r.h = h; r.l = l; r.url = url; res.push(r);
  }
  fs.writeFileSync(out, JSON.stringify(res));
  console.log('routes', res.length, 'errors', JSON.stringify(errs.slice(0, 5)));
  await b.close();
})();
