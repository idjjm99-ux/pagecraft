// v12.68.0 시험(노드 Playwright): node tests/t_v68.js <PageCraft_v12.68.0_Lite.html>
// Shift 크기 조절·화살표 끌어 그리기·흐름도 간편 색·간편바 효과·간편바 자리·붙여넣기 방법·발표 클릭 넘김 켬/끔
const { chromium } = require('playwright'); const path = require('path');
let pass = 0, fail = 0;
const ok = (c, m, x = '') => { c ? pass++ : fail++; console.log((c ? 'PASS ' : 'FAIL ') + m + ' ' + (x || '')); };
const file = path.resolve(process.argv[2]);
async function open(f, vp = { width: 1500, height: 950 }, extra = {}) {
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: vp, acceptDownloads: true, ...extra });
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
const goKind = (p, test) => p.evaluate(src => { const f = new Function('o', 'return ' + src); const P = Revival.getProject(); for (const g of P.pages) { const o = g.objects.find(o => f(o)); if (o) { Revival.go(g.id); return { page: g.id, id: o.id }; } } return null; }, test);
const objOf = (p, id) => p.evaluate(id => { for (const g of Revival.getProject().pages) { const o = g.objects.find(o => o.id === id); if (o) return o; } return null; }, id);
const selIds = p => p.evaluate(() => [...document.querySelectorAll('#stageHost .rv-object')].filter(e => /\b(selected|rv-selected)\b/.test(e.className)).map(e => e.dataset.objectId));
const stagePt = (p, px, py) => p.evaluate(([px, py]) => { const s = document.querySelector('#stageHost .rv-stage'), r = s.getBoundingClientRect(); return { x: r.left + px * r.width / s.offsetWidth, y: r.top + py * r.height / s.offsetHeight }; }, [px, py]);
const zoom = p => p.evaluate(() => { const s = document.querySelector('#stageHost .rv-stage'); return s.getBoundingClientRect().width / s.offsetWidth; });
const lastId = p => p.evaluate(() => { const o = Revival.getCurrentPage().objects; return o[o.length - 1].id; });
async function pick(p, opt) { await p.click('.ribbon [data-action=insert]'); await p.waitForTimeout(300); await p.click(`#placementPicker [data-placement-option="${opt}"]`); await p.waitForTimeout(200); }
async function place(p, opt, a, bpt, shift = false) { // a, bpt: 무대 좌표(px)
  await pick(p, opt); const A = await stagePt(p, a[0], a[1]), B = await stagePt(p, bpt[0], bpt[1]);
  await p.mouse.move(A.x, A.y); if (shift) await p.keyboard.down('Shift'); await p.mouse.down(); await p.mouse.move(B.x, B.y, { steps: 6 }); await p.mouse.up(); if (shift) await p.keyboard.up('Shift');
  await p.waitForTimeout(350); await p.keyboard.press('Escape'); await p.waitForTimeout(150); return lastId(p);
}
async function handleDrag(p, id, corner, dx, dy, shift) {
  await p.evaluate(id => Revival.selectOne(id), id); await p.waitForTimeout(300);
  const hb = await p.locator(`#stageHost .rv-object[data-object-id="${id}"] .rv-obj-handle[data-corner=${corner}]`).boundingBox();
  const x = hb.x + hb.width / 2, y = hb.y + hb.height / 2; await p.mouse.move(x, y); if (shift) await p.keyboard.down('Shift');
  await p.mouse.down(); await p.mouse.move(x + dx, y + dy, { steps: 8 }); await p.mouse.up(); if (shift) await p.keyboard.up('Shift'); await p.waitForTimeout(300);
  return objOf(p, id);
}
(async () => {
  const { b, p } = await open(file);
  { const r = await pcVer(p, file); ok(r.okV, '버전 = 파일 이름 v' + r.v, r.bv); ok(r.okSig, '서명 버전', r.sig); }
  { const W = await p.evaluate(() => document.querySelector('#stageHost .rv-stage').offsetWidth); ok(W >= 1060, '무대 폭(시험 좌표가 페이지 안)', W); }

  // ── 1) Shift+손잡이 = 크기 조절 ──
  await pick(p, 'rect'); { const sp = await stagePt(p, 200, 150); await p.mouse.click(sp.x, sp.y); await p.waitForTimeout(350); await p.keyboard.press('Escape'); await p.waitForTimeout(150); }
  const rect = await lastId(p); const r0 = await objOf(p, rect);
  { const o = await handleDrag(p, rect, 'se', 120, 30, true); ok(Math.abs(o.w / o.h - r0.w / r0.h) < 0.03 && o.w > r0.w, 'Shift+모서리(오른쪽 아래): 비율 그대로 커짐', `${r0.w}×${r0.h} → ${o.w}×${o.h}`);
    ok(o.x === r0.x && o.y === r0.y, 'Shift+모서리(오른쪽 아래): 왼쪽 위 고정', `${o.x},${o.y}`);
    ok(JSON.stringify(await selIds(p)) === JSON.stringify([rect]), 'Shift+손잡이: 선택 그대로(더하기 선택 아님)'); }
  { const a = await objOf(p, rect), o = await handleDrag(p, rect, 'nw', 60, 10, true); ok(Math.abs(o.w / o.h - a.w / a.h) < 0.03 && o.w < a.w, 'Shift+모서리(왼쪽 위): 비율 그대로 작아짐', `${a.w}×${a.h} → ${o.w}×${o.h}`);
    ok(Math.abs((o.x + o.w) - (a.x + a.w)) <= 1 && Math.abs((o.y + o.h) - (a.y + a.h)) <= 1, 'Shift+모서리(왼쪽 위): 오른쪽 아래 고정'); }
  { const a = await objOf(p, rect), o = await handleDrag(p, rect, 'se', 80, -40, false); ok(Math.abs(o.w / o.h - a.w / a.h) > 0.1, 'Shift 없이: 비율 자유(예전 그대로)', `${a.w}×${a.h} → ${o.w}×${o.h}`); }
  { const a = await objOf(p, rect), o = await handleDrag(p, rect, 'e', 50, 0, true); ok(o.w > a.w && o.h === a.h, 'Shift+변 손잡이: 한 방향만(예전 그대로)', `${a.w}×${a.h} → ${o.w}×${o.h}`); }
  // 선
  await pick(p, 'line-arrow'); { const sp = await stagePt(p, 300, 420); await p.mouse.click(sp.x, sp.y); await p.waitForTimeout(350); await p.keyboard.press('Escape'); await p.waitForTimeout(150); }
  const arr = await lastId(p);
  { const a = await objOf(p, arr), o = await handleDrag(p, arr, 'se', 70, 90, true); ok(o.h === a.h && o.w > a.w && o.lineDirection === 'h', '화살표(수평) Shift+모서리: 곧게(높이 그대로) 길이만', `${a.w}×${a.h} → ${o.w}×${o.h}`); }
  { const a = await objOf(p, arr), o = await handleDrag(p, arr, 'se', 0, 60, false); ok(o.h > a.h, '화살표 Shift 없이: 상자 자유(예전 그대로)', `${a.h} → ${o.h}`); }
  const dline = await place(p, 'line-d', [700, 150], [900, 250]);
  { const o = await handleDrag(p, dline, 'se', 60, -10, true); ok(o.lineDirection === 'd' && Math.abs(o.w - o.h) <= 1, '대각선 Shift+모서리: 45°(가로=세로)', `${o.w}×${o.h}`); }
  // Shift+클릭(손잡이 아님)은 그대로 더하기 선택
  { await p.evaluate(id => Revival.selectOne(id), rect); await p.waitForTimeout(250);
    const bb = await p.locator(`#stageHost .rv-object[data-object-id="${dline}"]`).boundingBox(); await p.keyboard.down('Shift'); await p.mouse.click(bb.x + bb.width / 2, bb.y + bb.height / 2); await p.keyboard.up('Shift'); await p.waitForTimeout(300);
    const s = await selIds(p); ok(s.length === 2 && s.includes(rect) && s.includes(dline), 'Shift+개체 클릭: 더하기 선택 그대로', JSON.stringify(s)); }
  await p.keyboard.press('Escape'); await p.evaluate(() => Revival.selectOne(null)); await p.waitForTimeout(200);

  // ── 2) 화살표 끌어 그리기 ──
  { await p.click('.ribbon [data-action=insert]'); await p.waitForTimeout(300);
    const t = await p.evaluate(() => document.querySelector('#placementPicker [data-placement-option="line-arrow"] .rv-shift-hint')?.textContent); ok(t === '끄는 방향대로 · Shift 45°', '고르기 창 화살표 안내', t);
    const t2 = await p.evaluate(() => document.querySelector('#placementPicker [data-placement-option="line-d"] .rv-shift-hint')?.textContent); ok(t2 === 'Shift → 반대 기울기', '대각선 안내 그대로', t2);
    await p.click('#placementPicker [data-placement-option="line-arrow"]'); await p.waitForTimeout(200);
    const h = await p.evaluate(() => document.querySelector('#placementHint').textContent); ok(/화살표 그리기/.test(h) && /Shift 45°/.test(h), '놓기 안내: 화살표 그리기', h); await p.keyboard.press('Escape'); await p.waitForTimeout(150); }
  const cases = [
    ['오른쪽', [100, 600], [400, 610], false, 'h', 'end'], ['왼쪽', [500, 650], [150, 640], false, 'h', 'start'],
    ['아래', [1000, 100], [1005, 400], false, 'v', 'end'], ['위', [950, 500], [940, 180], false, 'v', 'start'],
    ['오른쪽 아래(31°)', [600, 300], [800, 420], false, 'anti', 'end'], ['왼쪽 위', [900, 500], [700, 380], false, 'anti', 'start'],
    ['오른쪽 위', [450, 500], [650, 380], false, 'd', 'end'], ['왼쪽 아래', [650, 380], [450, 500], false, 'd', 'start'],
    ['Shift 오른쪽 아래 → 45°', [600, 300], [800, 420], true, 'anti', 'end'], ['Shift 15° → 수평', [100, 300], [400, 380], true, 'h', 'end'],
    ['Shift 75° → 수직', [900, 100], [980, 400], true, 'v', 'end']];
  for (const [name, a, bpt, sh, dir, head] of cases) {
    const id = await place(p, 'line-arrow', a, bpt, sh), o = await objOf(p, id);
    ok(o.kind === 'line' && o.lineDirection === dir && o.lineArrow === head, '화살표 끌기 ' + name + ' → ' + dir + '·' + head, `${o.lineDirection}·${o.lineArrow} ${o.x},${o.y} ${o.w}×${o.h}`);
    if (name === '오른쪽') ok(Math.abs(o.x + o.w - 8 - 400) <= 3 && Math.abs(o.y + o.h / 2 - 600) <= 2, '오른쪽: 화살촉 = 놓은 곳, 선 = 시작 높이', `끝 x ${o.x + o.w - 8}`);
    if (name === '오른쪽 아래(31°)') ok(Math.abs(o.w - 216) <= 2 && Math.abs(o.h - 136) <= 2, '자유 각도: 상자 = 끈 만큼(+여백 8)', `${o.w}×${o.h}`);
    if (sh && dir === 'anti') ok(o.w === o.h, 'Shift 대각선: 가로=세로(45°)', `${o.w}×${o.h}`);
    await p.evaluate(id => Revival.selectOne(id), id); await p.keyboard.press('Delete'); await p.waitForTimeout(150);
  }
  { await pick(p, 'line-arrow'); const sp = await stagePt(p, 300, 200); await p.mouse.click(sp.x, sp.y); await p.waitForTimeout(350); await p.keyboard.press('Escape');
    const o = await objOf(p, await lastId(p)); ok(o.lineDirection === 'h' && o.lineArrow === 'end' && o.w === 360 && o.h === 32, '화살표 클릭만: 예전 기본 크기 360×32', `${o.w}×${o.h}`);
    await p.evaluate(id => Revival.selectOne(id), o.id); await p.keyboard.press('Delete'); await p.waitForTimeout(150); }
  { const id = await place(p, 'line-h', [100, 300], [400, 420]), o = await objOf(p, id); ok(o.lineDirection === 'h' && !('lineArrow' in o) && o.h === 32, '수평선 끌기: 예전 그대로(수평)', `${o.lineDirection} ${o.w}×${o.h}`);
    await p.evaluate(id => Revival.selectOne(id), id); await p.keyboard.press('Delete'); await p.waitForTimeout(150); }

  // ── 3) 간편바 나타남 효과 ──
  {
    await p.evaluate(() => Revival.selectOne(null)); await p.waitForTimeout(400);
    const fr = await p.evaluate(async id => { const bar = document.querySelector('#quickBar'), out = []; const t0 = performance.now(); Revival.selectOne(id);
      for (let i = 0; i < 18; i++) { const cs = getComputedStyle(bar), r = bar.getBoundingClientRect(), btn = bar.querySelector('.quick-payload button'); const br = btn?.getBoundingClientRect(); const hit = br ? document.elementFromPoint(br.x + br.width / 2, br.y + br.height / 2) : null;
        out.push({ t: Math.round(performance.now() - t0), op: +cs.opacity, ty: (cs.transform.match(/,\s*([-\d.]+)\)$/) || [0, 0])[1] * 1, pe: cs.pointerEvents, hidden: bar.hidden, hit: !!hit && bar.contains(hit) }); await new Promise(r => requestAnimationFrame(r)); } return out; }, rect);
    const first = fr.find(f => !f.hidden); const max = fr.reduce((m, f) => Math.max(m, f.ty), 0), low = fr.reduce((m, f) => Math.min(m, f.op), 1);
    ok(first && low <= 0.3 && max >= 6, '나타남: 투명도 0.2부터·8px 위로(더 보이게)', `최저 ${low.toFixed(2)} · 이동 ${max.toFixed(1)}px`);
    ok(first && first.pe !== 'none' && first.hit, '나타남: 첫 프레임부터 클릭 가능', JSON.stringify(first));
    const done = fr.find(f => f.op >= 0.999 && f.ty === 0); ok(done && done.t <= 260, '나타남 0.16초 안팎에 끝', done && done.t + 'ms');
    const mid = fr.find(f => f.t >= 40 && f.t <= 70); ok(!mid || mid.op >= 0.5, '빠른 감속: 40~70ms에 절반 넘게 보임', mid && mid.op.toFixed(2));
  }

  // ── 6) 그래프 간편바 '붙여넣기 방법' ──
  { const c = await goKind(p, "o.kind==='chart'"); await p.waitForTimeout(400); await p.evaluate(id => Revival.selectOne(id), c.id); await p.waitForTimeout(500);
    const r = await p.evaluate(() => { const b = document.querySelector('#quickBar [data-action=pcPasteHelp]'); return b && { t: b.textContent.trim(), pop: b.getAttribute('aria-haspopup'), title: b.title }; });
    ok(r && r.t === '📋 붙여넣기 방법' && r.pop === 'dialog' && /방법 보기/.test(r.title), "그래프 간편바 '📋 붙여넣기 방법'(설명 창 단추)", JSON.stringify(r));
    await p.click('#quickBar [data-action=pcPasteHelp]'); await p.waitForTimeout(400); ok(await p.evaluate(() => !document.querySelector('#pcPasteHelp')?.hidden), '누르면 설명 창'); await p.keyboard.press('Escape'); await p.waitForTimeout(200); }

  // ── 5) 흐름도 간편바·단계 편집바 색·크기 ──
  const fl = await goKind(p, "o.kind==='flow'"); await p.waitForTimeout(400); await p.evaluate(id => Revival.selectOne(id), fl.id); await p.waitForTimeout(500);
  { const r = await p.evaluate(() => ({ size: !!document.querySelector('#quickBar .rv-quick-flow-tools [data-flow-q=fontSize]'), fill: !!document.querySelector('#quickBar .rv-quick-flow-tools [data-flow-q=fill]'), h: document.querySelector('#quickBar').offsetHeight }));
    ok(r.size && r.fill, '흐름도 간편바: 글자 크기·도형 색', JSON.stringify(r)); ok(r.h <= 58, '흐름도 간편바 높이 = 다른 간편바(56)', r.h); }
  { await p.evaluate(() => { const i = document.querySelector('#quickBar [data-flow-q=fontSize]'); i.value = '26'; i.dispatchEvent(new Event('change', { bubbles: true })); }); await p.waitForTimeout(400);
    const o = await objOf(p, fl.id); ok(o.flow.fontSize === 26, '간편바 글자 크기 → 흐름도 글자 26', o.flow.fontSize);
    await p.evaluate(() => { const i = document.querySelector('#quickBar [data-flow-q=fill]'); i.value = '#fff3c4'; i.dispatchEvent(new Event('change', { bubbles: true })); }); await p.waitForTimeout(400);
    const o2 = await objOf(p, fl.id); ok(['process', 'decision', 'terminal'].every(k => o2.flow.colors[k] === '#fff3c4') && o2.flow.nodes.every(n => !n.fill), '간편바 도형 색 → 모든 단계', JSON.stringify(o2.flow.colors));
    ok(await p.evaluate(() => document.querySelector('#quickBar [data-flow-q=fill]')?.value) === '#fff3c4', '간편바 도형 색 칸 = 지금 색');
    await p.keyboard.press('Control+z'); await p.waitForTimeout(400); const o3 = await objOf(p, fl.id); ok(!o3.flow.colors.process && o3.flow.fontSize === 26, 'Ctrl+Z 한 번: 도형 색만 되돌림'); }
  { await p.evaluate(id => Revival.selectOne(id), fl.id); await p.waitForTimeout(400);
    const node = p.locator(`#stageHost .rv-object[data-object-id="${fl.id}"] .rv-flow-node`).nth(1); const nb = await node.boundingBox(); await p.mouse.click(nb.x + nb.width / 2, nb.y + nb.height / 2); await p.waitForTimeout(500);
    const r = await p.evaluate(() => { const bar = document.querySelector('#rvFlowNodeBar'); return { vis: bar && !bar.hidden, fill: bar?.querySelector('[data-flow-q=nodeFill]')?.value, color: bar?.querySelector('[data-flow-q=nodeColor]')?.value, shape: (() => { const n = document.querySelector('.rv-flow-node.rv-flow-node-selected'); const id = n?.dataset.flowNode; return document.querySelector(`[data-flow-shape="${id}"]`)?.getAttribute('fill'); })() }; });
    ok(r.vis && r.fill && r.color, '단계 편집바: 도형 색·글씨색', JSON.stringify(r)); ok(r.fill?.toLowerCase() === r.shape?.toLowerCase(), '단계 도형 색 칸 = 화면에 보이는 색', r.fill + ' / ' + r.shape);
    const nid = await p.evaluate(() => document.querySelector('.rv-flow-node.rv-flow-node-selected')?.dataset.flowNode);
    await p.evaluate(() => { const i = document.querySelector('#rvFlowNodeBar [data-flow-q=nodeFill]'); i.value = '#ff0000'; i.dispatchEvent(new Event('change', { bubbles: true })); }); await p.waitForTimeout(400);
    await p.evaluate(() => { const i = document.querySelector('#rvFlowNodeBar [data-flow-q=nodeColor]'); i.value = '#00aa00'; i.dispatchEvent(new Event('change', { bubbles: true })); }); await p.waitForTimeout(400);
    const n = (await objOf(p, fl.id)).flow.nodes.find(x => x.id === nid), others = (await objOf(p, fl.id)).flow.nodes.filter(x => x.id !== nid);
    ok(n.fill === '#ff0000' && n.color === '#00aa00', '단계 편집바 색 → 그 단계만', JSON.stringify({ fill: n.fill, color: n.color })); ok(others.every(x => !x.fill && !x.color), '다른 단계는 그대로');
    ok(await p.evaluate(() => !document.querySelector('#rvFlowNodeBar').hidden), '색 바꾼 뒤에도 단계 편집바 그대로');
    ok(await p.evaluate(() => document.querySelector('#quickBar [data-flow-q=fill]')?.value) !== '#ff0000', '간편바 도형 색 칸은 한 단계 색 말고 흐름도 기본 색'); }

  // ── 4) 간편바 자리(여러 화면 크기) ──
  await b.close();
  for (const vp of [{ width: 1024, height: 700 }, { width: 1093, height: 491 }, { width: 1280, height: 597 }, { width: 1920, height: 1000 }]) {
    const { b: b2, p: q } = await open(file, vp);
    for (const k of ["o.kind==='flow'", "o.kind==='chart'", "o.kind==='table'", "o.kind==='text'&&o.w>150"]) {
      const c = await goKind(q, k); await q.waitForTimeout(400); await q.evaluate(id => Revival.selectOne(id), c.id); await q.waitForTimeout(500);
      const r = await q.evaluate(id => { const bar = document.querySelector('#quickBar'), br = bar.getBoundingClientRect(), or = document.querySelector(`#stageHost .rv-object[data-object-id="${id}"]`).getBoundingClientRect(); const over = br.left < or.right && br.right > or.left && br.top < or.bottom && br.bottom > or.top;
        return { h: Math.round(br.height), top: Math.round(br.top), bot: Math.round(br.bottom), win: innerHeight - br.bottom, gapUp: or.top - br.bottom, gapDown: br.top - or.bottom, over, cramped: !!bar.dataset.pcCramped }; }, c.id);
      const good = r.cramped || (!r.over && (r.gapUp >= 5.5 || r.gapDown >= 5.5) && r.win >= 5.5);
      ok(good, `${vp.width}×${vp.height} ${k.slice(8, 13)}: 간편바가 개체 안 가림·틈 6px 이상·창 아래 6px 이상`, JSON.stringify(r));
      if (k.includes('flow') && vp.width === 1024) ok(r.h <= 58 && r.win >= 6, '1024×700 흐름도: 한 줄·아래 여백 6px 이상(예전 4px)', JSON.stringify(r));
    }
    ok(!q.errs.length, `${vp.width}×${vp.height} 오류 없음`, JSON.stringify(q.errs)); await b2.close();
  }
  // 움직임 줄이기: 바로 보임
  { const { b: b3, p: q } = await open(file, { width: 1280, height: 720 }, { reducedMotion: 'reduce' }); const c = await goKind(q, "o.kind==='chart'"); await q.waitForTimeout(400);
    const op = await q.evaluate(id => { Revival.selectOne(id); return +getComputedStyle(document.querySelector('#quickBar')).opacity; }, c.id); ok(op === 1, '움직임 줄이기: 간편바 바로 보임', op); await b3.close(); }

  // ── 8) 발표 클릭 넘김 켬·끔 ──
  { const { b: b4, ctx: c4, p: q } = await open(file, { width: 1280, height: 720 });
    const P = await q.evaluate(() => Revival.getProject().pages.map(p => p.id)), idx = async () => P.indexOf(await q.evaluate(() => Revival.navigationSnapshot().presentId));
    await q.evaluate(id => Revival.startPresentation(id), P[0]); await q.waitForTimeout(900);
    const btn = q.locator('#presentation [data-action=pcClickNext]'); ok(await btn.isVisible(), '발표 도구줄 [클릭 넘김] 단추');
    const state = () => q.locator('#presentation [data-action=pcClickNext]').evaluate(b => (b.getAttribute('aria-checked') ?? b.getAttribute('aria-pressed')) + ' ' + (b.title || b.dataset.pcTipTitle)); // v12.73부터 토글 스위치(aria-checked)
    ok(/^true .*: 켬/.test(await state()), '기본: 켬(예전 동작 그대로)', await state());
    const vb = await q.locator('#presentationViewport').boundingBox(); const blank = async () => { await q.mouse.click(vb.x + 8, vb.y + vb.height - 8); await q.waitForTimeout(650); };
    await blank(); ok(await idx() === 1, '켬: 빈 곳 클릭 → 다음', await idx());
    await btn.click(); await q.waitForTimeout(300); ok(await idx() === 1, '단추 누름 자체는 안 넘김', await idx());
    ok(/^false .*: 끔/.test(await state()), '누르면 끔', await state());
    ok(await q.evaluate(() => localStorage.getItem('pc-click-next')) === '0', '이 PC에 기억(문서 데이터 아님)');
    await blank(); ok(await idx() === 1, '끔: 빈 곳 클릭해도 안 넘김', await idx());
    await q.keyboard.press('ArrowRight'); await q.waitForTimeout(650); ok(await idx() === 2, '끔이어도 → 키는 넘김', await idx());
    ok(await q.evaluate(() => !/클릭/.test(document.querySelector('#presentation [data-action=nextSlide]').title)), "끔: '다음' 풍선말에 '클릭' 없음", await q.evaluate(() => document.querySelector('#presentation [data-action=nextSlide]').title));
    ok(await q.evaluate(() => !JSON.stringify(Revival.getProject()).includes('pcClickNext') && !JSON.stringify(Revival.getProject()).includes('pc-click-next')), '문서 데이터 그대로');
    await q.keyboard.press('Escape'); await q.waitForTimeout(400);
    await q.reload(); await q.waitForTimeout(1500); await q.keyboard.press('Escape');
    await q.evaluate(id => Revival.startPresentation(id), P[0]); await q.waitForTimeout(900);
    ok(/^false/.test(await state()), '다시 열어도 끔 유지');
    await q.locator('#presentation [data-action=pcClickNext]').click(); await q.waitForTimeout(300); await blank(); ok(await idx() === 1, '다시 켜면 클릭 넘김', await idx());
    ok(!q.errs.length, '발표 오류 없음', JSON.stringify(q.errs)); await b4.close(); }

  // ── 7) 단축키 표 ──
  { const { b: b5, p: q } = await open(file);
    const km = await q.evaluate(() => Revival.keymap()); ok(km.some(k => /Shift\+손잡이/.test(k.keys) && /비율 고정/.test(k.does)), '단축키 표: Shift+손잡이 끌기');
    ok(km.some(k => k.when === '화살표 놓기' && /Shift: 45°/.test(k.keys)), '단축키 표: 화살표 끌어 그리기'); ok(km.some(k => k.when === '발표' && /클릭 넘김/.test(k.does)), '단축키 표: 클릭 넘김 켜기·끄기 안내');
    ok(!q.errs.length, '오류 없음', JSON.stringify(q.errs)); await b5.close(); }
  ok(!p.errs.length, '처음 창 오류 없음', JSON.stringify(p.errs));
  console.log(`== ${pass}/${pass + fail} 통과`); process.exit(fail ? 1 : 0);
})().catch(e => { console.log('FAIL 예외 ' + e.message); console.log(`== ${pass}/${pass + fail + 1} 통과`); process.exit(1); });
