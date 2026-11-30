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

  // ── 1) 간편편집바 = 무대 칸 안(도구줄·확대 단추 안 덮음), 고른 개체·회전 손잡이도 안 가림 ──
  const hit = (a, c) => a && c && a.l < c.r - 1 && a.r > c.l + 1 && a.t < c.b - 1 && a.b > c.t + 1;
  const geo = p => p.evaluate(() => { const R = e => { if (!e || !e.getClientRects().length || e.hidden) return null; const r = e.getBoundingClientRect(); return { l: r.left, t: r.top, r: r.right, b: r.bottom }; }; const q = s => R(document.querySelector(s));
    const ids = Revival.getSelected(), sel = [...document.querySelectorAll('#stageHost .rv-object')].filter(e => ids.includes(e.dataset.objectId)).map(R);
    const rot = R(document.querySelector('#stageHost .pc-rot-handle:not(.pc-rot-ghost)'));
    return { qb: q('#quickBar'), rib: q('.ribbon'), nav: q('.stage-nav'), sv: q('#stageViewport'), sel, rot, vh: innerHeight, cramp: document.querySelector('#quickBar')?.dataset.pcCramped === '1' }; });
  // 상세 설정 '세로 위치' 칸으로 옮김(getCurrentPage는 복사본이라 직접 못 바꿈)
  const setY = async (p, y) => { await p.locator('#inspectorTabs [data-inspector-tab="object"]').click(); const i = p.locator('#inspector input[data-prop=y]'); await i.fill(String(y)); await i.press('Enter'); await p.waitForTimeout(350); };
  const pick = async (p, kind, y) => { await p.evaluate(k => Revival.makeObject(k), kind); await p.waitForTimeout(250); await p.keyboard.press('Escape'); await p.waitForTimeout(150);
    await p.evaluate(() => Revival.selectOne(Revival.getCurrentPage().objects.at(-1).id)); await p.waitForTimeout(250); if (y != null) await setY(p, y); return geo(p); };
  let cramped = 0;
  for (const [w, h] of [[1366, 657], [1280, 597], [1093, 491], [1024, 600], [1536, 737]]) {
    const { b, p } = await open(file, { width: w, height: h }); const L = `${w}×${h}`;
    for (const k of ['text', 'shape', 'chart', 'table']) for (const y of [0, 300, 650]) {
      const g = await pick(p, k, y), o = g.sel[0]; if (g.cramp) cramped++;
      const tag = `${L} ${k} y=${y}`;
      if (!g.cramp) ok(g.qb && g.qb.t >= g.sv.t && !hit(g.qb, g.rib) && !hit(g.qb, g.nav) && g.qb.b <= g.vh, `${tag}: 바가 무대 칸 안(도구줄·확대 막대 안 덮음)`, `바 ${Math.round(g.qb?.t)}~${Math.round(g.qb?.b)}, 무대 칸 위 ${Math.round(g.sv.t)}`);
      else ok(g.qb && g.qb.t >= 65, `${tag}: 무대 칸 < 바 → 예전 자리(머리줄 아래)`, `바 ${Math.round(g.qb?.t)}~${Math.round(g.qb?.b)}`);
      ok(g.qb && o && !hit(g.qb, o), `${tag}: 바가 고른 개체 안 가림`, `바 ${Math.round(g.qb?.t)}~${Math.round(g.qb?.b)}, 개체 ${Math.round(o?.t)}~${Math.round(o?.b)}`);
      if (g.rot) ok(!hit(g.qb, g.rot), `${tag}: 바가 회전 손잡이 안 가림`, `손잡이 ${Math.round(g.rot.t)}~${Math.round(g.rot.b)}`);
    }
    // 여러 개 고름(Shift+클릭: 두 개체가 위아래로 떨어져 있게)
    await pick(p, 'shape', 40); await pick(p, 'shape', 500);
    await p.evaluate(() => document.activeElement?.blur()); const ids = await p.evaluate(() => Revival.getCurrentPage().objects.slice(-2).map(o => o.id));
    await p.evaluate(id => Revival.selectOne(id), ids[0]); await p.waitForTimeout(300); // 첫 개체는 바로 고름(작은 화면에선 둘째 개체의 바가 첫 개체를 덮음)
    for (const [i, id] of ids.entries()) { if (!i) continue; // 바에 안 가린 지점을 골라 Shift+클릭(바는 떠 있는 막대라 개체 일부를 덮을 수 있음)
      const pt = await p.evaluate(id => { const e = document.querySelector(`#stageHost .rv-object[data-object-id="${id}"]`), r = e.getBoundingClientRect();
        for (const fy of [.5, .1, .9, .3, .7]) for (const fx of [.5, .1, .9]) { const x = r.left + r.width * fx, y = r.top + r.height * fy, h = document.elementFromPoint(x, y); if (h && e.contains(h)) return [x, y]; } return null; }, id);
      if (!pt) { console.log(`  미검증 ${L} 여러 개 고름: 둘째 개체가 바에 통째로 가림(무대 칸이 작음)`); continue; }
      await p.keyboard.down('Shift'); await p.mouse.click(pt[0], pt[1]); await p.keyboard.up('Shift'); await p.waitForTimeout(250); }
    { const g = await geo(p), n = (await p.evaluate(() => Revival.getSelected())).length;
      if (n === 2) ok(n === 2 && g.qb && (g.cramp || (g.qb.t >= g.sv.t && !hit(g.qb, g.rib) && !hit(g.qb, g.nav))) && g.sel.every(o => !hit(g.qb, o)), `${L} 여러 개 고름: 바가 도구줄·고른 개체 안 덮음`, `고름 ${n}, 바 ${Math.round(g.qb?.t)}~${Math.round(g.qb?.b)}`); }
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
  console.log(`  (무대 칸 < 바 → 예전 자리: ${cramped}경우)`);
  // ── 2) 넓은 화면은 그대로: 개체 위에 바 ──
  { const { b, p } = await open(file, { width: 1920, height: 1080 }); const g = await pick(p, 'text', 300); const o = g.sel[0];
    ok(g.qb && o && g.qb.b <= o.t && g.qb.t >= g.sv.t && !g.cramp, '1920×1080: 바는 개체 바로 위(예전 그대로)', `바 아래 ${Math.round(g.qb?.b)} ≤ 개체 위 ${Math.round(o?.t)}`);
    const g2 = await pick(p, 'text', 0); const o2 = g2.sel[0];
    ok(g2.qb && o2 && !hit(g2.qb, o2) && !hit(g2.qb, g2.rib) && !hit(g2.qb, g2.nav), '1920×1080 맨 위 개체: 바가 개체 아래로(개체·도구줄 둘 다 안 가림)', `바 ${Math.round(g2.qb?.t)}, 개체 ${Math.round(o2?.t)}~${Math.round(o2?.b)}`);
    ok(!p.errs.length, '1920 오류 없음', JSON.stringify(p.errs));
    await b.close(); }
  // ── 3) 화면 9크기 × 15상태 전체 측정(tests/overlap.js): 단추끼리 겹침·가려짐·넘침 0 ──
  { const out = require('child_process').execFileSync('node', [path.join(__dirname, 'overlap.js'), file], { encoding: 'utf8', timeout: 800000 });
    const m = out.match(/문제 합계 (\d+)/), c = out.match(/불가피[^\n]* (\d+)/); ok(m && +m[1] === 0, '단추 겹침 측정 9크기×15상태: 문제 0', (m ? m[0] : out.slice(-300)) + (c ? ' · ' + c[0] : ''));
    if (!m || +m[1]) console.log(out.split('\n').slice(0, 40).join('\n')); }
  console.log(`== ${pass}/${pass + fail} 통과`); process.exit(fail ? 1 : 0);
})().catch(e => { console.log('FAIL 예외 ' + e.message); console.log(`== ${pass}/${pass + fail + 1} 통과`); process.exit(1); });
