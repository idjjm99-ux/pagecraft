// v12.67.0 시험(노드 Playwright): node tests/t_v67.js <PageCraft_v12.67.0_Lite.html>
// 표 칸 맞춤·표 높이 자동·발표 넘김 키·숫자 배지 숨김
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
  const tbl = await p.evaluate(() => { const P = Revival.getProject(); for (const g of P.pages) { const o = g.objects.find(o => o.kind === 'table' && !o.hidden && !o.unplaced); if (o) { Revival.go(g.id); return { page: g.id, id: o.id, h: o.h, rows: o.table.rowHeights, ncol: o.table.cells[0].length, nrow: o.table.cells.length }; } } });
  await p.waitForTimeout(400);
  const T = () => p.evaluate(id => { const o = Revival.getCurrentPage().objects.find(o => o.id === id); return JSON.parse(JSON.stringify(o)); }, tbl.id);
  const cellEl = (r, c) => `#stageHost .rv-object[data-object-id="${tbl.id}"] [data-table-row="${r}"][data-table-col="${c}"]`;
  const td = (r, c) => p.evaluate(s => { const e = document.querySelector(s), cs = getComputedStyle(e); return { ta: cs.textAlign, va: cs.verticalAlign, wb: cs.wordBreak, h: e.getBoundingClientRect().height }; }, cellEl(r, c));
  const toast = () => p.evaluate(() => document.querySelector('#pcToast')?.textContent || '');
  const before0 = await T();
  ok(!Object.values(before0.table.cellStyles || {}).some(s => 'alignH' in s || 'alignV' in s), '옛 표: 맞춤 값 없음(그대로)');

  // ── 1) 표 칸 글자 맞춤 ──
  await p.click(cellEl(1, 1)); await p.waitForTimeout(300);
  { const n = await p.locator('#inspector .pc-cell-align button[data-action=pcTableAlign]').count(); ok(n === 6, '상세 설정: 가로 3 · 세로 3 맞춤 단추', n); }
  ok(await p.evaluate(() => [...document.querySelectorAll('#inspector .pc-cell-align [aria-pressed=true]')].map(b => b.dataset.alignValue).join() === 'center,middle'), '처음 눌림 = 가운데·가운데');
  await p.click('#inspector .pc-cell-align [data-align-value=right]'); await p.waitForTimeout(300);
  await p.click('#inspector .pc-cell-align [data-align-value=bottom]'); await p.waitForTimeout(300);
  { const c = await td(1, 1), o = await T(); ok(c.ta === 'right' && c.va === 'bottom', '고른 칸 화면: 오른쪽·아래', JSON.stringify(c)); ok(o.table.cellStyles['1:1'].alignH === 'right' && o.table.cellStyles['1:1'].alignV === 'bottom', '저장: alignH·alignV'); 
    const other = await td(1, 0); ok(other.ta === 'center' && other.va === 'middle', '다른 칸은 그대로 가운데', JSON.stringify(other)); }
  ok(await p.evaluate(() => [...document.querySelectorAll('#inspector .pc-cell-align [aria-pressed=true]')].map(b => b.dataset.alignValue).join() === 'right,bottom'), '눌림 표시 = 오른쪽·아래');
  // 간편바 맞춤 단추도 칸에
  { const q = await p.evaluate(() => ({ n: document.querySelectorAll('#quickBar .pc-qalign-group [data-action^=textAlign]').length, pr: document.querySelector('#quickBar [data-action=textAlignRight]')?.getAttribute('aria-pressed') })); ok(q.n === 3 && q.pr === 'true', '표 간편바: 맞춤 단추 3개 · 오른쪽 눌림', JSON.stringify(q)); }
  await p.click('#quickBar [data-action=textAlignLeft]'); await p.waitForTimeout(300);
  ok((await td(1, 1)).ta === 'left' && (await T()).table.cellStyles['1:1'].alignH === 'left', '간편바 왼쪽 → 고른 칸 왼쪽');
  // 가운데로 되돌리면 저장 안 함
  await p.click('#inspector .pc-cell-align [data-align-value=center]'); await p.waitForTimeout(250);
  await p.click('#inspector .pc-cell-align [data-align-value=middle]'); await p.waitForTimeout(250);
  { const s = (await T()).table.cellStyles['1:1'] || {}; ok(!('alignH' in s) && !('alignV' in s), '가운데로 되돌리면 맞춤 값 지움(기본값 저장 안 함)', JSON.stringify(s)); }
  // Ctrl+R / Ctrl+E: 고른 칸
  await p.click(cellEl(2, 1)); await p.waitForTimeout(250); await p.keyboard.press('Control+r'); await p.waitForTimeout(300);
  ok((await T()).table.cellStyles['2:1']?.alignH === 'right' && (await td(2, 1)).ta === 'right', 'Ctrl+R → 고른 칸 오른쪽');
  // 칸 편집 중 Ctrl+E: 맞춤 + 편집 계속
  await p.dblclick(cellEl(2, 1)); await p.waitForTimeout(250); await p.keyboard.type('가'); await p.keyboard.press('Control+e'); await p.waitForTimeout(400);
  { const r = await p.evaluate(s => ({ ed: document.querySelector(s)?.contentEditable, a: document.activeElement?.matches?.(s) }), cellEl(2, 1)); const o = await T();
    ok(!o.table.cellStyles['2:1']?.alignH && /가$/.test(o.table.cells[2][1]), '칸 편집 중 Ctrl+E → 가운데(값 지움) · 친 글자 저장', JSON.stringify(o.table.cellStyles['2:1'])); ok(r.ed === 'true' && r.a, '맞춘 뒤 칸 편집 이어짐', JSON.stringify(r)); }
  await p.keyboard.press('Escape'); await p.waitForTimeout(250); await p.keyboard.press('Control+z'); await p.waitForTimeout(250); await p.keyboard.press('Control+z'); await p.waitForTimeout(250);
  // 칸 안 고르고 표만 고름 → 표 전체
  await p.evaluate(() => { document.activeElement?.blur?.(); }); await p.mouse.click(5, 300); await p.waitForTimeout(200);
  await p.evaluate(id => Revival.selectOne(id), tbl.id); await p.waitForTimeout(300);
  if (!(await p.evaluate(() => Revival.tableCellSelection()))) { await p.keyboard.press('Control+r'); await p.waitForTimeout(300);
    const o = await T(); let all = true; for (let r = 0; r < o.table.cells.length; r++) for (let c = 0; c < o.table.cells[0].length; c++) if (o.table.cellStyles[r + ':' + c]?.alignH !== 'right') all = false;
    ok(all, '칸 안 고르면 표 전체 오른쪽'); await p.keyboard.press('Control+z'); await p.waitForTimeout(300); }
  else ok(true, '(표만 고른 상태 못 만듦 — 건너뜀)');
  // 저장 → 다시 불러오기에서 유지
  await p.click(cellEl(1, 2)); await p.waitForTimeout(200); await p.click('#inspector .pc-cell-align [data-align-value=top]'); await p.waitForTimeout(300);
  { const raw = await p.evaluate(() => JSON.stringify(Revival.getProject())); await p.evaluate(r => Revival.importProject(JSON.parse(r)), raw); await p.waitForTimeout(500); await p.evaluate(id => Revival.go(id), tbl.page); await p.waitForTimeout(300);
    ok((await T()).table.cellStyles['1:2']?.alignV === 'top' && (await td(1, 2)).va === 'top', '다시 불러와도 위 맞춤 유지'); }
  await p.keyboard.press('Control+z'); await p.waitForTimeout(300);

  // ── 3) 표 칸 한글 단어 단위 ──
  ok((await td(1, 1)).wb === 'keep-all', '표 칸 word-break = keep-all');

  // ── 2) 표 높이 자동 ──
  const t0 = await T(); const px0 = t0.table.rowHeights.map(x => x / 100 * t0.h);
  ok(Math.abs(t0.h - tbl.h) < 0.5, '열기만 하면 표 높이 그대로', t0.h + ' / ' + tbl.h);
  await p.dblclick(cellEl(1, 1)); await p.waitForTimeout(250);
  await p.keyboard.press('End'); for (let i = 0; i < 5; i++) { await p.keyboard.press('Enter'); await p.keyboard.type('줄 ' + (i + 1)); } await p.waitForTimeout(250);
  { const r = await p.evaluate(id => { const h = document.querySelector(`#stageHost .rv-object[data-object-id="${id}"]`), t = h.querySelector(':scope > .rv-data-table'), k = h.getBoundingClientRect().width / h.offsetWidth; return { host: h.offsetHeight, table: t.getBoundingClientRect().height / k, rows: [...t.rows].map(tr => tr.getBoundingClientRect().height / k) }; }, tbl.id);
    ok(r.host > t0.h + 20, '편집 중: 표 틀이 바로 늘어남', r.host + ' > ' + t0.h); ok(Math.abs(r.table - r.host) <= 2, '편집 중: 틀 높이 = 표 실제 높이(밖으로 안 넘침)', r.table.toFixed(1) + ' / ' + r.host);
    ok(r.rows.every((h, i) => i === 1 || Math.abs(h - px0[i]) <= 2), '편집 중: 다른 줄 높이 그대로(안 눌림)', r.rows.map(x => x.toFixed(0)).join() + ' / ' + px0.map(x => x.toFixed(0)).join()); }
  await p.keyboard.press('Escape'); await p.waitForTimeout(400);
  const t1 = await T(); const px1 = t1.table.rowHeights.map(x => x / 100 * t1.h);
  ok(t1.h > t0.h + 20 && /줄 5/.test(t1.table.cells[1][1]), '편집 끝: 표 높이 저장됨', t0.h + ' → ' + t1.h);
  ok(px1.every((h, i) => i === 1 || Math.abs(h - px0[i]) <= 1.5), '편집 끝: 다른 줄 높이 그대로', px1.map(x => x.toFixed(0)).join());
  { const r = await p.evaluate(id => { const h = document.querySelector(`#stageHost .rv-object[data-object-id="${id}"]`), t = h.querySelector(':scope > .rv-data-table'), k = h.getBoundingClientRect().width / h.offsetWidth; return [h.offsetHeight, t.getBoundingClientRect().height / k]; }, tbl.id); ok(Math.abs(r[0] - r[1]) <= 2, '다시 그린 뒤도 틀 = 표 크기', r.join(' / ')); }
  await p.keyboard.press('Control+z'); await p.waitForTimeout(400);
  { const o = await T(); ok(Math.abs(o.h - t0.h) < 0.5 && !/줄 5/.test(o.table.cells[1][1]), '되돌리기 한 번 → 글·높이 함께 원래대로', o.h); }
  // 짧게 고치면 높이 그대로
  await p.dblclick(cellEl(1, 0)); await p.waitForTimeout(200); await p.keyboard.press('End'); await p.keyboard.type('a'); await p.keyboard.press('Escape'); await p.waitForTimeout(400);
  { const o = await T(); ok(Math.abs(o.h - t0.h) < 0.5, '짧은 글 고침 → 높이 그대로', o.h); }
  await p.keyboard.press('Control+z'); await p.waitForTimeout(300);
  // 편집 중 지우면 다시 줄어듦(편집 시작 높이까지)
  await p.dblclick(cellEl(1, 1)); await p.waitForTimeout(200); await p.keyboard.press('End');
  for (let i = 0; i < 4; i++) { await p.keyboard.press('Enter'); await p.keyboard.type('x'); } for (let i = 0; i < 8; i++) await p.keyboard.press('Backspace'); await p.waitForTimeout(200);
  { const h = await p.evaluate(id => document.querySelector(`#stageHost .rv-object[data-object-id="${id}"]`).offsetHeight, tbl.id); ok(Math.abs(h - t0.h) <= 1, '편집 중 지우면 틀도 원래 높이로', h + ' / ' + t0.h); }
  await p.keyboard.press('Escape'); await p.waitForTimeout(300);
  // Tab으로 다음 칸 넘어가도 높이 저장 · 다음 칸 편집 이어짐
  await p.dblclick(cellEl(1, 1)); await p.waitForTimeout(200); await p.keyboard.press('End'); for (let i = 0; i < 4; i++) { await p.keyboard.press('Enter'); await p.keyboard.type('t' + i); } await p.keyboard.press('Tab'); await p.waitForTimeout(400);
  { const o = await T(), ed = await p.evaluate(s => document.querySelector(s)?.contentEditable, cellEl(1, 2)); ok(o.h > t0.h + 20 && /t3/.test(o.table.cells[1][1]) && ed === 'true', 'Tab → 높이 저장 · 다음 칸 편집 중', o.h + ' · ' + ed); }
  await p.keyboard.press('Escape'); await p.waitForTimeout(300); await p.keyboard.press('Control+z'); await p.waitForTimeout(400);
  ok(Math.abs((await T()).h - t0.h) < 0.5, 'Tab 경우도 되돌리기 한 번에 원래 높이');
  // 많이 늘면 알림(페이지 아래로 넘침)
  await p.dblclick(cellEl(1, 1)); await p.waitForTimeout(200); await p.keyboard.press('End'); for (let i = 0; i < 24; i++) await p.keyboard.press('Enter'); await p.keyboard.type('끝'); await p.keyboard.press('Escape'); await p.waitForTimeout(500);
  { const o = await T(), m = await toast(); ok(o.y + o.h > 790 && /페이지 아래로 넘칩니다|겹칩니다/.test(m), '넘치거나 겹치면 알림', m); }
  await p.keyboard.press('Control+z'); await p.waitForTimeout(400);
  // 글자 크게 → 높이도
  await p.click(cellEl(1, 1)); await p.waitForTimeout(250);
  await p.fill('#quickBar input[data-table-quick=fontSize]', '44'); await p.locator('#quickBar input[data-table-quick=fontSize]').dispatchEvent('change'); await p.waitForTimeout(500);
  { const o = await T(), r = await p.evaluate(id => { const h = document.querySelector(`#stageHost .rv-object[data-object-id="${id}"]`), t = h.querySelector(':scope > .rv-data-table'), k = h.getBoundingClientRect().width / h.offsetWidth; return [h.offsetHeight, t.getBoundingClientRect().height / k]; }, tbl.id);
    ok(o.table.cellStyles['1:1']?.fontSize === 44 && Math.abs(r[0] - r[1]) <= 2, '칸 글자 크기 44 → 틀이 표에 맞음', o.h + ' · ' + r.join(' / ')); }
  await p.keyboard.press('Control+z'); await p.waitForTimeout(300);
  ok(Math.abs((await T()).h - t0.h) < 0.5, '되돌리면 높이 원래대로');
  await p.mouse.click(5, 300); await p.waitForTimeout(200);

  // ── 4) 발표 넘기기(연결 없는 예시 문서) ──
  const P = await p.evaluate(() => Revival.getProject().pages.map(p => p.id)); const at = () => p.evaluate(() => Revival.navigationSnapshot().presentId);
  const idx = async () => P.indexOf(await at());
  await p.evaluate(id => Revival.startPresentation(id), P[0]); await p.waitForTimeout(900);
  const seq = [['Space', 1], ['Enter', 2], ['PageDown', 3], ['KeyN', 4], ['ArrowDown', 5], ['ArrowRight', 6]];
  for (const [k, want] of seq) { await p.keyboard.press(k === 'KeyN' ? 'n' : k); await p.waitForTimeout(650); ok(await idx() === want, '다음: ' + k, await idx()); }
  { const bb = await p.locator('#presentationViewport').boundingBox(); await p.mouse.click(bb.x + 8, bb.y + bb.height - 8); await p.waitForTimeout(650); ok(await idx() === 7, '다음: 빈 곳 클릭', await idx()); }
  { const bb = await p.locator('#presentationViewport').boundingBox(); await p.mouse.move(bb.x + bb.width / 2, bb.y + bb.height / 2);
    for (let i = 0; i < 8; i++) { await p.mouse.wheel(0, 60); await p.waitForTimeout(25); } await p.waitForTimeout(650); ok(await idx() === 8, '다음: 휠 아래(빠르게 여러 번 = 한 쪽)', await idx()); }
  for (const [k, want] of [['Backspace', 7], ['p', 6], ['PageUp', 5], ['ArrowUp', 4], ['ArrowLeft', 3]]) { await p.keyboard.press(k); await p.waitForTimeout(650); ok(await idx() === want, '이전: ' + k, await idx()); }
  await p.waitForTimeout(400); await p.mouse.wheel(0, -120); await p.waitForTimeout(650); ok(await idx() === 2, '이전: 휠 위', await idx());
  await p.keyboard.press('End'); await p.waitForTimeout(650); ok(await idx() === P.length - 1, 'End → 끝 쪽');
  await p.keyboard.press('Home'); await p.waitForTimeout(650); ok(await idx() === 0, 'Home → 처음 쪽');
  // 한글 입력 상태(키 값 ㅜ, 코드 KeyN)
  await p.evaluate(() => document.dispatchEvent(new KeyboardEvent('keydown', { key: 'ㅜ', code: 'KeyN', bubbles: true, cancelable: true }))); await p.waitForTimeout(650); ok(await idx() === 1, '한글 상태 N(ㅜ) → 다음');
  // 번호 + Enter (v12.74부터 번호만 눌러도 넘어감: 뒤에 숫자가 더 올 수 있는 1은 0.6초 기다림)
  await p.keyboard.press('1'); await p.waitForTimeout(150);
  { const m = await p.evaluate(() => document.querySelector('#pcGoto')?.textContent || ''); ok(/1쪽으로/.test(m), '번호 치면 안내', m); ok(await idx() === 1, '기다리는 동안은 안 넘어감'); }
  await p.keyboard.press('Escape'); await p.keyboard.press('5'); await p.keyboard.press('Enter'); await p.waitForTimeout(650); ok(await idx() === 4, '5 + Enter → 5쪽', await idx());
  await p.keyboard.press('1'); await p.keyboard.press('0'); await p.keyboard.press('Enter'); await p.waitForTimeout(650); ok(await idx() === 9, '10 + Enter → 10쪽', await idx());
  await p.keyboard.press('1'); await p.keyboard.press('9'); await p.keyboard.press('Enter'); await p.waitForTimeout(200);
  { const m = await p.evaluate(() => document.querySelector('#pcGoto')?.textContent || ''); ok(/없습니다/.test(m) && await idx() === 9, '없는 쪽 → 안내만', m); }
  await p.waitForTimeout(1900);
  await p.keyboard.press('1'); await p.keyboard.press('Escape'); await p.waitForTimeout(300);
  ok(await p.evaluate(() => !document.querySelector('#presentation').hidden && !document.querySelector('#pcGoto')), '번호 치던 중 Esc → 번호만 지움(발표 계속)');
  // 마우스로 누른 도구 단추에 포커스가 남아도 Space = 다음 한 쪽
  { const i0 = await idx(); await p.click('#presentation [data-action=prevSlide]'); await p.waitForTimeout(650); await p.keyboard.press('Space'); await p.waitForTimeout(650); ok(await idx() === i0, '도구 단추 누른 뒤 Space → 다음 한 쪽(단추 다시 안 눌림)', i0 + ' → ' + (await idx())); }
  ok(await p.evaluate(() => !document.querySelector('#presentation').hidden), '아직 발표 중');
  // 키보드로 고른 단추(Tab 등)는 Enter = 그 단추 실행
  await p.evaluate(() => document.querySelector('#presentation [data-action=firstSlide]').focus()); await p.keyboard.press('Enter'); await p.waitForTimeout(650);
  ok(await idx() === 0, '키보드로 고른 [처음으로] + Enter → 단추대로 처음 쪽', await idx());
  await p.keyboard.press('Escape'); await p.waitForTimeout(600);
  ok(await p.evaluate(() => document.querySelector('#presentation').hidden), 'Esc → 발표 끝');

  // ── 목차 연결 문서: ↑↓는 연결대로 · 숫자 = 카드 · 배지 ──
  await p.evaluate(() => { const pr = Revival.getProject(), P = pr.pages; const card = (id, x, to) => ({ ...JSON.parse(JSON.stringify(P[0].objects.find(o => o.kind === 'shape') || P[1].objects.find(o => o.kind === 'shape'))), id, x, y: 300, w: 220, h: 140, linkTo: to, locked: false, hidden: false, unplaced: false, text: '카드', role: undefined, z: 900 });
    P[0].objects.push(card('hubA', 120, P[1].id), card('hubB', 420, P[2].id)); P[1].objects.push(card('chA', 120, P[3].id), card('chB', 420, P[4].id)); Revival.importProject(pr); });
  await p.waitForTimeout(600);
  const P2 = await p.evaluate(() => Revival.getProject().pages.map(p => p.id)); const idx2 = async () => P2.indexOf(await at());
  ok(await p.evaluate(() => Revival.navigationSnapshot().parent.length) >= 4, '연결 문서 만듦');
  // 배지: 편집 화면 - 평소 숨김, 고르면 보임
  await p.evaluate(id => Revival.go(id), P2[0]); await p.waitForTimeout(400);
  { const r = await p.evaluate(() => [...document.querySelectorAll('#stageHost .rv-navigation-number')].map(b => ({ op: getComputedStyle(b).opacity, tip: b.dataset.tip }))); ok(r.length === 2 && r.every(x => x.op === '0'), '편집 화면 배지: 평소 안 보임', JSON.stringify(r)); ok(/발표 중 숫자키 1 →/.test(r[0]?.tip || ''), '배지 풍선말 문구', r[0]?.tip); }
  await p.evaluate(() => Revival.selectOne('hubA')); await p.waitForTimeout(400);
  { const r = await p.evaluate(() => [...document.querySelectorAll('#stageHost .rv-navigation-number')].map(b => getComputedStyle(b).opacity)); ok(r[0] === '1' && r[1] === '0', '연결 개체 고르면 그 배지만 보임', r.join()); }
  { const bb = await p.locator('#stageHost .rv-object[data-object-id="hubB"]').boundingBox(); await p.mouse.move(bb.x + bb.width / 2, bb.y + bb.height / 2); await p.waitForTimeout(400);
    const r = await p.evaluate(() => [...document.querySelectorAll('#stageHost .rv-navigation-number')].map(b => getComputedStyle(b).opacity)); ok(r[1] === '1', '마우스 올리면 보임', r.join());
    await p.mouse.move(3, 3); await p.waitForTimeout(400); const r2 = await p.evaluate(() => [...document.querySelectorAll('#stageHost .rv-navigation-number')].map(b => getComputedStyle(b).opacity)); ok(r2[1] === '0', '마우스 떼면 다시 숨김', r2.join()); }
  await p.mouse.click(5, 300); await p.waitForTimeout(200);
  await p.evaluate(id => Revival.startPresentation(id), P2[0]); await p.waitForTimeout(900);
  ok(await p.evaluate(() => document.querySelectorAll('#presentationViewport .rv-navigation-number').length === 0), '발표(청중) 화면: 숫자 배지 없음');
  await p.keyboard.press('Space'); await p.waitForTimeout(500); ok(await idx2() === 0, '목차 쪽 Space → 그대로(카드로 이동)');
  await p.keyboard.press('ArrowDown'); await p.waitForTimeout(650); ok(await idx2() === 1, '↓ → 첫 카드 쪽', await idx2());
  await p.keyboard.press('ArrowUp'); await p.waitForTimeout(650); ok(await idx2() === 0, '↑ → 위 단계', await idx2());
  await p.keyboard.press('2'); await p.waitForTimeout(650); ok(await idx2() === 2, '카드 있는 쪽 숫자 2 → 둘째 카드 바로', await idx2());
  await p.keyboard.press('0'); await p.waitForTimeout(650); ok(await idx2() === 0, '0 → 처음', await idx2());
  await p.keyboard.press('1'); await p.waitForTimeout(900); await p.keyboard.press('1'); await p.waitForTimeout(900); ok(await idx2() === 3, '장 안 카드로 내려감', await idx2());
  await p.keyboard.press('Space'); await p.waitForTimeout(650); ok(await idx2() === 4, '같은 장 안 Space → 다음', await idx2());
  await p.keyboard.press('Backspace'); await p.waitForTimeout(650); ok(await idx2() === 3, '같은 장 안 Backspace → 이전', await idx2());
  // 발표자 보기 창: 배지 보임 · 같은 넘김 키
  await p.keyboard.press('0'); await p.waitForTimeout(650);
  { const [pv] = await Promise.all([p.context().waitForEvent('page', { timeout: 5000 }).catch(() => null), p.click('#presentation [data-action=presenterView]')]);
    if (pv) { await pv.waitForTimeout(800); ok(await pv.evaluate(() => document.querySelectorAll('#pvCur .rv-navigation-number').length) === 2, '발표자 보기 창: 배지 보임');
      await pv.keyboard.press('ArrowDown'); await p.waitForTimeout(650); ok(await idx2() === 1, '발표자 보기 창 ↓ → 첫 카드', await idx2());
      await pv.keyboard.press('PageUp'); await p.waitForTimeout(400); await pv.close(); }
    else ok(false, '발표자 보기 창 안 열림'); }
  await p.keyboard.press('Escape'); await p.waitForTimeout(500);
  // 단축키 표
  { const km = await p.evaluate(() => Revival.keymap().filter(k => k.when === '발표').map(k => k.keys).join(' | ')); ok(/Space/.test(km) && /PageDown/.test(km) && /Home/.test(km) && /번호\+Enter/.test(km), '단축키 표: 발표 넘김 키', km); }
  ok(await p.evaluate(() => Revival.keymap().some(k => k.when.includes('발표자 보기'))), '단축키 표: 발표자 보기 창 줄 유지');
  ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs));
  await b.close();
  console.log(`== ${pass}/${pass + fail} 통과`); process.exit(fail ? 1 : 0);
})().catch(e => { console.log('FAIL 예외 ' + e.message); console.log(`== ${pass}/${pass + fail + 1} 통과`); process.exit(1); });
