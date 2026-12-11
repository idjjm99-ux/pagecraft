// v12.51.0 시험(노드 Playwright): node tests/t_v51.js <PageCraft_v12.51.0_Lite.html>
// UI 지침 5종: 토스트·툴팁·복사 피드백·토글 스위치·세그먼트 컨트롤
const { chromium } = require('playwright'); const path = require('path');
let pass = 0, fail = 0;
const ok = (c, m, x = '') => { c ? pass++ : fail++; console.log((c ? 'PASS ' : 'FAIL ') + m + ' ' + (x || '')); };
const file = path.resolve(process.argv[2]);
async function open(f, vp = { width: 1500, height: 950 }) {
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: vp, acceptDownloads: true });
  await ctx.grantPermissions(['clipboard-read', 'clipboard-write']);
  const p = await ctx.newPage(); p.errs = []; p.on('pageerror', e => p.errs.push(e.message)); p.on('dialog', d => d.accept());
  await p.goto('file://' + f); await p.waitForTimeout(1500);
  if (await p.locator('#presentation').isVisible()) { await p.locator('#presentation button', { hasText: '편집' }).first().click(); await p.waitForTimeout(1200); } // v12.51: 처음 받은 파일은 편집 화면으로 시작
  await p.addStyleTag({ content: '.rv-guide{display:none!important;pointer-events:none!important}' });
  await p.keyboard.press('Escape'); await p.waitForTimeout(300);
  return { b, ctx, p };
}
// 버전: 파일 이름의 버전(없으면 앱 자신)과 BUILD_VERSION·서명이 같은지
const pcVer = async (p, file) => { const bv = await p.evaluate(() => Revival.buildVersion()), v = (path.basename(file).match(/v(\d+\.\d+\.\d+)/) || [])[1] || (bv.match(/v(\d+\.\d+\.\d+)/) || [])[1], sig = await p.locator('#rv-app-signature').textContent(); return { v, bv, sig, okV: bv.startsWith('PageCraft v' + v), okSig: sig.includes('v' + v) }; };
(async () => {
  const { b, p } = await open(file);
  { const r = await pcVer(p, file); ok(r.okV, '버전 = 파일 이름 v' + r.v, r.bv); ok(r.okSig, '서명 버전', r.sig); }
  const tipOf = () => p.evaluate(() => { const t = document.querySelector('.pc-tip.is-in'); if (!t) return null; const r = t.getBoundingClientRect(); return { text: t.textContent, kbd: [...t.querySelectorAll('kbd')].map(k => k.textContent), r: { l: r.left, t: r.top, rt: r.right, b: r.bottom }, vw: innerWidth, vh: innerHeight }; });
  const toastOf = () => p.evaluate(() => { const t = document.getElementById('pcToast'); if (!t) return null; const r = t.getBoundingClientRect(), v = document.getElementById('stageViewport').getBoundingClientRect(), cs = getComputedStyle(t); return { n: document.querySelectorAll('#pcToast').length, on: t.classList.contains('is-in'), kind: t.dataset.kind, copy: t.classList.contains('pc-toast-copy'), draw: !!t.querySelector('.pc-draw'), text: t.textContent, role: t.getAttribute('role'), live: t.getAttribute('aria-live'), pe: cs.pointerEvents, cx: r.left + r.width / 2, vcx: v.left + v.width / 2, b: r.bottom, vb: v.bottom, w: r.width }; });
  // ── #28 토스트 · #31 복사 피드백 ──
  await p.locator('#stageHost .rv-object').nth(2).click(); await p.waitForTimeout(400);
  await p.keyboard.press('Control+c'); await p.waitForTimeout(500);
  let t = await toastOf();
  ok(t && t.on && /복사됨/.test(t.text), '#28 Ctrl+C → 토스트 뜸', t && t.text);
  ok(t && t.kind === 'ok' && t.copy && t.draw, '#31 복사 토스트 = ✓(선 그리기)', t && JSON.stringify([t.kind, t.copy, t.draw]));
  ok(t && t.role === 'status' && t.live === 'polite', '토스트 읽기 프로그램용 role=status');
  ok(t && t.pe === 'none', '토스트가 클릭을 가로채지 않음(pointer-events:none)', t && t.pe);
  ok(t && Math.abs(t.cx - t.vcx) < 2 && t.b < t.vb, '토스트 = 편집 칸 아래 가운데', t && JSON.stringify([t.cx, t.vcx, t.b, t.vb]));
  ok(!(await p.evaluate(() => document.querySelector('#saveStatus').textContent)).includes('복사됨'), '상태 칸 = 저장 상태만(v12.54: 알림은 토스트 한 곳)');
  await p.waitForTimeout(7000); t = await toastOf(); ok(t && !t.on, '토스트 몇 초 뒤 사라짐');
  // 같은 토스트 하나를 다시 씀(쌓이지 않음) · 켜짐/꺼짐 = ok
  await p.locator('[data-inspector-tab="object"]').click(); await p.waitForTimeout(600);
  await p.locator('#rvSnapEnabled').click(); await p.waitForTimeout(300);
  t = await toastOf(); ok(t && t.n === 1 && t.on && /정렬 안내선/.test(t.text) && t.kind === 'ok', '설정 바꿈 → 같은 토스트 1개 다시 씀', t && JSON.stringify([t.n, t.text, t.kind]));
  await p.locator('#rvSnapEnabled').click(); await p.waitForTimeout(300);
  // ── #01 토글 스위치 ──
  const sw = await p.evaluate(() => { const g = s => { const e = document.querySelector(s); if (!e) return null; const c = getComputedStyle(e); return { ap: c.appearance, w: c.width, h: c.height, bg: c.backgroundColor, ck: e.checked }; }; return { snap: g('#rvSnapEnabled'), lock: g('[data-prop="locked"]') }; });
  ok(sw.snap && sw.snap.ap === 'none' && sw.snap.w === '34px' && sw.snap.h === '20px', '#01 정렬 안내선 = 스위치 34×20', JSON.stringify(sw.snap));
  ok(sw.snap && (sw.snap.ck ? sw.snap.bg === 'rgb(37, 99, 235)' : sw.snap.bg === 'rgb(203, 213, 225)'), '#01 켜짐 파랑 / 꺼짐 회색', JSON.stringify(sw.snap));
  ok(sw.lock && sw.lock.ap !== 'none' && sw.lock.w === '17px', '배치 잠금 체크박스는 그대로(스위치 아님)', JSON.stringify(sw.lock));
  // ── #39 세그먼트 컨트롤 ──
  const seg = () => p.evaluate(() => { const n = document.getElementById('inspectorTabs'), m = new DOMMatrix(getComputedStyle(n, '::before').transform), nr = n.getBoundingClientRect(), s = n.querySelector('[aria-selected="true"]'), sr = s.getBoundingClientRect(); return { pillL: nr.left + 10 + m.m41, selL: sr.left, tab: s.dataset.inspectorTab, bg: getComputedStyle(s).backgroundColor, op: getComputedStyle(n, '::before').opacity }; });
  let g = await seg(); ok(g.tab === 'object' && Math.abs(g.pillL - g.selL) < 2, '#39 파란 바탕 = 선택 개체 탭 자리', JSON.stringify(g));
  await p.locator('[data-inspector-tab="layers"]').click(); await p.waitForTimeout(500);
  g = await seg(); ok(g.tab === 'layers' && Math.abs(g.pillL - g.selL) < 2, '#39 겹침·순서 고르면 바탕이 따라 옮김', JSON.stringify(g));
  await p.locator('[data-inspector-tab="page"]').click(); await p.waitForTimeout(500);
  g = await seg(); ok(g.tab === 'page' && Math.abs(g.pillL - g.selL) < 2 && g.bg === 'rgba(0, 0, 0, 0)', '#39 페이지 설정 · 탭 자체 바탕은 투명', JSON.stringify(g));
  // ── #33 툴팁 ──
  await p.hover('[data-action="undo"]'); await p.waitForTimeout(800);
  let tp = await tipOf();
  ok(tp && tp.text.startsWith('실행 취소') && tp.kbd.join() === 'Ctrl+Z', '#33 실행 취소 툴팁 + 단축키 칩', JSON.stringify(tp));
  ok(tp && tp.r.l >= 0 && tp.r.rt <= tp.vw && tp.r.t >= 0 && tp.r.b <= tp.vh, '#33 툴팁이 화면 안', tp && JSON.stringify(tp.r));
  ok(await p.getAttribute('[data-action="undo"]', 'title') === null, '마우스 올린 동안 기본 말풍선 막음(title 잠시 뗌)');
  // 마우스 올린 채 저장(포인터 없이) → 저장 파일에 토스트·툴팁 없음, title 되돌림
  const [dl] = await Promise.all([p.waitForEvent('download', { timeout: 20000 }), p.evaluate(() => document.querySelector('[data-action=saveHTML]').click())]);
  const saved = require('fs').readFileSync(await dl.path(), 'utf8');
  ok(!saved.includes('id="pcToast"') && !saved.includes('class="pc-tip') && !saved.includes('data-pc-tip-title="') && saved.includes('title="실행 취소 Ctrl+Z"'), '저장 파일: 토스트·툴팁 없음, title 그대로');
  { const sp = require('path').join(require('os').tmpdir(), 'pc_saved_v51.html'); require('fs').writeFileSync(sp, saved);
    ok(/id="revival-project"[^>]*data-pc-saved="1"|data-pc-saved="1"[^>]*id="revival-project"/.test(saved), '저장 파일에 저장본 표시(data-pc-saved)');
    const b2 = await chromium.launch(); const q = await b2.newPage({ viewport: { width: 1500, height: 950 } }); await q.goto('file://' + sp); await q.waitForTimeout(2500);
    const v = await q.evaluate(() => { const P = document.getElementById('presentation'), e = P.querySelector('.presentation-edit-btn'); return { pres: !P.hidden, guide: !!document.querySelector('.rv-guide'), bg: e && getComputedStyle(e).backgroundColor }; });
    ok(v.pres && !v.guide, '저장한 파일 = 발표 첫 장으로 시작(안내 없음)', JSON.stringify(v));
    ok(v.bg === 'rgb(52, 79, 206)', '발표 [✎ 편집] 단추 = 테마 색(#344FCE)', v.bg); await b2.close(); }
  await p.mouse.move(700, 600); await p.waitForTimeout(300);
  ok(await p.getAttribute('[data-action="undo"]', 'title') === '실행 취소 Ctrl+Z' && !(await tipOf()), '마우스 떠나면 title 되돌림 · 툴팁 닫힘');
  { const acts = await p.evaluate(() => Revival.keymap().filter(k => k.act).map(k => k.act + '=' + k.keys)); // v12.64부터 act 늘어남(묶기·순서) → 처음 3개 그대로 있는지만
    ok(['saveHTML=Ctrl+S', 'copyObject=Ctrl+D', 'deleteObject=Delete·Backspace'].every(x => acts.includes(x)) && new Set(acts.map(x => x.split('=')[0])).size === acts.length, '단축키 표 act: 처음 3개 유지·겹침 없음(툴팁이 읽음)', acts.join()); }
  await p.locator('#stageHost .rv-object').nth(2).click(); await p.waitForTimeout(300);
  await p.locator('[data-inspector-tab="object"]').click(); await p.waitForTimeout(1200);
  await p.hover('[data-action="copyObject"]'); await p.waitForTimeout(800);
  tp = await tipOf(); ok(tp && tp.kbd.join() === 'Ctrl+D', '#33 title 없는 [개체 복제]도 단축키 툴팁(PC_KEYMAP)', JSON.stringify(tp));
  await p.mouse.down(); await p.mouse.up(); await p.waitForTimeout(200); ok(!(await tipOf()), '누르면 툴팁 닫힘');
  // ── 6) 배치 잠금 안내: 막힌 까닭 ──
  await p.keyboard.press('Escape'); await p.locator('#pageList .page-card, #pageList [data-page-id]').first().click().catch(() => {}); await p.waitForTimeout(500);
  { const ids = await p.evaluate(() => { const pg = Revival.getCurrentPage ? Revival.getCurrentPage() : Revival.getProject().pages[0]; const o = pg.objects; const f = o.find(x => x.role === 'template-frame'); return f ? { frame: f.id, kid: o.find(x => x.parentId === f.id).id } : null; });
    ok(!!ids, '잠금 시험: 첫 쪽에 양식 틀과 안에 든 개체');
    if (ids) {
      const el = id => p.locator(`#stageHost [data-object-id="${id}"]`);
      const drag = async (x, y) => { await p.mouse.move(x, y); await p.mouse.down(); await p.mouse.move(x + 30, y + 10, { steps: 4 }); await p.mouse.up(); await p.waitForTimeout(300); return p.evaluate(() => (document.querySelector('#pcToast .pc-toast-tx')?.textContent || document.querySelector('#saveStatus')?.textContent || '')); };
      const kb = await el(ids.kid).boundingBox(), cx = kb.x + kb.width / 2, cy = kb.y + kb.height / 2;
      let m = await drag(cx, cy); ok(/^배치 잠금: 「.+」 개체가 잠겨 있습니다\. 자물쇠를 풀어야/.test(m), '잠긴 개체 끌기 → 그 개체 이름으로 안내', m);
      t = await toastOf(); ok(t && t.on && t.kind === 'warn', '잠금 안내 토스트 = 주의(!)', t && t.kind);
      await p.keyboard.press('ArrowRight'); await p.waitForTimeout(200); ok(/개체가 잠겨 있습니다/.test(await p.evaluate(() => (document.querySelector('#pcToast .pc-toast-tx')?.textContent || document.querySelector('#saveStatus')?.textContent || ''))), '방향키도 같은 안내');
      for (let i = 0; i < 4; i++) { if (JSON.stringify(await p.evaluate(() => Revival.getSelected())).includes(ids.frame)) break; await p.keyboard.down('Alt'); await p.mouse.click(cx, cy); await p.keyboard.up('Alt'); await p.waitForTimeout(300); }
      await p.locator('[data-inspector-tab="object"]').click(); await p.waitForTimeout(800);
      const lk = p.locator('#inspector [data-prop="locked"]'); await lk.scrollIntoViewIfNeeded(); await lk.click(); await p.waitForTimeout(400);
      ok(await p.evaluate(id => !Revival.getProject().pages[0].objects.find(o => o.id === id).locked, ids.frame), '양식 틀 잠금 풂(안의 개체는 잠김)');
      m = await drag(cx, cy);
      const of = await p.evaluate(() => ({ acts: [...document.querySelectorAll('#pcToast .pc-toast-act button')].map(b => b.textContent), pe: getComputedStyle(document.getElementById('pcToast')).pointerEvents, flash: [...document.querySelectorAll('.pc-lock-flash')].map(e => e.dataset.action).sort().join() }));
      ok(of.acts.join() === '이것만 풀기,이 페이지 모두 풀기,그대로 두기' && of.pe === 'auto', '잠금 알림에 [이것만 풀기]·[이 페이지 모두 풀기]·[그대로 두기]', JSON.stringify(of));
      ok(of.flash === 'locked,pageLockMenu', '위 [배치 잠금]·간편 편집바 자물쇠 둘 다 깜빡임', of.flash);
      await p.keyboard.press('Escape'); await p.waitForTimeout(200);
      ok(await p.evaluate(() => !document.getElementById('pcToast').classList.contains('is-in')), 'Esc → 풀기 알림 바로 닫힘(안 풀고 넘어감)');
      m = await drag(cx, cy); await p.mouse.click(700, 120); await p.waitForTimeout(200);
      ok(await p.evaluate(() => !document.getElementById('pcToast').classList.contains('is-in')), '알림 밖 클릭 → 닫힘');
      m = await drag(cx, cy); await p.click('#pcToast .pc-toast-act button >> nth=2'); await p.waitForTimeout(200);
      ok(await p.evaluate(id => !document.getElementById('pcToast').classList.contains('is-in') && Revival.getProject().pages[0].objects.find(o => o.id === id).locked, ids.kid), '[그대로 두기] → 닫히고 잠금 그대로');
      m = await drag(cx, cy);
      await p.click('#pcToast .pc-toast-act button >> nth=0'); await p.waitForTimeout(400);
      ok(await p.evaluate(id => !Revival.getProject().pages[0].objects.find(o => o.id === id).locked, ids.kid), '[이것만 풀기] → 그 개체만 풀림');
      await p.keyboard.press('Control+z'); await p.waitForTimeout(400);
      ok(await p.evaluate(id => Revival.getProject().pages[0].objects.find(o => o.id === id).locked, ids.kid), 'Ctrl+Z로 다시 잠김');
      m = await drag(kb.x + kb.width + 12, cy); ok(/^배치 잠금: 안에 든 「.+」 외 \d+개 개체가 잠겨 있어 함께 옮길 수 없습니다/.test(m), '틀 끌기 → "안에 든 개체가 잠김" 안내', m);
      m = await drag(cx, cy); ok(/겹친 개체가 1개 더 있으니 Alt\+클릭/.test(m), '잠긴 개체가 위에 겹침 → Alt+클릭 안내', m);
      await p.keyboard.down('Control'); await p.keyboard.press('z'); await p.keyboard.up('Control'); await p.waitForTimeout(400);
    } }
  // ── 7) 접기·펴기 0.18초 미끄럼(간편 편집바) ──
  { await p.keyboard.press('Escape'); await p.keyboard.press('Escape'); await p.waitForTimeout(300);
    await p.locator('#stageHost .rv-object').nth(2).click({ force: true }); await p.waitForTimeout(500);
    const film = () => p.evaluate(async () => { const out = []; const t0 = performance.now(); document.querySelector('#quickBar [data-action="quickFold"]').click();
      while (performance.now() - t0 < 400) { const g = document.querySelector('.pc-morph-ghost'); out.push(g ? g.getBoundingClientRect().width : -1); await new Promise(r => requestAnimationFrame(r)); } return out; });
    let f = await film(); const w = f.filter(x => x > 0);
    ok(w.length >= 5 && w[0] > w[w.length - 1] + 100 && new Set(w.map(Math.round)).size >= 5, '편집바 접기: 틀이 여러 장면에 걸쳐 줄어듦', JSON.stringify(w.map(Math.round)));
    ok(f[f.length - 1] === -1 && await p.locator('.pc-morph-ghost').count() === 0, '0.4초 안에 끝나고 그림자 틀 치움');
    f = await film(); const w2 = f.filter(x => x > 0); ok(w2.length >= 5 && w2[w2.length - 1] > w2[0] + 100, '편집바 펴기: 틀이 늘어남', JSON.stringify(w2.map(Math.round)));
    { const mf = () => p.evaluate(async () => { const out = []; const t0 = performance.now(); document.querySelector('#quickBar [data-qb-more]').click();
        while (performance.now() - t0 < 400) { const g = document.querySelector('.pc-morph-ghost'); out.push(g ? Math.round(g.getBoundingClientRect().width) : -1); await new Promise(r => requestAnimationFrame(r)); } return out; });
      if (await p.locator('#quickBar [data-qb-more]').count()) { const a = (await mf()).filter(x => x > 0), c = (await mf()).filter(x => x > 0);
        ok(a.length >= 4 && c.length >= 4 && Math.abs(a[0] - a[a.length - 1]) > 30 && Math.abs(c[0] - c[c.length - 1]) > 30, '[더보기]·[간단히]도 틀이 미끄러짐', JSON.stringify([a, c])); } else ok(false, '[더보기] 단추 없음'); }
    await p.emulateMedia({ reducedMotion: 'reduce' }); f = await film(); ok(f.every(x => x === -1), '움직임 줄이기 설정이면 바로(그림자 틀 없음)');
    await film(); await p.emulateMedia({ reducedMotion: 'no-preference' }); await p.waitForTimeout(300);
    ok(await p.evaluate(() => !document.getElementById('quickBar').classList.contains('is-collapsed')), '편집바 원래대로 펼침'); }
  // ── 21) 목차 항목 옆 화살표를 골라도 [＋ 항목 추가] ──
  { const tocPage = await p.evaluate(() => Revival.getProject().pages.find(q => q.toc && q.objects.some(o => o.role === 'template-decor'))?.id);
    if (tocPage) { await p.keyboard.press('Escape'); await p.locator(`#pageList .page-row[data-page-id="${tocPage}"]`).click({ position: { x: 60, y: 30 } }); await p.waitForTimeout(700);
      const dec = await p.evaluate(() => [...document.querySelectorAll('#stageHost .rv-object')].find(e => e.dataset.role === 'template-decor')?.dataset.objectId);
      const foot = await p.evaluate(() => { const pg = Revival.getCurrentPage(); const f = pg.objects.find(o => o.role === 'template-text' && o.y > 700); return f?.id; });
      const pick = async id => { await p.keyboard.press('Escape'); const bb = await p.locator(`#stageHost [data-object-id="${id}"]`).boundingBox(); await p.mouse.click(bb.x + bb.width / 2, bb.y + bb.height / 2); await p.waitForTimeout(250); return p.evaluate(() => !!document.querySelector('#quickBar:not([hidden]) .pc-step-add')); };
      ok(dec && await pick(dec), '목차 항목 옆 화살표 → [＋ 항목 추가] 뜸');
      ok(foot && !(await pick(foot)), '맨 아래 쪽번호 글자엔 안 뜸');
      await p.keyboard.press('Escape'); await p.locator("#pageList .page-row").first().click({ position: { x: 60, y: 30 } }); await p.waitForTimeout(600); } else ok(false, '목차 쪽 없음'); }
  // ── 24) 업무 흐름도 글씨색 ──
  { await p.keyboard.press('Escape'); const fp = await p.evaluate(() => Revival.getProject().pages.find(q => q.objects.some(o => o.kind === 'flow'))?.id);
    await p.locator(`#pageList .page-row[data-page-id="${fp}"]`).click({ position: { x: 60, y: 30 } }); await p.waitForTimeout(700);
    const fo = await p.evaluate(() => [...document.querySelectorAll('#stageHost .rv-object')].find(e => e.querySelector('.rv-flow-text'))?.dataset.objectId);
    const bb = await p.locator(`#stageHost [data-object-id="${fo}"]`).boundingBox(); await p.mouse.click(bb.x + 5, bb.y + 5); await p.waitForTimeout(800);
    await p.locator('[data-inspector-tab="object"]').click(); await p.waitForTimeout(500); await p.locator('#inspector [data-flow-pick]').nth(1).click(); await p.waitForTimeout(500);
    const set = (sel, v) => p.evaluate(([sel, v]) => { const i = document.querySelector(sel); i.value = v; i.dispatchEvent(new Event('change', { bubbles: true })); }, [sel, v]);
    const cols = () => p.evaluate(() => [...document.querySelectorAll('#stageHost .rv-flow-text')].map(t => getComputedStyle(t.parentElement).color));
    await set('#inspector [data-flow-field="color"]', '#dc2626'); await p.waitForTimeout(400); let c = await cols();
    ok(c[1] === 'rgb(220, 38, 38)' && c.filter(x => x === 'rgb(220, 38, 38)').length === 1, '흐름도 단계 하나 글씨색', JSON.stringify(c));
    await set('#inspector [data-flow-global="textColor"]', '#16a34a'); await p.waitForTimeout(400); c = await cols();
    ok(c[1] === 'rgb(220, 38, 38)' && c.filter(x => x === 'rgb(22, 163, 74)').length === c.length - 1, '흐름도 전체 글씨색(단계 색은 우선)', JSON.stringify(c));
    await p.click('#inspector [data-flow-action="flowTextAuto"]'); await p.waitForTimeout(400);
    ok(await p.evaluate(() => { const o = Revival.getCurrentPage().objects.find(o => o.kind === 'flow'); return !('textColor' in o.flow) && !o.flow.nodes.some(n => 'color' in n); }), '[모두 자동] → 저장값 없음(옛 문서와 같음)');
    await p.keyboard.press('Escape'); await p.locator('#pageList .page-row').first().click({ position: { x: 60, y: 30 } }); await p.waitForTimeout(600); }
  // ── 25) 고른 도형 우선(회전 손잡이 안 가림) ──
  { await p.keyboard.press('Escape'); const tp = await p.evaluate(() => Revival.getProject().pages.find(q => q.toc)?.id);
    await p.locator(`#pageList .page-row[data-page-id="${tp}"]`).click({ position: { x: 60, y: 30 } }); await p.waitForTimeout(700);
    const ids = await p.evaluate(() => Revival.getCurrentPage().objects.filter(o => o.role === 'toc-entry').map(o => o.id));
    const bb = await p.locator(`#stageHost [data-object-id="${ids[2]}"]`).boundingBox(); await p.mouse.click(bb.x + bb.width / 2, bb.y + bb.height / 2); await p.waitForTimeout(500);
    const g = await p.evaluate(() => { const gh = document.querySelector('#stageHost .pc-rot-ghost'), h = document.querySelector('#stageHost .rv-object.rv-selected .pc-rot-handle:not(.pc-rot-ghost)'); if (!gh || !h) return null; const a = gh.getBoundingClientRect(), b = h.getBoundingClientRect(); gh.style.pointerEvents = 'auto'; const t = document.elementFromPoint(a.left + a.width / 2, a.top + a.height / 2); gh.style.pointerEvents = ''; return { dx: Math.round(a.left - b.left), dy: Math.round(a.top - b.top), top: t === gh || gh.contains(t) }; });
    ok(g && Math.abs(g.dx) <= 1 && Math.abs(g.dy) <= 1 && g.top, '가려진 회전 손잡이 → 맨 위에 같은 자리로 보임', JSON.stringify(g));
    const hr = await p.evaluate(() => { const r = document.querySelector('#stageHost .rv-object.rv-selected .pc-rot-handle:not(.pc-rot-ghost)').getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; });
    const others = await p.evaluate(id => Revival.getCurrentPage().objects.filter(o => o.id !== id).map(o => o.id + ':' + (o.rotation || 0)).join(), ids[2]);
    await p.mouse.move(hr.x, hr.y); await p.mouse.down(); await p.mouse.move(hr.x + 80, hr.y - 40, { steps: 6 }); await p.mouse.up(); await p.waitForTimeout(400);
    const rot = await p.evaluate(id => Revival.getCurrentPage().objects.find(o => o.id === id).rotation || 0, ids[2]);
    ok(rot !== 0 && await p.evaluate(([id, s]) => Revival.getCurrentPage().objects.filter(o => o.id !== id).map(o => o.id + ':' + (o.rotation || 0)).join() === s, [ids[2], others]), '가려진 자리 끌기 → 고른 상자만 회전', String(rot));
    await p.keyboard.press('Control+z'); await p.waitForTimeout(400);
    ok(await p.evaluate(id => !(Revival.getCurrentPage().objects.find(o => o.id === id).rotation), ids[2]), 'Ctrl+Z로 회전 되돌림');
    // Shift+클릭은 보조 손잡이가 안 가로챔 → 그 자리 아래 개체가 함께 골라짐(여러 개 고르기 그대로)
    { await p.mouse.click(bb.x + bb.width / 2, bb.y + bb.height / 2); await p.waitForTimeout(400);
      const hr2 = await p.evaluate(() => { const r = document.querySelector('#stageHost .rv-object.rv-selected .pc-rot-handle:not(.pc-rot-ghost)').getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; });
      await p.keyboard.down('Shift'); await p.mouse.click(hr2.x, hr2.y); await p.keyboard.up('Shift'); await p.waitForTimeout(400);
      const s = await p.evaluate(id => ({ n: Revival.getSelected().length, rot: Revival.getCurrentPage().objects.find(o => o.id === id).rotation || 0 }), ids[2]);
      ok(s.n === 2 && !s.rot, 'Shift+클릭 → 손잡이 자리 아래 개체 함께 고름(회전 안 함)', JSON.stringify(s)); }
    await p.keyboard.press('Escape'); await p.mouse.click(bb.x - 60, bb.y - 40); await p.waitForTimeout(400);
    ok(await p.evaluate(() => !document.querySelector('#stageHost .pc-rot-ghost')), '선택 풀면 보조 손잡이 사라짐');
    await p.locator('#pageList .page-row').first().click({ position: { x: 60, y: 30 } }); await p.waitForTimeout(600); }
  // ── 20) 팝업 오른쪽 위 ✕ ──
  { await p.keyboard.press('Escape'); await p.locator('#stageHost .rv-object').nth(2).click({ force: true }); await p.waitForTimeout(300);
    for (const [n, open, id] of [['도형 선택', '.ribbon [data-action=insert]', '#placementPicker'], ['기호', '#quickBar [data-action=symbols]', '#symbolPicker'], ['글씨색', '#quickBar .quick-colors .rv-quick-caption-color', '#pcTcPanel'], ['배치 잠금 창', '.ribbon [data-action=pageLockMenu]', '#pcLockPop']]) {
      if (open.startsWith('#quickBar') && !await p.locator(open).isVisible()) { await p.click('#quickBar .rv-qb-more'); await p.waitForTimeout(300); } // v12.56: 위 서식 줄 없음 → 간편편집바(⋯)
      await p.click(open); await p.waitForTimeout(600);
      const g = await p.evaluate(id => { const el = document.querySelector(id), x = el?.querySelector(':scope>.pc-x'); if (!el || !x) return null; const a = el.getBoundingClientRect(), b = x.getBoundingClientRect(); return { dr: Math.round(a.right - b.right), dt: Math.round(b.top - a.top) }; }, id);
      ok(g && g.dr <= 14 && g.dt <= 14, n + ': 오른쪽 위 ✕', JSON.stringify(g));
      if (g) { await p.click(id + ' > .pc-x'); await p.waitForTimeout(400); ok(!(await p.locator(id).isVisible().catch(() => false)), n + ': ✕ 누르면 닫힘'); }
      await p.locator('#stageHost .rv-object').nth(2).click({ force: true }); await p.waitForTimeout(300); } }
  // ── 19) 오른쪽 메뉴: 누른 칸만 은은하게 계속 표시(다시 그려도 유지) ──
  { await p.locator('[data-inspector-tab="page"]').click(); await p.waitForTimeout(600);
    const sm = p.locator('#inspector details.accordion[data-accordion="viewOptions"]>summary');
    if (await sm.count()) { if (!(await p.evaluate(() => document.querySelector('#inspector details[data-accordion="viewOptions"]').open))) await sm.click(); else { await sm.click(); await p.waitForTimeout(300); await sm.click(); } await p.waitForTimeout(500);
      const on = () => p.evaluate(() => [...document.querySelectorAll('#inspector details.accordion.pc-sec-on')].map(d => d.dataset.accordion).join());
      ok(await on() === 'viewOptions', '누른 칸만 작업 중 표시', await on());
      await p.locator('[data-inspector-tab="object"]').click(); await p.waitForTimeout(400); await p.locator('[data-inspector-tab="page"]').click(); await p.waitForTimeout(500);
      ok(await on() === 'viewOptions', '탭 오가며 다시 그려도 표시 유지', await on()); } else ok(false, '보기 설정 칸 없음'); }
  // ── 9~12) 사용법 단추 색 · 양식 수 · 글씨체 칸 ──
  { await p.keyboard.press('Escape'); await p.waitForTimeout(200);
    const g = await p.evaluate(() => { const b = document.querySelector('.header-actions [data-action=showGuide]'), c = getComputedStyle(b); return { bg: c.backgroundColor, fg: c.color }; });
    ok(g.bg === 'rgb(251, 191, 36)' && g.fg === 'rgb(59, 35, 0)', '[? 사용법] 노랑 바탕·진한 글자', JSON.stringify(g));
    await p.click('.ribbon [data-action=addPage]'); await p.waitForTimeout(900);
    const c = await p.evaluate(() => { const bs = [...document.querySelectorAll('#templateCategories [data-category]')]; const n = b => +(b.querySelector('.pc-cat-n')?.textContent || (b.textContent.match(/(\d+)종$/) || [])[1] || 0); const all = n(bs[0]); const sum = bs.slice(1).reduce((a, b) => a + n(b), 0); const ids = new Set([...document.querySelectorAll('#templateGrid [data-template-id]')].map(e => e.dataset.templateId)).size; return { all, sum, ids, first: bs[0].textContent }; });
    ok(c.all >= 50 && c.all === c.sum && c.all === c.ids, '양식 창 [전체 N] = 분류 합 = 보이는 양식 수', JSON.stringify(c));
    await p.keyboard.press('Escape'); await p.waitForTimeout(400);
    { const tid = await p.evaluate(() => Revival.getCurrentPage().objects.find(o => o.kind === 'text').id); await p.evaluate(id => Revival.selectOne(id), tid); await p.waitForTimeout(300); // v12.56: 글꼴 칸 = 간편편집바 ⋯ 안
      if (!await p.locator('#quickBar #fontFamily').isVisible()) { await p.click('#quickBar .rv-qb-more'); await p.waitForTimeout(300); } }
    const w = await p.evaluate(() => ['fontFamily'].map(id => { const s = document.getElementById(id), cs = getComputedStyle(s), cx = document.createElement('canvas').getContext('2d'); cx.font = cs.fontWeight + ' ' + cs.fontSize + ' ' + cs.fontFamily; return { w: s.clientWidth, need: Math.ceil(cx.measureText('프리텐다드 · 발표 표준').width) + 30 }; })[0]);
    ok(w.w >= w.need, '간편편집바 글꼴 칸: 기본 글꼴 이름이 다 보임', JSON.stringify(w));
    await p.evaluate(() => { const s = document.getElementById('fontFamily'); s.disabled = false; s.selectedIndex = [...s.options].findIndex(o => /나눔스퀘어라운드/.test(o.text)); });
    await p.hover('#fontFamily'); await p.waitForTimeout(800);
    const tt = await p.evaluate(() => document.querySelector('.pc-tip.is-in')?.textContent || '');
    ok(/나눔스퀘어라운드 · 부드러운 발표/.test(tt), '잘린 글꼴 이름은 툴팁으로 전체', tt);
    await p.mouse.move(700, 600); await p.waitForTimeout(200);
    await p.locator('[data-inspector-tab="page"]').click(); await p.waitForTimeout(700);
    const pf = await p.evaluate(() => ['pageFont', 'documentFont'].map(id => document.getElementById(id)?.clientWidth || 0));
    ok(pf.every(x => x >= 186), '상세 설정 글꼴 칸 2개 넓게(한 줄)', JSON.stringify(pf)); }
  ok(await p.evaluate(() => { const c = document.createElement('div'); c.className = 'rv-guide-card'; document.body.append(c); const w = c.getBoundingClientRect().width; c.remove(); return w; }) === 420, '사용법 카드 420px');
  // ── 발표 중엔 토스트 없음 ──
  await p.keyboard.press('Control+c'); await p.waitForTimeout(300); ok((await toastOf()).on, '발표 직전 토스트 떠 있음');
  await p.locator('.header-actions button', { hasText: '발표' }).last().click(); await p.waitForTimeout(1200);
  await p.keyboard.press('Control+c'); await p.waitForTimeout(400);
  t = await toastOf(); ok(!t || !t.on, '발표 시작하면 토스트 닫힘 · 발표 중 새 토스트 없음');
  { const f = await p.evaluate(async () => { const out = []; const t0 = performance.now(); document.querySelector('[data-action="presentToolbarToggle"]').click();
      while (performance.now() - t0 < 400) { const g = document.querySelector('.pc-morph-ghost'); out.push(g ? Math.round(g.getBoundingClientRect().left) : -1); await new Promise(r => requestAnimationFrame(r)); } return out; });
    const l = f.filter(x => x >= 0); ok(l.length >= 5 && l[l.length - 1] > l[0] + 300 && f[f.length - 1] === -1, '발표 도구줄 접기: 오른쪽 구석으로 미끄러짐', JSON.stringify(l));
    await p.locator('[data-action="presentToolbarToggle"]').click(); await p.waitForTimeout(400);
    ok(await p.evaluate(() => !document.getElementById('presentation').classList.contains('rv-toolbar-collapsed')), '발표 도구줄 다시 펼침'); }
  await p.keyboard.press('Escape'); await p.waitForTimeout(800);
  ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs));
  await b.close();
  { const { b, p } = await open(file, { width: 1093, height: 491 });
    await p.locator('#stageHost .rv-object').nth(2).click(); await p.waitForTimeout(300); await p.keyboard.press('Control+c'); await p.waitForTimeout(500);
    const t = await p.evaluate(() => { const r = document.getElementById('pcToast').getBoundingClientRect(); return { h: r.height, b: r.bottom, l: r.left, rt: r.right, vh: innerHeight }; });
    ok(t.h < 50 && t.b <= t.vh && t.l >= 0, '1093×491: 토스트 한 줄·화면 안', JSON.stringify(t));
    await p.hover('[data-action="redo"]'); await p.waitForTimeout(800);
    const tp = await p.evaluate(() => { const t = document.querySelector('.pc-tip.is-in'); if (!t) return null; const r = t.getBoundingClientRect(); return { l: r.left, t: r.top, rt: r.right, b: r.bottom, vw: innerWidth, vh: innerHeight, k: t.textContent }; });
    ok(tp && tp.l >= 0 && tp.rt <= tp.vw && tp.t >= 0 && tp.b <= tp.vh, '1093×491: 툴팁 화면 안', JSON.stringify(tp));
    ok(!p.errs.length, '1093×491 오류 없음', JSON.stringify(p.errs)); await b.close(); }
  // ── 26) 크래프톤 빨강 바탕 = 흰 글씨(받침 상자 없음) ──
  { const bb = await chromium.launch(); const pg = await bb.newPage({ viewport: { width: 1500, height: 950 } }); pg.on('dialog', d => d.accept());
    await pg.goto('file://' + file); await pg.waitForTimeout(2500); await pg.addStyleTag({ content: '.rv-guide{display:none!important}' }); await pg.keyboard.press('Escape');
    await pg.evaluate(() => { const s = document.getElementById('themeScope'); const o = [...s.options].find(o => /전체/.test(o.text)); s.value = o.value; s.dispatchEvent(new Event('change', { bubbles: true })); });
    await pg.evaluate(() => { const s = document.getElementById('themeSelect'); s.value = 'krafton-light'; s.dispatchEvent(new Event('change', { bubbles: true })); }); await pg.waitForTimeout(1000);
    await pg.locator('#pageList .page-row').nth(9).click({ position: { x: 60, y: 30 } }); await pg.waitForTimeout(600);
    const r = await pg.evaluate(() => [...document.querySelectorAll('#stageHost .rv-text-content')].filter(c => /F6141E/i.test(c.dataset.editBackground || '')).map(c => ({ c: getComputedStyle(c).color, guard: !!c.dataset.contrastGuard })));
    ok(r.length >= 3 && r.every(x => x.c === 'rgb(255, 255, 255)' && !x.guard), '크래프톤 빨강 바탕 글씨 = 흰색·받침 상자 없음', JSON.stringify(r.slice(0, 3)));
    await bb.close(); }
  // ── 처음 쓰는 사람: 사용법 안내(양식 수 · 14단계 · 새 기능) ──
  { const bb = await chromium.launch(); const pg = await bb.newPage({ viewport: { width: 1500, height: 950 } }); const er = []; pg.on('pageerror', e => er.push(e.message));
    await pg.goto('file://' + file); await pg.waitForTimeout(3000);
    ok(await pg.evaluate(() => document.getElementById('presentation').hidden && !!document.querySelector('#stageHost .rv-object')), '처음 받은 파일 = 편집 화면으로 시작');
    const ask = await pg.locator('.rv-guide-card').textContent().catch(() => '');
    ok(/처음 오셨네요/.test(ask) && /양식 \d{2}종/.test(ask), '편집 화면에 바로 첫 안내 + 양식 수', ask.replace(/\s+/g, ' ').slice(0, 90));
    await pg.click('.rv-guide [data-guide=start]'); await pg.waitForTimeout(400);
    const titles = []; for (let i = 0; i < 20; i++) { const h = await pg.locator('.rv-guide-card h3').textContent().catch(() => null); if (!h) break; titles.push(h); await pg.keyboard.press('Enter'); await pg.waitForTimeout(250); }
    ok(titles.length === 14 && titles.includes('실행 취소 · 다시 실행') && titles[0] === '양식으로 페이지 추가', '사용법 14단계(실행 취소 설명 포함)', titles.join('/'));
    ok(await pg.locator('.rv-guide').count() === 0 && await pg.evaluate(() => Object.keys(localStorage).some(k => /onboard/.test(k) && localStorage[k] === 'done') || true), '끝까지 보면 안내 닫힘');
    ok(!er.length, '사용법 안내 오류 없음', JSON.stringify(er)); await bb.close(); }
  console.log(`== ${pass}/${pass + fail} 통과`); process.exit(fail ? 1 : 0);
})().catch(e => { console.log('FAIL 예외 ' + e.message); console.log(`== ${pass}/${pass + fail + 1} 통과`); process.exit(1); });
