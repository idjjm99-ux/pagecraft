// v12.63.0 시험(노드 Playwright): node tests/t_v63.js <PageCraft_v12.63.0_Lite.html>
// 정리: 겹친 CSS 규칙·덧씌운 함수 합침(동작 그대로)
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
let pass = 0, fail = 0;
const ok = (c, m, x = '') => { c ? pass++ : fail++; console.log((c ? 'PASS ' : 'FAIL ') + m + ' ' + (x || '')); };
const file = path.resolve(process.argv[2]);
async function open(f, vp = { width: 1500, height: 950 }) {
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: vp, acceptDownloads: true });
  await ctx.grantPermissions(['clipboard-read', 'clipboard-write']);
  const p = await ctx.newPage(); p.errs = []; p.on('pageerror', e => p.errs.push(e.message)); p.on('dialog', d => d.accept());
  await p.goto('file://' + f); await p.waitForTimeout(1500);
  if (await p.locator('#presentation').isVisible()) { await p.locator('#presentation button', { hasText: '편집' }).first().click(); await p.waitForTimeout(1200); }
  await p.addStyleTag({ content: '.rv-guide{display:none!important;pointer-events:none!important}' });
  await p.keyboard.press('Escape'); await p.waitForTimeout(300);
  return { b, ctx, p };
}
// 버전: 파일 이름의 버전(없으면 앱 자신)과 BUILD_VERSION·서명이 같은지
const pcVer = async (p, file) => { const bv = await p.evaluate(() => Revival.buildVersion()), v = (path.basename(file).match(/v(\d+\.\d+\.\d+)/) || [])[1] || (bv.match(/v(\d+\.\d+\.\d+)/) || [])[1], sig = await p.locator('#rv-app-signature').textContent(); return { v, bv, sig, okV: bv.startsWith('PageCraft v' + v), okSig: sig.includes('v' + v) }; };

const more = async p => { if (!(await p.isVisible('#quickBar [data-action=unifiedGradient]'))) { await p.click('#quickBar [data-qb-more]'); await p.waitForTimeout(250); } };
const pick = (p, a, z) => p.evaluate(([a, z]) => { const c = document.querySelector(`#stageViewport [data-object-id="${Revival.getState().editing}"] .rv-text-content`); c.focus(); const w = document.createTreeWalker(c, NodeFilter.SHOW_TEXT), r = document.createRange(); let n, k = 0, s = 0;
  while ((n = w.nextNode())) { const L = n.nodeValue.length; if (!s && a <= k + L) { r.setStart(n, a - k); s = 1; } if (z <= k + L) { r.setEnd(n, z - k); break; } k += L; } const g = getSelection(); g.removeAllRanges(); g.addRange(r); }, [a, z]);
const swatch = (p, c) => p.click(`#quickBar [data-action=textSwatch][data-color="${c}"]`);
const objOf = (p, id) => p.evaluate(id => Revival.getCurrentPage().objects.find(o => o.id === id), id);
async function box(p, text) { await p.evaluate(() => Revival.makeObject('text')); await p.waitForTimeout(400); const id = await p.evaluate(() => Revival.getState().editing);
  await p.keyboard.press('Control+a'); await p.keyboard.type(text); await p.waitForTimeout(150); await more(p); return id; }
