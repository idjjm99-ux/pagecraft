// v12.55.0 시험(노드 Playwright): node tests/t_v55.js <PageCraft_v12.55.0_Lite.html>
// 단추 겹침 정리
const { chromium } = require('playwright'); const path = require('path');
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
(async () => {
  const { b, p } = await open(file);
  { const r = await pcVer(p, file); ok(r.okV, '버전 = 파일 이름 v' + r.v, r.bv); ok(r.okSig, '서명 버전', r.sig); }
  ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs));
  await b.close();

  // ── 1) 간편편집바 = 무대 칸 안(도구줄·확대 단추 안 덮음) ──
  const hit = (a, c) => a && c && a.l < c.r - 1 && a.r > c.l + 1 && a.t < c.b - 1 && a.b > c.t + 1;
  const geo = p => p.evaluate(`(${(() => { const R = s => { const e = document.querySelector(s); if (!e || !e.getClientRects().length || e.hidden) return null; const r = e.getBoundingClientRect(); return { l: r.left, t: r.top, r: r.right, b: r.bottom }; };
    const sel = [...document.querySelectorAll('#stageHost .rv-object')].filter(e => Revival.getSelected().includes(e.dataset.objectId)).map(e => { const r = e.getBoundingClientRect(); return { l: r.left, t: r.top, r: r.right, b: r.bottom }; });
    return { qb: R('#quickBar'), rib: R('.ribbon'), nav: R('.stage-nav'), sv: R('#stageViewport'), sel, vh: innerHeight }; }).toString()})()`);
  const pick = async (p, kind, y) => { await p.evaluate(([k, y]) => { Revival.makeObject(k); const o = Revival.getCurrentPage().objects.at(-1); if (y != null) o.y = y; Revival.renderAll(); }, [kind, y]); await p.waitForTimeout(250); await p.keyboard.press('Escape'); await p.waitForTimeout(150);
    await p.evaluate(() => Revival.selectOne(Revival.getCurrentPage().objects.at(-1).id)); await p.waitForTimeout(400); return geo(p); };
  for (const [w, h] of [[1366, 657], [1280, 597], [1093, 491], [1024, 600], [1536, 737]]) {
    const { b, p } = await open(file, { width: w, height: h }); const L = `${w}×${h}`;
    for (const k of ['text', 'chart', 'table']) {
      const g = await pick(p, k, 10); // 개체를 슬라이드 맨 위에: 예전엔 바가 위로 올라가 도구줄을 덮음
      ok(g.qb && g.qb.t >= g.sv.t && !hit(g.qb, g.rib) && !hit(g.qb, g.nav), `${L} ${k} 맨 위 개체: 간편편집바가 도구줄·확대 막대 안 덮음`, `바 ${Math.round(g.qb?.t)}~${Math.round(g.qb?.b)}, 무대 칸 위 ${Math.round(g.sv.t)}`);
      ok(g.qb && g.qb.b <= g.vh, `${L} ${k}: 바가 화면 안`, `${Math.round(g.qb?.b)} ≤ ${g.vh}`);
    }
    // 여러 개 고름
    await p.evaluate(() => { const ids = Revival.getCurrentPage().objects.slice(-2).map(o => o.id); Revival.selectOne(ids[0]); }); await p.waitForTimeout(200);
    const ids = await p.evaluate(() => Revival.getCurrentPage().objects.slice(-2).map(o => o.id));
    for (const id of ids) { const box = await p.locator(`#stageHost .rv-object[data-object-id="${id}"]`).boundingBox(); if (id === ids[0]) await p.mouse.click(box.x + 4, box.y + 4); else { await p.keyboard.down('Shift'); await p.mouse.click(box.x + 4, box.y + 4); await p.keyboard.up('Shift'); } await p.waitForTimeout(250); }
    { const g = await geo(p); const n = (await p.evaluate(() => Revival.getSelected())).length;
      ok(n >= 2 && g.qb && g.qb.t >= g.sv.t && !hit(g.qb, g.rib) && !hit(g.qb, g.nav), `${L} 여러 개 고름: 바가 도구줄 안 덮음`, `고름 ${n}, 바 위 ${Math.round(g.qb?.t)}`); }
    // 손으로 끌어 올려도 무대 칸 위에서 멈춤
    await p.keyboard.press('Escape'); await pick(p, 'shape', 300);
    const hd = p.locator('#quickBar [data-quick-move]').first(); const hb = await hd.boundingBox();
    await p.mouse.move(hb.x + hb.width / 2, hb.y + hb.height / 2); await p.mouse.down(); await p.mouse.move(hb.x + hb.width / 2, 20, { steps: 6 }); await p.mouse.up(); await p.waitForTimeout(300);
    { const g = await geo(p); ok(g.qb && g.qb.t >= g.sv.t - 1 && !hit(g.qb, g.rib), `${L} 바를 위로 끌어도 무대 칸 위에서 멈춤`, `바 위 ${Math.round(g.qb?.t)}, 무대 칸 ${Math.round(g.sv.t)}`); }
    // 다른 개체 골랐다 돌아와도(손으로 옮긴 자리 다시 씀) 한계 그대로
    { const id = await p.evaluate(() => Revival.getCurrentPage().objects.at(-1).id); await p.evaluate(() => Revival.selectOne(Revival.getCurrentPage().objects.at(-2).id)); await p.waitForTimeout(200); await p.evaluate(id => Revival.selectOne(id), id); await p.waitForTimeout(300);
      const g = await geo(p); ok(g.qb && g.qb.t >= g.sv.t - 1, `${L} 옮긴 자리 다시 쓸 때도 무대 칸 안`, Math.round(g.qb?.t)); }
    ok(!p.errs.length, `${L} 오류 없음`, JSON.stringify(p.errs));
    await b.close();
  }
  // ── 2) 넓은 화면은 그대로: 개체 위에 바, 개체 안 가림 ──
  { const { b, p } = await open(file, { width: 1920, height: 1080 }); const g = await pick(p, 'text', 300); const o = g.sel[0];
    ok(g.qb && o && g.qb.b <= o.t && g.qb.t >= g.sv.t, '1920×1080: 바는 개체 바로 위(예전 그대로)', `바 아래 ${Math.round(g.qb?.b)} ≤ 개체 위 ${Math.round(o?.t)}`);
    const g2 = await pick(p, 'text', 10); const o2 = g2.sel[0];
    ok(g2.qb && o2 && !hit(g2.qb, o2) && !hit(g2.qb, g2.rib), '1920×1080 맨 위 개체: 바가 개체 아래로(개체·도구줄 둘 다 안 가림)', `바 ${Math.round(g2.qb?.t)}, 개체 ${Math.round(o2?.t)}~${Math.round(o2?.b)}`);
    await b.close(); }
  // ── 3) 화면 9크기 × 15상태 전체 측정(tests/overlap.js): 단추끼리 겹침·가려짐·넘침 0 ──
  { const out = require('child_process').execFileSync('node', [path.join(__dirname, 'overlap.js'), file], { encoding: 'utf8', timeout: 800000 });
    const m = out.match(/문제 합계 (\d+)/); ok(m && +m[1] === 0, '단추 겹침 측정 9크기×15상태: 문제 0', m ? m[0] : out.slice(-300));
    if (!m || +m[1]) console.log(out.split('\n').slice(0, 40).join('\n')); }
  console.log(`== ${pass}/${pass + fail} 통과`); process.exit(fail ? 1 : 0);
})().catch(e => { console.log('FAIL 예외 ' + e.message); console.log(`== ${pass}/${pass + fail + 1} 통과`); process.exit(1); });
