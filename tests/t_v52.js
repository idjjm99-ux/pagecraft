// v12.52.0 시험(노드 Playwright): node tests/t_v52.js <PageCraft_v12.52.0_Lite.html>
// 장식선 색·빈 곳 붙여넣기·Esc 저장
const { chromium } = require('playwright'); const path = require('path'); const os = require('os');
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
  const goPage = async i => { await p.keyboard.press('Escape'); await p.locator('#pageList .page-row').nth(i).click({ position: { x: 60, y: 30 } }); await p.waitForTimeout(500); };
  const pageTab = async () => { await p.locator('#inspectorTabs [data-inspector-tab=page]').click(); await p.waitForTimeout(250); await p.evaluate(() => { const d = [...document.querySelectorAll('#inspector details.accordion')].find(x => /페이지 배경/.test(x.querySelector('summary')?.textContent || '')); if (d) d.open = true; }); };
  const setColor = (prop, v) => p.evaluate(([prop, v]) => { const el = document.querySelector(`#inspector input[data-prop=${prop}]`); if (!el) return false; el.value = v; el.dispatchEvent(new Event('change', { bubbles: true })); return true; }, [prop, v]);
  const decor = () => p.evaluate(() => { const svg = document.querySelector('#stageHost .rv-stage .rv-template-background svg'); const cs = e => getComputedStyle(e);
    const rule = [...svg.querySelectorAll('[data-pc-decor=rule]')].map(e => cs(e).stroke), acc = [...svg.querySelectorAll('[data-pc-decor=accent]')].map(e => e.tagName === 'rect' ? cs(e).fill : cs(e).stroke);
    const other = [...svg.querySelectorAll('line,polyline,rect')].filter(e => !e.dataset.pcDecor).map(e => e.tagName + ':' + (e.getAttribute('stroke') || '') + ':' + (e.getAttribute('fill') || '')).join('|');
    const band = document.querySelector('#stageHost .rv-stage .rv-card-top-band:not(.rv-corner-accent-surface)') || document.querySelector('#stageHost .rv-stage .rv-card-top-band .rv-corner-accent-paint'); const txt = document.querySelector('#stageHost .rv-stage .rv-text-content');
    return { rule, acc, other, band: band ? cs(band).backgroundColor : null, txt: txt ? cs(txt).color : null }; });
  const pg = () => p.evaluate(() => { const q = Revival.getCurrentPage(); return { r: q.decorRuleColor, a: q.decorAccentColor, hasR: 'decorRuleColor' in q, hasA: 'decorAccentColor' in q }; });

  // ── 1) 장식선 색 ──
  await goPage(0); await pageTab();
  const d0 = await decor();
  ok(await p.locator('#inspector input[data-prop=decorRuleColor]').count() === 1 && await p.locator('#inspector input[data-prop=decorAccentColor]').count() === 1, '페이지 배경: 구분선 색·강조 띠 색 칸');
  ok(await p.evaluate(() => { const b = document.querySelector('#inspector [data-action=pageToggleDecor]'), r = document.querySelector('#inspector input[data-prop=decorRuleColor]'); return !!(b && r && (b.compareDocumentPosition(r) & Node.DOCUMENT_POSITION_FOLLOWING)); }), '색 칸은 장식선 숨기기 아래');
  await setColor('decorRuleColor', '#ff0000'); await p.waitForTimeout(400);
  let d1 = await decor();
  ok(d1.rule.length >= 1 && d1.rule.every(c => c === 'rgb(255, 0, 0)'), '구분선 색 → 구분선만 빨강', JSON.stringify(d1.rule));
  ok(d1.txt === d0.txt && d1.other === d0.other, '글자색·다른 선 그대로');
  ok((await pg()).r === '#ff0000', '저장값 decorRuleColor');
  await pageTab(); await setColor('decorAccentColor', '#00ff00'); await p.waitForTimeout(400);
  d1 = await decor();
  ok(d1.acc.length >= 1 && d1.acc.every(c => c === 'rgb(0, 255, 0)'), '강조 띠 색 → 강조 선·띠 초록', JSON.stringify(d1.acc));
  ok(d1.band === null || d1.band === 'rgb(0, 255, 0)', '카드 윗줄 띠도 초록', String(d1.band));
  ok(d1.rule.every(c => c === 'rgb(255, 0, 0)') && d1.txt === d0.txt, '구분선 색·글자색 유지');
  { const th = await p.evaluate(() => { const s = document.querySelector('.page-row.active .rv-stage, #pageList .page-row:first-child .rv-stage'); const e = s?.querySelector('[data-pc-decor=rule]'); return e ? getComputedStyle(e).stroke : null; }); ok(th === 'rgb(255, 0, 0)', '썸네일도 같은 색', String(th)); }
  // 숨김과 함께
  await pageTab(); await p.click('#inspector [data-action=pageToggleDecor]'); await p.waitForTimeout(400); await pageTab();
  ok(await p.evaluate(() => document.querySelector('#inspector input[data-prop=decorRuleColor]').disabled && document.querySelector('#inspector input[data-prop=decorAccentColor]').disabled), '숨김 중: 색 칸 못 누름');
  ok(await p.evaluate(() => !document.querySelector('#stageHost [data-pc-decor]')), '숨김 중: 장식선 없음');
  await p.click('#inspector [data-action=pageToggleDecor]'); await p.waitForTimeout(400);
  ok((await decor()).rule.every(c => c === 'rgb(255, 0, 0)'), '다시 보이면 색 그대로');
  // 모든 페이지에 적용 → Ctrl+Z 한 번
  await pageTab(); await p.click('#inspector [data-action=pageDecorAll]'); await p.waitForTimeout(400);
  ok(await p.evaluate(() => Revival.getProject().pages.every(q => q.decorRuleColor === '#ff0000' && q.decorAccentColor === '#00ff00')), '모든 페이지에 적용');
  await p.keyboard.press('Escape'); await p.mouse.click(5, 300); await p.keyboard.press('Control+z'); await p.waitForTimeout(400);
  ok(await p.evaluate(() => Revival.getProject().pages.slice(1).every(q => !('decorRuleColor' in q) && !('decorAccentColor' in q)) && Revival.getProject().pages[0].decorRuleColor === '#ff0000'), 'Ctrl+Z 한 번 → 다른 페이지 원래대로');
  // 자동
  await pageTab(); await p.click('#inspector [data-action=pageDecorAuto][data-decor=rule]'); await p.waitForTimeout(400);
  { const q = await pg(), d = await decor(); ok(!q.hasR && q.a === '#00ff00', '구분선 [자동] → 필드 없음'); ok(d.rule.every((c, i) => c === d0.rule[i]), '구분선 원래 색', JSON.stringify([d.rule, d0.rule])); }
  // 설정 찾기
  { await p.fill('#pcFindInput', '구분선 색'); await p.waitForTimeout(400); const t = await p.evaluate(() => document.querySelector('#pcFindList')?.textContent || ''); ok(/장식선 색/.test(t), '설정 찾기: 구분선 색 → 장식선 색', t.slice(0, 80)); await p.fill('#pcFindInput', ''); await p.keyboard.press('Escape'); }
  // 저장 → 다시 열기
  await p.click('.pc-save-toggle');
  const [dl] = await Promise.all([p.waitForEvent('download', { timeout: 20000 }), p.click('#pcSavePanel [data-action=saveHTML]')]);
  const saved = path.join(os.tmpdir(), 'saved_v52.html'); await dl.saveAs(saved);
  ok(!p.errs.length, '오류 없음(장식선)', JSON.stringify(p.errs));
  await b.close();
  { const r = await open(saved); const q = await r.p.evaluate(() => Revival.getProject().pages.map(x => [x.decorRuleColor, x.decorAccentColor, 'decorRuleColor' in x]));
    ok(q[0][1] === '#00ff00' && !q[0][2] && q.slice(1).every(x => !x[2] && x[1] === undefined), '저장본: 값 유지·손대지 않은 페이지 필드 없음', JSON.stringify(q.slice(0, 3)));
    const st = await r.p.evaluate(() => { const e = document.querySelector('#stageHost [data-pc-decor=accent], #presentation [data-pc-decor=accent]'); return e ? (e.tagName === 'rect' ? getComputedStyle(e).fill : getComputedStyle(e).stroke) : null; });
    ok(st === 'rgb(0, 255, 0)', '저장본: 발표·편집 화면 강조 띠 색', String(st)); await r.b.close(); }

  // ── 2) 빈 곳 붙여넣기 ──
  let { b: b2, p: p2 } = await open(file);
  { const p = p2; const put = d => p.evaluate(async d => { const o = {}; for (const [k, v] of Object.entries(d)) o[k] = new Blob([v], { type: k }); await navigator.clipboard.write([new ClipboardItem(o)]); }, d);
    await p.locator('#pageList .page-row').last().click({ position: { x: 60, y: 30 } }); await p.waitForTimeout(500);
    const sb = await p.locator('#stageHost .rv-stage').boundingBox(); const k = sb.width / 1120; const at = (x, y) => [sb.x + x * k, sb.y + y * k];
    const blank = async () => { await p.keyboard.press('Escape'); await p.mouse.click(...at(1100, 770)); await p.keyboard.press('Escape'); await p.waitForTimeout(150); };
    const n = () => p.evaluate(() => Revival.getCurrentPage().objects.length);
    const last = () => p.evaluate(() => { const o = Revival.getCurrentPage().objects.at(-1); if (!o) return { kind: null, sel: [] }; return { kind: o.kind, text: o.text, x: o.x, y: o.y, w: o.w, h: o.h, cells: o.table?.cells, sel: Revival.getSelected() }; });
    // 글자
    await blank(); await put({ 'text/plain': '밖에서 복사한 글자' }); await p.mouse.move(...at(500, 400)); const n0 = await n(); await p.keyboard.press('Control+v'); await p.waitForTimeout(700);
    let L = await last(); ok(await n() === n0 + 1 && L.kind === 'text' && L.text === '밖에서 복사한 글자', '빈 곳 글자 → 새 글 상자(글 그대로)', JSON.stringify(L));
    ok(Math.abs(L.x + L.w / 2 - 500) < 40 && Math.abs(L.y + L.h / 2 - 400) < 40, '마우스 위치 가운데', JSON.stringify([L.x, L.y, L.w, L.h]));
    ok(await p.evaluate(() => !Revival.getState().editing) && L.sel.length === 1, '편집 아님·새 상자 골라짐');
    await p.keyboard.press('Control+z'); await p.waitForTimeout(400); ok(await n() === n0, 'Ctrl+Z 한 번 → 사라짐');
    // 여러 줄
    await blank(); await put({ 'text/plain': '첫 줄\n둘째 줄\n셋째 줄' }); await p.mouse.move(...at(500, 400)); await p.keyboard.press('Control+v'); await p.waitForTimeout(700);
    L = await last(); ok(L.kind === 'text' && L.text.split('\n').length === 3 && L.h >= 3 * 28 * 1.3, '여러 줄 → 줄바꿈 유지·높이', JSON.stringify([L.text, L.h]));
    await p.keyboard.press('Control+z'); await p.waitForTimeout(300);
    // 표
    await blank(); await put({ 'text/plain': '항목\t값\n가\t10\n나\t20', 'text/html': '<table><tr><td>항목</td><td>값</td></tr><tr><td>가</td><td>10</td></tr><tr><td>나</td><td>20</td></tr></table>' }); await p.mouse.move(...at(560, 400)); await p.keyboard.press('Control+v'); await p.waitForTimeout(800);
    L = await last(); ok(L.kind === 'table' && JSON.stringify(L.cells) === JSON.stringify([['항목', '값'], ['가', '10'], ['나', '20']]), '빈 곳 엑셀 칸 → 새 표 3×2', JSON.stringify(L.cells));
    ok(await p.locator(`#stageHost .rv-object[data-object-id="${L.sel[0]}"] td, #stageHost .rv-object[data-object-id="${L.sel[0]}"] [data-table-row]`).count() >= 6, '표 화면에 칸 6개');
    await p.keyboard.press('Control+z'); await p.waitForTimeout(400); ok(await n() === n0, '표 Ctrl+Z 한 번');
    // 너무 큰 표
    await blank(); await put({ 'text/plain': Array.from({ length: 16 }, (_, i) => 'a' + i + '\tb').join('\n') }); await p.keyboard.press('Control+v'); await p.waitForTimeout(600);
    ok(await n() === n0 && /15행/.test(await p.evaluate(() => (document.querySelector('#pcToast .pc-toast-tx')?.textContent || document.querySelector('#saveStatus')?.textContent || ''))), '16행 → 안내만, 문서 그대로');
    // 11열 → 안내만
    await blank(); await put({ 'text/plain': Array.from({ length: 11 }, (_, i) => 'c' + i).join('\t') }); await p.keyboard.press('Control+v'); await p.waitForTimeout(600);
    ok(await n() === n0 && /10열/.test(await p.evaluate(() => (document.querySelector('#pcToast .pc-toast-tx')?.textContent || document.querySelector('#saveStatus')?.textContent || ''))), '11열 → 안내만, 문서 그대로');
    // 탭 들여쓴 글(칸 수 제각각) → 표 아님, 글 상자(탭 그대로)
    await blank(); await put({ 'text/plain': 'function a() {\n\treturn 1;\n\t\tx();\n}' }); await p.keyboard.press('Control+v'); await p.waitForTimeout(600);
    L = await last(); ok(L.kind === 'text' && L.text.includes('\treturn 1;'), '탭 들여쓴 글 → 글 상자', JSON.stringify([L.kind, L.text]));
    await p.keyboard.press('Control+z'); await p.waitForTimeout(300);
    // 엑셀 서식(굵게·글자색·배경색) → 새 표에도
    await blank(); await put({ 'text/plain': '항목\t값\n가\t10', 'text/html': '<table><tr><td style="font-weight:700;background:#ffff00">항목</td><td style="color:#ff0000">값</td></tr><tr><td>가</td><td>10</td></tr></table>' }); await p.keyboard.press('Control+v'); await p.waitForTimeout(800);
    { const cs = await p.evaluate(() => Revival.getCurrentPage().objects.at(-1).table?.cellStyles || null); ok(cs && cs['0:0']?.bold && /ff/i.test(cs['0:0']?.fill || '') && /f00|ff0000|255, 0, 0/i.test(cs['0:1']?.textColor || ''), '새 표: 엑셀 서식 함께', JSON.stringify(cs)); }
    await p.keyboard.press('Control+z'); await p.waitForTimeout(300);
    // 기호 창 열린 채 Ctrl+V → 새 상자 안 만듦
    await blank(); await p.evaluate(() => Revival.makeObject('text')); await p.waitForTimeout(300); await p.keyboard.press('Escape'); await p.waitForTimeout(300); const nS = await n();
    if (!await p.locator('#quickBar [data-action=symbols]').isVisible()) { await p.click('#quickBar .rv-qb-more'); await p.waitForTimeout(300); } // v12.56: 기호 = 간편편집바 ⋯ 안
    await p.click('#quickBar [data-action=symbols]'); await p.waitForTimeout(400); await put({ 'text/plain': '팝업 뒤 글자' }); await p.keyboard.press('Control+v'); await p.waitForTimeout(500);
    ok(await n() === nS && await p.evaluate(() => !document.querySelector('#symbolPicker').hidden), '기호 창 열린 채 → 새 상자 안 만듦');
    await p.keyboard.press('Escape'); await p.waitForTimeout(200); await p.keyboard.press('Delete'); await p.waitForTimeout(300); ok(await n() === n0, '시험용 상자 지움');
    // 앱 개체 복사 우선순위
    const tid = await p.evaluate(() => Revival.getCurrentPage().objects[0]?.id);
    const ids0 = await p.evaluate(() => Revival.getCurrentPage().objects.map(o => o.id));
    if (tid) { await p.evaluate(id => Revival.selectOne(id), tid); await p.waitForTimeout(200); await p.keyboard.press('Control+c'); await p.waitForTimeout(300); await blank(); await p.mouse.move(...at(300, 300)); await p.keyboard.press('Control+v'); await p.waitForTimeout(700);
      L = await last(); ok(await n() === n0 + 1 && L.sel[0] && !ids0.includes(L.sel[0]) && L.text !== '밖에서 복사한 글자', '앱 개체 Ctrl+C → Ctrl+V = 개체', JSON.stringify([L.kind, L.text]));
      await p.keyboard.press('Control+z'); await p.waitForTimeout(300); }
    else { await p.evaluate(() => Revival.makeObject('shape')); await p.keyboard.press('Escape'); await p.waitForTimeout(200); await p.keyboard.press('Control+c'); await p.waitForTimeout(300); await blank(); await p.keyboard.press('Control+v'); await p.waitForTimeout(700); L = await last(); ok(L.kind === 'shape', '앱 개체 Ctrl+C → Ctrl+V = 개체', L.kind); }
    const n1 = await n(); await blank(); await put({ 'text/plain': '나중에 복사한 바깥 글자' }); await p.keyboard.press('Control+v'); await p.waitForTimeout(700);
    L = await last(); ok(await n() === n1 + 1 && L.kind === 'text' && L.text === '나중에 복사한 바깥 글자', '그 뒤 바깥 글자 복사 → 바깥 글자 우선', JSON.stringify([L.kind, L.text]));
    // [선택 복사] 단추 + 클립보드 쓰기 실패(권한 없음 등) → Ctrl+V는 복사한 개체(예전 바깥 글자 아님)
    { await put({ 'text/plain': '오래된 바깥 글자' }); await p.evaluate(() => { navigator.clipboard.writeText = () => Promise.reject(new Error('denied')); document.execCommand = () => false; });
      const sid = await p.evaluate(() => Revival.getCurrentPage().objects.at(-1).id); await p.evaluate(id => Revival.selectOne(id), sid); await p.waitForTimeout(200);
      await p.locator('#inspectorTabs button').first().click(); await p.waitForTimeout(200); await p.evaluate(() => { const d = [...document.querySelectorAll('#inspector details.accordion')].find(x => x.querySelector('[data-action=copySelection]')); if (d) d.open = true; });
      await p.click('#inspector [data-action=copySelection]'); await p.waitForTimeout(400); const nB = await n(); await blank(); await p.keyboard.press('Control+v'); await p.waitForTimeout(700);
      const LB = await last(); ok(await n() === nB + 1 && LB.text !== '오래된 바깥 글자', '단추 복사·클립보드 쓰기 실패 → Ctrl+V = 복사한 개체', JSON.stringify([LB.kind, LB.text])); }
    // 기존 동작 그대로: 표 고르고 붙여넣기, 글 편집 중 붙여넣기
    await p.locator('#pageList .page-row').nth(3).click({ position: { x: 60, y: 30 } }); await p.waitForTimeout(500);
    const tb = await p.evaluate(() => Revival.getCurrentPage().objects.find(o => o.kind === 'table')?.id); const nT = await n();
    await p.evaluate(id => Revival.selectOne(id), tb); await p.waitForTimeout(200); await put({ 'text/plain': 'X1\tX2' }); await p.keyboard.press('Control+v'); await p.waitForTimeout(600);
    ok(await n() === nT && await p.evaluate(id => JSON.stringify(Revival.getCurrentPage().objects.find(o => o.id === id).table.cells).includes('X1'), tb), '표 고른 상태: 칸에 채움(새 개체 없음)');
    await p.evaluate(() => Revival.makeObject('text')); await p.waitForTimeout(300); const nE = await n(); await put({ 'text/plain': 'EDITPASTE' }); await p.keyboard.press('Control+v'); await p.waitForTimeout(400); await p.keyboard.press('Control+Enter'); await p.waitForTimeout(300);
    ok(await n() === nE && await p.evaluate(() => Revival.getCurrentPage().objects.at(-1).text.includes('EDITPASTE')), '글 편집 중 붙여넣기: 그 상자 안');
    ok(!p.errs.length, '오류 없음(붙여넣기)', JSON.stringify(p.errs)); }
  await b2.close();

  // ── 3) Esc = 저장 후 편집 끝 ──
  let { b: b3, p: p3 } = await open(file);
  { const p = p3; await p.locator('#pageList .page-row').last().click({ position: { x: 60, y: 30 } }); await p.waitForTimeout(500);
    await p.evaluate(() => Revival.makeObject('text')); await p.waitForTimeout(300); const id = (await p.evaluate(() => Revival.getSelected()))[0];
    await p.keyboard.press('Control+a'); await p.keyboard.type('ESC저장'); await p.keyboard.press('Escape'); await p.waitForTimeout(400);
    const s = await p.evaluate(id => ({ t: Revival.getCurrentPage().objects.find(o => o.id === id)?.text, ed: Revival.getState().editing, sel: Revival.getSelected() }), id);
    ok(s.t === 'ESC저장' && !s.ed && s.sel.length === 1 && s.sel[0] === id, '글 상자 Esc → 저장·편집 끝·상자 골라짐', JSON.stringify(s));
    // 고친 글 → Esc → Ctrl+Z
    await p.dblclick(`#stageHost .rv-object[data-object-id="${id}"]`); await p.waitForTimeout(300); await p.keyboard.press('End'); await p.keyboard.type('!'); await p.keyboard.press('Escape'); await p.waitForTimeout(300);
    ok(await p.evaluate(id => Revival.getCurrentPage().objects.find(o => o.id === id).text, id) === 'ESC저장!', '고친 글 Esc → 저장');
    await p.keyboard.press('Control+z'); await p.waitForTimeout(300);
    ok(await p.evaluate(id => Revival.getCurrentPage().objects.find(o => o.id === id)?.text, id) === 'ESC저장', 'Ctrl+Z → 고치기 전');
    // 한글 조합 중 Esc는 무시
    await p.dblclick(`#stageHost .rv-object[data-object-id="${id}"]`); await p.waitForTimeout(300);
    await p.evaluate(() => document.activeElement.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true, cancelable: true, isComposing: true })));
    await p.waitForTimeout(200); ok(await p.evaluate(() => !!Revival.getState().editing), '조합 중 Esc → 편집 계속');
    await p.keyboard.press('Escape'); await p.waitForTimeout(200);
    // 새 상자 만들자마자 Esc → 기본 글 그대로 남음(버리지 않음), 편집 끝
    { const nb = await p.evaluate(() => Revival.getCurrentPage().objects.length); await p.evaluate(() => Revival.makeObject('text')); await p.waitForTimeout(300); await p.keyboard.press('Escape'); await p.waitForTimeout(300);
      ok(await p.evaluate(() => Revival.getCurrentPage().objects.length) === nb + 1 && await p.evaluate(() => !Revival.getState().editing), '새 상자 바로 Esc → 상자 남고 편집 끝'); await p.keyboard.press('Delete'); await p.waitForTimeout(300); }
    // keyCode 229(입력기 처리 중) Esc도 무시
    await p.dblclick(`#stageHost .rv-object[data-object-id="${id}"]`); await p.waitForTimeout(300);
    await p.evaluate(() => { const e = new KeyboardEvent('keydown', { key: 'Escape', bubbles: true, cancelable: true }); Object.defineProperty(e, 'keyCode', { get: () => 229 }); document.activeElement.dispatchEvent(e); });
    await p.waitForTimeout(200); ok(await p.evaluate(() => !!Revival.getState().editing), 'keyCode 229 Esc → 편집 계속');
    await p.keyboard.press('Escape'); await p.waitForTimeout(200);
    // 표 칸
    await p.locator('#pageList .page-row').nth(3).click({ position: { x: 60, y: 30 } }); await p.waitForTimeout(500);
    const tb = await p.evaluate(() => Revival.getCurrentPage().objects.find(o => o.kind === 'table')?.id);
    const cell = p.locator(`#stageHost .rv-object[data-object-id="${tb}"] [data-table-row="1"][data-table-col="1"]`).first();
    await p.evaluate(id => Revival.selectOne(id), tb); await p.waitForTimeout(200); await cell.dblclick(); await p.waitForTimeout(300); await p.evaluate(() => getSelection().selectAllChildren(document.activeElement)); await p.keyboard.type('셀ESC'); await p.keyboard.press('Escape'); await p.waitForTimeout(400);
    { const v = await p.evaluate(id => Revival.getCurrentPage().objects.find(o => o.id === id).table.cells[1][1], tb); ok(v === '셀ESC', '표 칸 Esc → 저장', JSON.stringify(v)); }
    // 흐름도 칸
    await p.locator('#pageList .page-row').nth(6).click({ position: { x: 60, y: 30 } }); await p.waitForTimeout(500);
    const fl = await p.evaluate(() => Revival.getCurrentPage().objects.find(o => o.kind === 'flow')?.id);
    const node = p.locator(`#stageHost .rv-object[data-object-id="${fl}"] .rv-flow-node`).nth(1);
    if (await node.count()) { await node.click(); await p.waitForTimeout(250); await node.click(); await p.waitForTimeout(250); await p.keyboard.press('Enter'); await p.waitForTimeout(300); await p.keyboard.press('Control+a'); await p.keyboard.type('흐름ESC'); await p.keyboard.press('Escape'); await p.waitForTimeout(400);
      ok(await p.evaluate(id => JSON.stringify(Revival.getCurrentPage().objects.find(o => o.id === id).flow).includes('흐름ESC'), fl), '흐름도 칸 Esc → 저장'); }
    else ok(false, '흐름도 칸 찾기');
    // 단축키 표 문구
    ok(await p.evaluate(() => Revival.keymap().some(k => k.when === '표 셀' && /편집 끝\(저장\)/.test(k.does)) && Revival.keymap().some(k => /빈 곳/.test(k.does))), '단축키 표 문구');
    ok(!p.errs.length, '오류 없음(Esc)', JSON.stringify(p.errs)); }
  await b3.close();
  console.log(`== ${pass}/${pass + fail} 통과`); process.exit(fail ? 1 : 0);
})().catch(e => { console.log('FAIL 예외 ' + e.message); console.log(`== ${pass}/${pass + fail + 1} 통과`); process.exit(1); });