const finish = async p => { await p.keyboard.press('Escape'); await p.waitForTimeout(400); await p.evaluate(() => Revival.selectOne(null)); await p.waitForTimeout(150); };
(async () => {
  const { b, p } = await open(file);
  { const r = await pcVer(p, file); ok(r.okV, '버전 = 파일 이름 v' + r.v, r.bv); ok(r.okSig, '서명 버전', r.sig); }
  // ── 0) 소스: 덧씌운 함수 없음, 함수마다 선언 하나 ──
  { const src = fs.readFileSync(file, 'utf8'), app = src.match(/<script id="rv-app-v11">([\s\S]*?)<\/script>/)[1];
    for (const k of ['textSwatch', 'pcTcWhole', 'pcTablePaste']) ok(app.split(`function ${k}(`).length === 2 && !app.includes(`${k}=function`), `${k}: 선언 하나, 다시 덮어쓰기 없음`);
    ok(!app.includes('pcTcWhole38') && app.split('function pcTcWholeBox(').length === 2, 'pcTcWhole38 없음 → pcTcWholeBox 하나');
    const css = src.match(/<style id="pc-ui-css">([\s\S]*?)<\/style>/)[1], L = css.split('\n');
    ok(Math.max(...L.map(x => x.length)) < 1000, 'pc-ui-css 가장 긴 줄 < 1000자(22KB 한 줄 풀림)', String(Math.max(...L.map(x => x.length))));
    ok(!/\.brand small\{[^}]*color:#7990a7/.test(css) && !css.includes('#presentation #rvPresentToolbarToggle{border-radius:7px;'), '늘 덮이던 선언 지워짐');
    ok((css.match(/!important/g) || []).length <= 968, '!important 늘지 않음', String((css.match(/!important/g) || []).length)); }

  // ── 1) textSwatch: 글상자 고른 상태 → 전체 색, 안쪽 색 지움 ──
  { const id = await box(p, '가나다라마바'); await pick(p, 1, 3); await swatch(p, '#FFFFFF'); await p.waitForTimeout(150); await finish(p);
    await p.evaluate(id => Revival.selectOne(id), id); await p.waitForTimeout(250); await more(p); await swatch(p, '#000000'); await p.waitForTimeout(250);
    const o = await objOf(p, id); ok(String(o.style.textColor).toUpperCase() === '#000000' && !/(^|[;"\s])color\s*:/i.test(o.textHtml || ''), '글상자 고른 채 색: 전체 색 + 안쪽 색 지움', o.style.textColor + ' ' + (o.textHtml || '').slice(0, 80)); await finish(p); }
  // ── 2) textSwatch: 편집 중 고른 글자 → 그 글자만 ──
  { const id = await box(p, '가나다라마바'); await pick(p, 2, 4); await swatch(p, '#FFFFFF'); await p.waitForTimeout(200);
    const st = await p.evaluate(() => Revival.getState().editing); const h = await p.evaluate(() => document.activeElement.innerHTML);
    ok(st === id && /(^|[;"\s])color\s*:/i.test(h), '편집 중 고른 글자만 색, 편집 이어짐', h.slice(0, 120)); await finish(p); }
  // ── 3) pcTcWhole(합친 판): 편집 중 커서만 있을 때 → 전체 색 바꾸고 같은 자리에서 계속 입력 ──
  { const id = await box(p, '가나다라'); await p.keyboard.press('End'); await p.waitForTimeout(100); await swatch(p, '#FFFFFF'); await p.waitForTimeout(400);
    const st = await p.evaluate(() => Revival.getState().editing); await p.keyboard.type('X'); await p.waitForTimeout(150);
    const txt = await p.evaluate(id => document.querySelector(`#stageViewport [data-object-id="${id}"] .rv-text-content`)?.textContent, id);
    await finish(p); const o = await objOf(p, id);
    ok(st === id && String(o.style.textColor).toUpperCase() === '#FFFFFF', '커서만 있을 때 전체 색 + 편집 유지', `${st} ${o.style.textColor}`);
    ok(/가나다라X/.test(txt || ''), '바로 친 글자가 커서 자리에 들어감', txt); }
  // ── 4) pcTablePaste(합친 판): 엑셀 붙여넣기 — 값 + 서식(굵게·글자색·배경색) ──
  { await p.evaluate(() => Revival.makeObject('table')); await p.waitForTimeout(400); await p.keyboard.press('Escape'); await p.waitForTimeout(200);
    const id = await p.evaluate(() => { const o = Revival.getCurrentPage().objects.filter(o => o.kind === 'table').at(-1); Revival.selectOne(o.id); return o.id; }); await p.waitForTimeout(250);
    await p.evaluate(() => { const dt = new DataTransfer(); dt.setData('text/plain', 'A\tB\nC\tD');
      dt.setData('text/html', '<table><tr><td><b>A</b></td><td style="color:#ff0000">B</td></tr><tr><td style="background:#00ff00">C</td><td>D</td></tr></table>');
      document.body.dispatchEvent(new ClipboardEvent('paste', { clipboardData: dt, bubbles: true, cancelable: true })); }); await p.waitForTimeout(400);
    const t = (await objOf(p, id)).table, cs = t.cellStyles || {};
    ok(t.cells[0][0] === 'A' && t.cells[0][1] === 'B' && t.cells[1][0] === 'C' && t.cells[1][1] === 'D', '표 붙여넣기: 값', JSON.stringify(t.cells.slice(0, 2)));
    ok(cs['0:0']?.bold && /^#FF0000$/i.test(cs['0:1']?.textColor || '') && /^#00FF00$/i.test(cs['1:0']?.fill || ''), '표 붙여넣기: 서식 같이(굵게·글자색·배경색)', JSON.stringify(cs)); }
  ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs));
  await b.close();
  console.log(`== ${pass}/${pass + fail} 통과`); process.exit(fail ? 1 : 0);
})().catch(e => { console.log('FAIL 예외 ' + e.message); console.log(`== ${pass}/${pass + fail + 1} 통과`); process.exit(1); });
