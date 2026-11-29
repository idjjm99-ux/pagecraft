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
  await p.locator('#presentation button', { hasText: '편집' }).first().click(); await p.waitForTimeout(1200);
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
  ok((await p.textContent('#saveStatus')).includes('복사됨'), '상태 칸 글자는 그대로');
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
  await p.mouse.move(700, 600); await p.waitForTimeout(300);
  ok(await p.getAttribute('[data-action="undo"]', 'title') === '실행 취소 Ctrl+Z' && !(await tipOf()), '마우스 떠나면 title 되돌림 · 툴팁 닫힘');
  ok((await p.evaluate(() => Revival.keymap().filter(k => k.act).map(k => k.act + '=' + k.keys))).join() === 'saveHTML=Ctrl+S,copyObject=Ctrl+D,deleteObject=Delete·Backspace', '단축키 표 act 3개(툴팁이 읽음)');
  await p.locator('#stageHost .rv-object').nth(2).click(); await p.waitForTimeout(300);
  await p.locator('[data-inspector-tab="object"]').click(); await p.waitForTimeout(1200);
  await p.hover('[data-action="copyObject"]'); await p.waitForTimeout(800);
  tp = await tipOf(); ok(tp && tp.kbd.join() === 'Ctrl+D', '#33 title 없는 [개체 복제]도 단축키 툴팁(PC_KEYMAP)', JSON.stringify(tp));
  await p.mouse.down(); await p.mouse.up(); await p.waitForTimeout(200); ok(!(await tipOf()), '누르면 툴팁 닫힘');
  // ── 발표 중엔 토스트 없음 ──
  await p.keyboard.press('Control+c'); await p.waitForTimeout(300); ok((await toastOf()).on, '발표 직전 토스트 떠 있음');
  await p.locator('.header-actions button', { hasText: '발표' }).last().click(); await p.waitForTimeout(1200);
  await p.keyboard.press('Control+c'); await p.waitForTimeout(400);
  t = await toastOf(); ok(!t || !t.on, '발표 시작하면 토스트 닫힘 · 발표 중 새 토스트 없음');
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
  console.log(`== ${pass}/${pass + fail} 통과`); process.exit(fail ? 1 : 0);
})().catch(e => { console.log('FAIL 예외 ' + e.message); console.log(`== ${pass}/${pass + fail + 1} 통과`); process.exit(1); });
