// 단추 겹침 측정: node tests/overlap.js <Lite.html> [--json out.json]
// 화면 크기 × 상태(처음·개체 종류별 고름·상세 설정 탭·양식 창·발표)마다 보이는 단추끼리 겹침, 가려짐(가운데 점이 다른 것), 칸 밖 넘침을 셈
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
const file = path.resolve(process.argv[2]); const jo = process.argv.indexOf('--json'); const jsonOut = jo > 0 ? process.argv[jo + 1] : null;
const SIZES = [[1920, 1080], [1536, 737], [1500, 950], [1366, 657], [1280, 720], [1280, 597], [1093, 491], [1024, 700], [1024, 600]];
const KINDS = ['text', 'shape', 'line', 'image', 'table', 'chart', 'flow'];
async function open(b, vp) {
  const ctx = await b.newContext({ viewport: { width: vp[0], height: vp[1] } });
  const p = await ctx.newPage(); p.errs = []; p.on('pageerror', e => p.errs.push(e.message)); p.on('dialog', d => d.accept());
  await p.goto('file://' + file); await p.waitForTimeout(1300);
  if (await p.locator('#presentation').isVisible()) { await p.locator('#presentation button', { hasText: '편집' }).first().click(); await p.waitForTimeout(1000); }
  await p.addStyleTag({ content: '.rv-guide{display:none!important;pointer-events:none!important}' });
  await p.keyboard.press('Escape'); await p.waitForTimeout(250);
  return { ctx, p };
}
// 화면 안에서 보이는 조작 요소끼리 검사
const scan = () => {
  const SEL = 'button,select,input:not([type=hidden]),textarea,[role=button],a[href],label.chip,.tool-btn';
  const vis = e => { if (!e.getClientRects().length) return false; const s = getComputedStyle(e); if (s.visibility === 'hidden' || +s.opacity === 0) return false; const r = e.getBoundingClientRect(); return r.width >= 4 && r.height >= 4; };
  // 조상의 overflow 칸으로 잘라낸 보이는 사각형
  const clip = e => { let r = e.getBoundingClientRect(); let L = r.left, T = r.top, Rr = r.right, B = r.bottom;
    for (let a = e.parentElement; a && a !== document.documentElement; a = a.parentElement) { const s = getComputedStyle(a); if (/(hidden|auto|scroll|clip)/.test(s.overflow + s.overflowX + s.overflowY)) { const q = a.getBoundingClientRect(); L = Math.max(L, q.left); T = Math.max(T, q.top); Rr = Math.min(Rr, q.right); B = Math.min(B, q.bottom); } }
    L = Math.max(L, 0); T = Math.max(T, 0); Rr = Math.min(Rr, innerWidth); B = Math.min(B, innerHeight); return { L, T, R: Rr, B, w: Rr - L, h: B - T, full: r }; };
  const name = e => { const t = (e.getAttribute('aria-label') || e.title || e.innerText || e.value || e.placeholder || '').trim().replace(/\s+/g, ' ').slice(0, 18); const id = e.id ? '#' + e.id : ''; const da = e.dataset.action ? '[' + e.dataset.action + ']' : ''; const box = e.closest('[id]'); return `${e.tagName.toLowerCase()}${id}${da} "${t}"` + (box && box !== e ? ' @' + box.id : ''); };
  // 맨 위 층만: 열린 창(dialog)·발표 화면이 있으면 그 안만 (뒤에 가려진 편집 화면은 당연히 가려짐)
  const pres = document.querySelector('#presentation'); const dlg = [...document.querySelectorAll('dialog[open]')].pop();
  const pop = [...document.querySelectorAll('#pcSavePanel, #symbolPicker, .pc-popover')].find(e => e.getClientRects().length && !e.hidden); // 펼친 메뉴는 원래 아래를 덮음 → 그 안만
  const root = dlg || (pres && !pres.hidden && pres.getClientRects().length ? pres : pop || document);
  const els = [...root.querySelectorAll(SEL)].filter(e => vis(e) && !e.closest('.rv-guide, .rv-stage, .template-live-preview, #templateGrid .template-thumb')); // 슬라이드·미리보기 그림 안은 빼고 UI만
  const top = els.filter(e => !els.some(o => o !== e && o.contains(e))); // 단추 안 단추는 바깥 것만
  const items = top.map(e => ({ e, c: clip(e) })).filter(x => x.c.w >= 3 && x.c.h >= 3);
  const out = { overlap: [], covered: [], cut: [], cramped: 0, n: items.length };
  // 무대 칸이 간편편집바보다 작아(1093×491 두 줄 바) 어디 둬도 무언가 가리는 경우: 앱이 data-pc-cramped 표시 → 바가 낀 겹침은 따로 셈
  const qb = document.getElementById('quickBar'), cramp = qb && !qb.hidden && qb.dataset.pcCramped === '1';
  const inQ = e => cramp && (qb.contains(e));
  for (let i = 0; i < items.length; i++) for (let j = i + 1; j < items.length; j++) {
    const a = items[i].c, b = items[j].c; const w = Math.min(a.R, b.R) - Math.max(a.L, b.L), h = Math.min(a.B, b.B) - Math.max(a.T, b.T);
    if (w > 1.5 && h > 1.5 && (inQ(items[i].e) || inQ(items[j].e))) { out.cramped++; continue; }
    if (w > 1.5 && h > 1.5) out.overlap.push(`${name(items[i].e)} ⟷ ${name(items[j].e)} (${Math.round(w)}×${Math.round(h)})`);
  }
  for (const { e, c } of items) {
    const x = (c.L + c.R) / 2, y = (c.T + c.B) / 2, hit = document.elementFromPoint(x, y);
    if (hit && !e.contains(hit) && !hit.contains(e) && !(e.tagName === 'INPUT' && e.labels && [...e.labels].some(l => l.contains(hit)))) {
      const ok = hit.closest('label') && hit.closest('label').contains(e); if (!ok && inQ(hit)) out.cramped++; else if (!ok) out.covered.push(`${name(e)} ← ${hit.tagName.toLowerCase()}${hit.id ? '#' + hit.id : ''}.${[...hit.classList].slice(0, 2).join('.')}`);
    }
    const f = c.full; const vis = c.w * c.h, all = f.width * f.height; // 반 넘게 잘린 것 = 칸 밖으로 넘침
    if (all > 0 && vis / all < 0.92 && !e.closest('.page-list,#inspector,.layer-list,#templateGrid,.ribbon-scroll')) out.cut.push(`${name(e)} 보임 ${Math.round(vis / all * 100)}%`);
    // 글자 잘림(단추 안 글이 단추보다 넓음)
    if (e.tagName === 'BUTTON' && e.scrollWidth > e.clientWidth + 2 && getComputedStyle(e).textOverflow !== 'ellipsis' && e.innerText.trim()) out.cut.push(`${name(e)} 글자 넘침 ${e.scrollWidth}>${e.clientWidth}`);
  }
  return out;
};
(async () => {
  const b = await chromium.launch(); const all = {}; let tot = 0, cr = 0;
  for (const vp of SIZES) {
    const { ctx, p } = await open(b, vp); const V = vp.join('×');
    const rec = async st => { const r = await p.evaluate(scan); const k = `${V} ${st}`; all[k] = r; const n = r.overlap.length + r.covered.length + r.cut.length; tot += n; if (r.cramped) { cr += r.cramped; console.log(`□ ${k}: 무대 칸 < 간편편집바(불가피) ${r.cramped}`); }
      if (n) { console.log(`■ ${k}: 겹침 ${r.overlap.length} 가려짐 ${r.covered.length} 넘침 ${r.cut.length} (조작 ${r.n})`); for (const s of [...r.overlap.map(x => '  ⨯ ' + x), ...r.covered.map(x => '  ▣ ' + x), ...r.cut.map(x => '  ✂ ' + x)]) console.log(s); } };
    await rec('처음');
    for (const tab of ['page', 'layers', 'object']) { const t = p.locator(`#inspectorTabs [data-inspector-tab="${tab}"]`); if (await t.isVisible()) { await t.click(); await p.waitForTimeout(250); await rec('탭 ' + tab); } }
    for (const k of KINDS) {
      await p.evaluate(k => Revival.makeObject(k), k); await p.waitForTimeout(350); await p.keyboard.press('Escape'); await p.waitForTimeout(200);
      await p.evaluate(() => { const o = Revival.getCurrentPage().objects.at(-1); Revival.selectOne(o.id); }); await p.waitForTimeout(350);
      await rec('고름 ' + k);
    }
    // 여러 개 고름
    await p.keyboard.press('Control+a'); await p.waitForTimeout(300); await rec('모두 고름');
    await p.keyboard.press('Escape'); await p.waitForTimeout(200);
    // 양식 창
    await p.click('[data-action=addPage]'); await p.waitForTimeout(600); await rec('양식 창'); await p.click('[data-action=closeTemplates]').catch(() => {}); await p.waitForTimeout(250);
    // 저장 메뉴 등 머리줄 펼침
    const sv = p.locator('.app-header [data-menu], .app-header .save-menu > button, .app-header button:has-text("저장")').first();
    if (await sv.isVisible().catch(() => false)) { await sv.click(); await p.waitForTimeout(300); await rec('저장 메뉴'); await p.keyboard.press('Escape'); await p.mouse.click(5, vp[1] - 5); await p.waitForTimeout(250); }
    // 발표
    await p.click('[data-action=present]'); await p.waitForTimeout(1100); await p.mouse.move(vp[0] / 2, vp[1] - 10); await p.waitForTimeout(500); await rec('발표');
    for (let i = 0; i < 4; i++) { if (await p.evaluate(() => document.querySelector('#presentation').hidden)) break; await p.keyboard.press('Escape'); await p.waitForTimeout(500); }
    if (p.errs.length) console.log(`! ${V} 오류`, p.errs);
    await ctx.close();
  }
  await b.close();
  console.log(`== 불가피(무대 칸 < 간편편집바) ${cr}`);
  console.log(`== 문제 합계 ${tot}`);
  if (jsonOut) fs.writeFileSync(jsonOut, JSON.stringify(all, null, 1));
})();
