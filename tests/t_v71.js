// v12.71.0 시험(노드 Playwright): node tests/t_v71.js <PageCraft_v12.71.0_Lite.html>
// 흐름도 되돌리기 뒤 선택 유지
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
  const st = () => p.evaluate(() => Revival.getState());
  const flow = id => p.evaluate(id => { for (const g of Revival.getProject().pages) { const o = g.objects.find(o => o.id === id); if (o) return o; } return null; }, id);
  const proj = () => p.evaluate(() => JSON.stringify(Revival.getProject()));
  const key = async (k, t = 450) => { await p.keyboard.press(k); await p.waitForTimeout(t); };
  const ui = () => p.evaluate(() => { const vis = e => !!e && !e.hidden && getComputedStyle(e).display !== 'none' && e.getBoundingClientRect().width > 0; const q = document.querySelector('#quickBar'), b = document.querySelector('#rvFlowNodeBar'), n = document.querySelector('#stageHost .rv-flow-node.rv-flow-node-selected');
    return { quick: vis(q) && !!q.querySelector('.rv-quick-flow-tools'), bar: vis(b), node: n?.dataset.flowNode || null, handles: document.querySelectorAll('#stageHost .rv-obj-handle').length }; });
  const setQ = async (sel, v) => { await p.evaluate(([sel, v]) => { const i = document.querySelector(sel); i.value = v; i.dispatchEvent(new Event('change', { bubbles: true })); }, [sel, v]); await p.waitForTimeout(400); };
  const clickNode = async (id, i) => { const n = p.locator(`#stageHost .rv-object[data-object-id="${id}"] .rv-flow-node`).nth(i), r = await n.boundingBox(); await p.mouse.click(r.x + r.width / 2, r.y + r.height / 2); await p.waitForTimeout(450); return n.getAttribute('data-flow-node'); };
  const only = async (id, m) => { const s = await st(); ok(s.selectedIds.length === 1 && s.selectedIds[0] === id, m, JSON.stringify(s.selectedIds)); };
  const none = async m => { const s = await st(); ok(s.selectedIds.length === 0, m, JSON.stringify(s.selectedIds)); };

  const fl = await p.evaluate(() => { for (const g of Revival.getProject().pages) { const o = g.objects.find(o => o.kind === 'flow'); if (o) { Revival.go(g.id); return { page: g.id, id: o.id, w: o.w, h: o.h }; } } return null; });
  ok(fl, '예시 문서에 흐름도 있음'); await p.waitForTimeout(500);
  await p.evaluate(id => Revival.selectOne(id), fl.id); await p.waitForTimeout(500);
  if ((await flow(fl.id)).locked) { await p.click('#quickBar [data-action=locked]'); await p.waitForTimeout(400); } ok(!(await flow(fl.id)).locked, '흐름도 잠금 풂(예시 문서는 잠긴 채 시작)');

  // ── 1) 흐름도 전체 선택: 간편바 변경 → 되돌리기·다시 실행 ──
  { const j0 = await proj(), fs0 = (await flow(fl.id)).flow.fontSize; await setQ('#quickBar [data-flow-q=fontSize]', '26'); await setQ('#quickBar [data-flow-q=fill]', '#fff3c4');
    await p.evaluate(() => document.activeElement?.blur());
    await key('Control+z'); await only(fl.id, 'Ctrl+Z → 흐름도 선택 유지'); { const u = await ui(); ok(u.quick && u.handles > 0, 'Ctrl+Z → 간편바·크기 손잡이 그대로', JSON.stringify(u)); }
    await key('Control+z'); await only(fl.id, 'Ctrl+Z 두 번째도 유지'); ok((await flow(fl.id)).flow.fontSize === fs0 && await proj() === j0, '두 번 되돌림 → 문서 처음과 같음');
    await key('Control+y'); await only(fl.id, 'Ctrl+Y → 유지'); ok((await flow(fl.id)).flow.fontSize === 26, 'Ctrl+Y → 글자 크기 다시 26');
    await key('Control+Shift+z'); await only(fl.id, 'Ctrl+Shift+Z → 유지');
    await p.click('.ribbon [data-action=undo]'); await p.waitForTimeout(450); await only(fl.id, '도구줄 [실행 취소] 단추 → 유지');
    await p.click('.ribbon [data-action=undo]'); await p.waitForTimeout(450); ok(await proj() === j0, '단추로도 처음 문서로'); }

  // ── 2) 단계 선택 ──
  { const id = await clickNode(fl.id, 1); let u = await ui(); ok(u.node === id && u.bar, '단계 고름', JSON.stringify(u));
    await setQ('#rvFlowNodeBar [data-flow-q=nodeFill]', '#ffd6e0'); await p.evaluate(() => document.activeElement?.blur()); ok((await flow(fl.id)).flow.nodes.find(n => n.id === id).fill, '단계 색 바뀜');
    await key('Control+z'); u = await ui(); await only(fl.id, '단계 색 되돌림 → 흐름도 유지'); ok(u.node === id && u.bar, '단계 색 되돌림 → 고른 단계·단계 편집바 유지', JSON.stringify(u)); ok(!(await flow(fl.id)).flow.nodes.find(n => n.id === id).fill, '단계 색은 되돌아감');
    // 끌어 옮기기
    const n = p.locator(`#stageHost .rv-flow-node[data-flow-node="${id}"]`).first(), r = await n.boundingBox(), j = await proj(); await p.mouse.move(r.x + r.width / 2, r.y + r.height / 2); await p.mouse.down(); await p.mouse.move(r.x + r.width / 2 + 40, r.y + r.height / 2 + 12, { steps: 6 }); await p.mouse.up(); await p.waitForTimeout(400); ok(await proj() !== j, '단계 끌어 옮김');
    await key('Control+z'); u = await ui(); ok(await proj() === j && u.node === id && u.bar, '옮긴 단계 되돌림 → 단계 선택 유지', JSON.stringify(u));
    // 글 고치기
    const t0 = (await flow(fl.id)).flow.nodes.find(n => n.id === id).text; await key('Enter'); await p.keyboard.type('바꾼 글'); await key('Escape'); ok((await flow(fl.id)).flow.nodes.find(n => n.id === id).text === '바꾼 글', '단계 글 고침');
    await key('Control+z'); u = await ui(); ok((await flow(fl.id)).flow.nodes.find(n => n.id === id).text === t0 && u.node === id, '글 되돌림 → 단계 선택 유지', JSON.stringify(u)); }

  // ── 3) 단계 추가·삭제 되돌리기 ──
  { const cnt = async () => (await flow(fl.id)).flow.nodes.length, c0 = await cnt(); await p.click('#rvFlowNodeBar [data-flow-action=flowAddStep]'); await p.waitForTimeout(450); ok(await cnt() === c0 + 1, '단계 추가'); const added = (await ui()).node;
    await key('Control+z'); let u = await ui(); ok(await cnt() === c0, '추가 되돌림'); await only(fl.id, '추가 되돌림 → 흐름도 유지'); ok(!u.node && !u.bar && u.quick, '사라진 단계 선택만 풀림(단계 편집바 닫힘)', added + ' ' + JSON.stringify(u));
    const x0 = (await flow(fl.id)).x; await key('ArrowRight'); ok((await flow(fl.id)).x === x0 + 1, '방향키 → 흐름도 1px 이동(남은 단계 선택에 안 막힘)', x0 + '→' + (await flow(fl.id)).x); await key('Control+z'); ok((await flow(fl.id)).x === x0, '이동 되돌림');
    await only(fl.id, '이동 되돌림 → 유지'); const id = await clickNode(fl.id, 1); await key('Delete'); ok(!(await flow(fl.id)).flow.nodes.some(n => n.id === id), '단계 삭제');
    await key('Control+z'); ok((await flow(fl.id)).flow.nodes.some(n => n.id === id), '삭제한 단계 돌아옴'); await only(fl.id, '단계 삭제 되돌림 → 흐름도 유지'); }

  // ── 4) 흐름도 자체가 사라지거나 생길 때 ──
  { await p.evaluate(id => Revival.selectOne(id), fl.id); await p.waitForTimeout(300); await key('Control+d'); const c = (await st()).selectedIds[0]; ok(c && c !== fl.id && (await flow(c))?.kind === 'flow', '흐름도 복제'); await key('Control+z'); ok(!await flow(c), '복제 되돌림'); await none('복제 되돌림 → 없어진 흐름도 선택 안 남음');
    await p.evaluate(id => Revival.selectOne(id), fl.id); await p.waitForTimeout(300); await key('Delete'); ok(!await flow(fl.id), '흐름도 삭제'); await key('Control+z'); ok(await flow(fl.id), '삭제 되돌림 → 흐름도 돌아옴'); }

  // ── 5) 다른 장으로 되돌아갈 때 ──
  { await p.evaluate(id => Revival.selectOne(id), fl.id); await p.waitForTimeout(400); await setQ('#quickBar [data-flow-q=fontSize]', '25'); await p.evaluate(() => document.activeElement?.blur());
    const other = await p.evaluate(cur => { const g = Revival.getProject().pages.find(g => g.id !== cur && g.objects.some(o => !o.hidden)); Revival.go(g.id); return g.id; }, fl.page); await p.waitForTimeout(400); await key('Control+z'); const s = await st(); ok(s.currentPageId === fl.page && s.selectedIds.length === 0, '다른 장에서 Ctrl+Z → 흐름도 장으로, 새 선택 안 만듦', JSON.stringify(s.selectedIds) + (other ? '' : '?')); }

  // ── 6) 범위 밖은 예전 그대로 ──
  { await p.evaluate(id => Revival.selectOne(id), fl.id); await p.waitForTimeout(300); await key('Control+d'); await p.waitForTimeout(300); await key('Control+a'); const n = (await st()).selectedIds; ok(n.length > 1 && n.some(i => i !== fl.id), '여러 개 고름(흐름도 포함)', n.length);
    await key('ArrowRight'); await key('Control+z'); await none('여러 개 선택은 예전처럼 풀림(이번 판 범위 밖)'); await key('Control+z'); }
  { await p.evaluate(() => { const g = Revival.getProject().pages.find(g => g.objects.some(o => o.kind === 'shape' && !o.locked && !o.hidden && !o.unplaced)) || null; if (g) { Revival.go(g.id); const o = g.objects.find(o => o.kind === 'shape' && !o.locked && !o.hidden && !o.unplaced); Revival.selectOne(o.id); } }); await p.waitForTimeout(400);
    const s = (await st()).selectedIds; if (s.length === 1) { const x = (await flow(s[0])).x; await key('ArrowRight'); ok((await flow(s[0])).x === x + 1, '도형 1px 이동'); await key('Control+z'); ok((await flow(s[0])).x === x, '도형 이동 되돌림'); await none('도형은 예전처럼 선택 풀림(이번 판 범위 밖)'); } else ok(false, '도형 준비', JSON.stringify(s)); }

  // ── 7) 앱 안 설명서 ──
  { const t = await p.evaluate(() => { RvGuide.manual('chart'); return document.querySelector('#pcManualPane')?.textContent || ''; }); ok(/뒤에도 고른 흐름도와 칸이 그대로/.test(t), '분야별 설명서 8장에 안내'); await key('Escape'); }
  ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs));
  await b.close();

  // ── 8) 위 도구줄 1줄 + 여유 폭(1351~1499) · 그 밖 폭은 예전 여백 그대로 ──
  { const W = [1365, 1366, 1400, 1440, 1470, 1350, 1500], res = {};
    const one = async w => { const o = await open(file, { width: w, height: 768 }); res[w] = await o.p.evaluate(() => { const r = document.querySelector('.ribbon'), cs = getComputedStyle(r), k = [...r.children].filter(e => e.offsetParent), t = r.querySelector('.tool-btn'), need = k.reduce((a, e) => a + e.getBoundingClientRect().width, 0) + (k.length - 1) * parseFloat(cs.columnGap);
      return { rows: new Set(k.map(e => Math.round(e.getBoundingClientRect().top))).size, spare: Math.round(r.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight) - need), gap: cs.columnGap, min: getComputedStyle(t).minWidth, cut: [...r.querySelectorAll('.tool-btn')].filter(e => e.offsetParent && e.scrollWidth > e.clientWidth + 1).length }; }); await o.b.close(); };
    for (let i = 0; i < W.length; i += 3) await Promise.all(W.slice(i, i + 3).map(one));
    for (const w of W.slice(0, 5)) ok(res[w].rows === 1 && res[w].spare >= 12 && !res[w].cut, `${w}폭 도구줄 1줄·여유 12px 이상·글자 안 잘림`, JSON.stringify(res[w]));
    for (const w of [1350, 1500]) ok(res[w].gap === '8px' && res[w].min === '52px', `${w}폭 여백은 예전 그대로`, JSON.stringify(res[w])); }
  console.log(`== ${pass}/${pass + fail} 통과`); process.exit(fail ? 1 : 0);
})().catch(e => { console.log('FAIL 예외 ' + e.message); console.log(`== ${pass}/${pass + fail + 1} 통과`); process.exit(1); });
