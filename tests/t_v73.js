// v12.73.0 시험(노드 Playwright): node tests/t_v73.js <PageCraft_v12.73.0_Lite.html>
// 발표 이동 방식 고르기(자동·순서대로·장 이동 포함) · 켬·끔 토글 스위치
const { chromium } = require('playwright'); const path = require('path');
let pass = 0, fail = 0;
const ok = (c, m, x = '') => { c ? pass++ : fail++; console.log((c ? 'PASS ' : 'FAIL ') + m + ' ' + (x ?? '')); };
const file = path.resolve(process.argv[2]);
async function open(b, vp = { width: 1500, height: 950 }, opt = {}) {
  const ctx = await b.newContext({ viewport: vp, acceptDownloads: true, ...opt });
  const p = await ctx.newPage(); p.errs = []; p.on('pageerror', e => p.errs.push(e.message)); p.on('dialog', d => d.accept());
  await p.goto('file://' + file); await p.waitForTimeout(1500); await ready(p);
  return { ctx, p };
}
async function ready(p) {
  if (await p.locator('#presentation').isVisible()) { await p.locator('#presentation button', { hasText: '편집' }).first().click(); await p.waitForTimeout(1200); }
  await p.addStyleTag({ content: '.rv-guide{display:none!important;pointer-events:none!important}' });
  await p.keyboard.press('Escape'); await p.waitForTimeout(300);
}
// 버전: 파일 이름의 버전(없으면 앱 자신)과 BUILD_VERSION·서명이 같은지
const pcVer = async (p, file) => { const bv = await p.evaluate(() => Revival.buildVersion()), v = (path.basename(file).match(/v(\d+\.\d+\.\d+)/) || [])[1] || (bv.match(/v(\d+\.\d+\.\d+)/) || [])[1], sig = await p.locator('#rv-app-signature').textContent(); return { v, bv, sig, okV: bv.startsWith('PageCraft v' + v), okSig: sig.includes('v' + v) }; };
// 연결 문서: 1쪽 목차 → 2·3쪽(장 첫 화면), 2쪽 → 4·5쪽. 나머지는 연결 없음
const linkDoc = p => p.evaluate(() => { const pr = JSON.parse(JSON.stringify(Revival.getProject())), P = pr.pages; for (const g of P) for (const o of g.objects) delete o.linkTo;
  const base = P.flatMap(g => g.objects).find(o => o.kind === 'shape' || o.kind === 'text');
  const card = (id, x, to) => ({ ...JSON.parse(JSON.stringify(base)), id, x, y: 300, w: 260, h: 140, text: id, linkTo: to, hidden: false, unplaced: false, locked: false });
  P[0].objects.push(card('hubA', 120, P[1].id), card('hubB', 420, P[2].id)); P[1].objects.push(card('chA', 120, P[3].id), card('chB', 420, P[4].id)); Revival.importProject(pr); return P.length; });
const BTN = '#presentation [data-action=pcNavMode]', POP = '#pcNavPop';
const kit = async p => { const ids = await p.evaluate(() => Revival.getProject().pages.map(x => x.id));
  const at = async () => ids.indexOf(await p.evaluate(() => Revival.navigationSnapshot().presentId)) + 1;
  const start = async n => { if (await p.locator('#presentation').isVisible()) { await p.evaluate(() => Revival.closePresentation?.()); if (await p.locator('#presentation').isVisible()) await p.keyboard.press('Escape'); await p.waitForTimeout(200); } await p.evaluate(id => Revival.startPresentation(id), ids[n - 1]); await p.waitForTimeout(500); };
  const go = async (from, keys, want, name) => { await start(from); for (const k of keys) { await p.keyboard.press(k); await p.waitForTimeout(450); } const n = await at(); ok(n === want, name, `${from}쪽 ${keys.join(' ')} → ${n}쪽`); };
  const pick = async m => { if (!await p.locator('#presentation').isVisible()) await start(1); await p.locator(BTN).click(); await p.locator(`${POP} [data-nav-mode=${m}]`).click(); await p.waitForTimeout(150); };
  return { ids, at, start, go, pick, N: ids.length }; };

// ① 이동 규칙
async function rules(b) {
  const { ctx, p } = await open(b);
  { const r = await pcVer(p, file); ok(r.okV, '버전 = 파일 이름 v' + r.v, r.bv); ok(r.okSig, '서명 버전', r.sig); }
  await linkDoc(p); await p.waitForTimeout(500); const T = await kit(p), before = await p.evaluate(() => JSON.stringify(Revival.getProject().pages));
  await T.start(1);
  ok(/자동/.test(await p.locator(BTN).textContent()) && await p.evaluate(() => localStorage.getItem('pc-nav-mode')) === null, '기본: 자동(저장 값 없음)');
  // 자동 = 예전 그대로
  await T.go(1, ['ArrowRight'], 1, '자동: 목차에서 → 그대로'); await T.go(2, ['ArrowRight'], 2, '자동: 장 첫 화면에서 → 그대로'); await T.go(4, ['ArrowRight'], 5, '자동: 장 안 → 다음'); await T.go(5, ['ArrowRight'], 5, '자동: 장 끝에서 멈춤');
  await T.go(4, ['ArrowUp'], 2, '자동: ↑ 위 단계'); await T.go(1, ['ArrowDown'], 2, '자동: ↓ 첫 카드'); await T.go(1, ['2'], 3, '자동: 숫자 2 = 둘째 카드');
  // 순서대로
  await T.pick('line'); ok(/순서대로/.test(await p.locator(BTN).textContent()), '고르면 단추 글자 바뀜', await p.locator(BTN).textContent());
  ok(await p.evaluate(() => localStorage.getItem('pc-nav-mode')) === 'line', '이 PC에 기억');
  await T.go(1, ['ArrowRight', 'Space', 'PageDown', 'Enter'], 5, '순서대로: →·Space·PageDown·Enter 한 쪽씩'); await T.go(5, ['ArrowRight'], 6, '순서대로: 장 끝을 지나 다음 쪽'); await T.go(3, ['ArrowLeft', 'Backspace'], 1, '순서대로: ←·Backspace');
  await T.go(1, ['ArrowDown', 'ArrowDown', 'ArrowUp'], 2, '순서대로: ↓·↑ = 다음·이전'); await T.go(1, ['5', 'Enter'], 5, '순서대로: 카드 있는 쪽도 5+Enter = 5쪽');
  await T.start(1); await p.keyboard.press('2'); await p.waitForTimeout(300); ok(await T.at() === 1, '순서대로: 숫자만으론 안 넘어감', await T.at()); await p.keyboard.press('Escape'); await p.waitForTimeout(150);
  await T.start(T.N); ok(await p.locator('#presentation [data-action=nextSlide]').isDisabled() && !await p.locator('#presentation [data-action=prevSlide]').isDisabled(), '순서대로: 끝 쪽 [뒷페이지]만 꺼짐');
  await T.start(1); ok(await p.locator('#presentation [data-action=prevSlide]').isDisabled() && !await p.locator('#presentation [data-action=nextSlide]').isDisabled(), '순서대로: 1쪽 [앞페이지]만 꺼짐');
  await p.locator('#presentation [data-action=nextSlide]').click(); await p.waitForTimeout(450); ok(await T.at() === 2, '순서대로: [뒷페이지] 단추', await T.at());
  await T.start(1); { const q = await p.evaluate(() => { const r = document.querySelector('#presentationViewport [data-object-id=hubB]').getBoundingClientRect(); for (let y = r.top + 4; y < r.bottom; y += 6) for (let x = r.left + 4; x < r.right; x += 8) if (document.elementFromPoint(x, y)?.closest('[data-object-id=hubB]')) return { x, y }; }); await p.mouse.click(q.x, q.y); } await p.waitForTimeout(500); ok(await T.at() === 3, '순서대로: 카드 클릭은 카드로', await T.at());
  { await T.start(1); const v = await p.locator('#presentationViewport').boundingBox(); await p.mouse.click(v.x + 8, v.y + v.height - 8); await p.waitForTimeout(500); ok(await T.at() === 2, '순서대로: 빈 곳 클릭 = 다음 쪽', await T.at());
    await p.waitForTimeout(500); await p.mouse.wheel(0, 120); await p.waitForTimeout(500); ok(await T.at() === 3, '순서대로: 휠 아래 = 다음 쪽', await T.at()); }
  // 장 이동 포함
  await T.pick('chapter'); await T.go(2, ['ArrowRight'], 3, '장 포함: 1장 → 2장'); await T.go(3, ['ArrowLeft'], 2, '장 포함: 2장 → 1장'); await T.go(3, ['ArrowRight'], 3, '장 포함: 마지막 장에서 멈춤');
  ok(await p.evaluate(() => { const b = document.querySelector('#presentation [data-action=nextSlide]'); return b.disabled && /마지막 장/.test(b.title || b.dataset.pcTipTitle); }), '장 포함: 마지막 장 안내');
  await T.go(1, ['ArrowRight'], 1, '장 포함: 목차에서는 그대로'); await T.go(4, ['ArrowRight', 'ArrowRight'], 5, '장 포함: 장 안은 자동과 같음'); await T.go(2, ['2'], 5, '장 포함: 숫자 = 카드'); await T.go(5, ['ArrowUp'], 2, '장 포함: ↑ 위 단계');
  // 되돌리기 · 문서 데이터
  await T.pick('auto'); ok(await p.evaluate(() => localStorage.getItem('pc-nav-mode')) === null, '자동으로 되돌리면 저장 값 지움'); await T.go(2, ['ArrowRight'], 2, '되돌린 뒤 예전 동작');
  ok(await p.evaluate(() => JSON.stringify(Revival.getProject().pages)) === before, '문서 데이터 그대로');
  ok(!p.errs.length, '이동 규칙 오류 없음', JSON.stringify(p.errs)); await ctx.close();
}
// ② 메뉴 · 발표자 보기 · 다시 열기
async function menu(b) {
  const { ctx, p } = await open(b); let T = await kit(p);
  await p.evaluate(() => { const pr = JSON.parse(JSON.stringify(Revival.getProject())); for (const g of pr.pages) for (const o of g.objects) delete o.linkTo; Revival.importProject(pr); }); await p.waitForTimeout(400);
  await T.start(1); ok(await p.locator(BTN).isDisabled() && await p.locator(BTN).isVisible(), '연결 없는 문서: 단추는 그 자리에 꺼짐');
  await T.go(1, ['ArrowRight', 'ArrowDown'], 3, '연결 없는 문서: 예전처럼 순서대로'); await p.keyboard.press('Escape'); await p.waitForTimeout(200);
  await linkDoc(p); await p.waitForTimeout(500); T = await kit(p); await T.start(1);
  const vis = () => p.locator(POP).isVisible(), cur = () => p.evaluate(() => document.activeElement?.dataset?.navMode || document.activeElement?.dataset?.action || document.activeElement?.tagName);
  ok(!await vis(), '처음엔 메뉴 닫힘'); await p.locator(BTN).click(); ok(await vis() && await p.locator(BTN).getAttribute('aria-expanded') === 'true', '누르면 메뉴 열림');
  { const r = await p.evaluate(() => { const q = document.querySelector('#pcNavPop').getBoundingClientRect(), t = document.querySelector('#presentation .presentation-top').getBoundingClientRect(), it = [...document.querySelectorAll('#pcNavPop button')]; return { in: q.left >= 0 && q.right <= innerWidth && q.bottom <= innerHeight, below: q.top >= t.bottom - 2, n: it.length, over: it.some(x => x.scrollWidth > x.clientWidth + 1), chk: it.map(x => x.getAttribute('aria-checked')).join() }; }); ok(r.in && r.below && r.n === 3 && !r.over && r.chk === 'true,false,false', '메뉴 자리·항목 3개·고른 것 표시', JSON.stringify(r)); }
  { const v = await p.locator('#presentationViewport').boundingBox(); await p.mouse.click(v.x + 8, v.y + v.height - 8); await p.waitForTimeout(400); ok(!await vis() && await T.at() === 1, '바깥 클릭: 메뉴만 닫힘(쪽 그대로)', await T.at()); }
  await p.locator(BTN).click(); ok(await cur() === 'auto', '열면 고른 항목에 초점', await cur());
  await p.keyboard.press('ArrowDown'); ok(await cur() === 'line', '↓ 다음 항목'); await p.keyboard.press('ArrowUp'); await p.keyboard.press('ArrowUp'); ok(await cur() === 'chapter', '↑ 처음에서 끝으로'); ok(await T.at() === 1, '메뉴 안 화살표로는 쪽 안 넘김');
  await p.keyboard.press('Escape'); ok(!await vis() && await p.locator('#presentation').isVisible(), 'Esc: 메뉴만 닫힘(발표 계속)');
  await p.locator(BTN).click(); await p.keyboard.press('ArrowDown'); await p.keyboard.press('Enter'); await p.waitForTimeout(150); ok(/순서대로/.test(await p.locator(BTN).textContent()) && !await vis(), '키보드로 고르기');
  ok(/순서대로/.test(await p.evaluate(() => document.querySelector('#pcGoto')?.textContent || '')), '고르면 아래에 안내', await p.evaluate(() => document.querySelector('#pcGoto')?.textContent));
  await T.pick('line'); await p.keyboard.press('Space'); await p.waitForTimeout(450); ok(await T.at() === 2 && !await vis(), '마우스로 고른 뒤 Space = 바로 다음 쪽', await T.at());
  await p.locator(BTN).click(); await p.keyboard.press('ArrowRight'); await p.waitForTimeout(450); ok(await T.at() === 3 && !await vis(), '메뉴 열린 채 → : 메뉴 닫고 다음 쪽', await T.at());
  // 발표자 보기
  await T.start(1); { const [pv] = await Promise.all([ctx.waitForEvent('page'), p.locator('#presentation [data-action=presenterView]').click()]); await pv.waitForTimeout(700);
    const nx = () => pv.evaluate(() => ({ stage: document.querySelector('#pvNext .rv-stage')?.dataset.pageId || '', text: document.querySelector('#pvNext').textContent, badge: document.querySelectorAll('#pvCur .rv-navigation-number').length }));
    let r = await nx(); ok(r.stage === T.ids[1] && r.badge === 0, "발표자 보기(순서대로): '다음' = 2쪽, 숫자 배지 없음", r.badge);
    await pv.keyboard.press('ArrowRight'); await p.waitForTimeout(500); ok(await T.at() === 2, '발표자 보기 창에서 → = 다음 쪽', await T.at()); await pv.keyboard.press('0'); await p.waitForTimeout(500);
    await T.pick('auto'); await pv.waitForTimeout(300); r = await nx(); ok(!r.stage && /고르기/.test(r.text) && r.badge === 2, '발표자 보기: 방식 바꾸면 바로 따라감(카드 목록·배지 2)', r.badge); await pv.close(); }
  // 기억 · 저장본
  await T.pick('chapter'); await p.keyboard.press('Escape'); await p.waitForTimeout(300);
  await p.evaluate(id => Revival.go(id), T.ids[0]); await p.waitForTimeout(300);
  const [dl] = await Promise.all([p.waitForEvent('download'), p.keyboard.press('Control+s')]); const f2 = path.join(require('os').tmpdir(), `t_v73_${process.pid}.html`); await dl.saveAs(f2);
  await p.goto('file://' + f2); await p.waitForTimeout(1500); ok(await p.locator('#presentation').isVisible() && /장 포함/.test(await p.locator(BTN).textContent()) && !await vis(), '저장본: 발표로 열려도 기억한 방식', await p.locator(BTN).textContent());
  ok(await p.locator(BTN).count() === 1 && await p.locator(POP).count() === 1, '저장본: 단추·메뉴 하나씩'); { const t2 = await kit(p); await t2.go(2, ['ArrowRight'], 3, '저장본: 장 이동 됨'); }
  require('fs').unlinkSync(f2);
  { const km = await p.evaluate(() => Revival.keymap().filter(k => k.when === '발표').map(k => k.does).join(' | ')); ok((km.match(/\[이동/g) || []).length === 3, '단축키 표: 이동 방식 안내 3곳'); }
  ok(!p.errs.length, '메뉴 오류 없음', JSON.stringify(p.errs)); await ctx.close();
}
// ③ 화면 폭: 도구줄이 화면 안, 단추 안 겹침, 메뉴가 화면 안(영상 쪽 포함)
async function widths(b) {
  const { ctx, p } = await open(b); await linkDoc(p); await p.waitForTimeout(400); const T = await kit(p);
  const media = await p.evaluate(() => Revival.getProject().pages.findIndex(g => g.objects.some(o => ['video', 'audio'].includes(o.kind) && !o.hidden && !o.unplaced)) + 1);
  for (const [w, h] of [[1920, 1080], [1366, 768], [1280, 597], [1093, 491], [1024, 600], [900, 600], [780, 600], [700, 700], [390, 800]]) {
    await p.setViewportSize({ width: w, height: h });
    for (const n of media ? [1, media] : [1]) { await T.start(n); await T.pick('line'); await p.locator(BTN).click(); await p.waitForTimeout(180);
      const r = await p.evaluate(() => { const t = document.querySelector('#presentation .presentation-top').getBoundingClientRect(), B = [...document.querySelectorAll('#presentation .presentation-top button')].filter(x => x.offsetWidth && !x.closest('#rvVolumePopover')).map(x => x.getBoundingClientRect()).sort((a, c) => a.left - c.left), q = document.querySelector('#pcNavPop').getBoundingClientRect();
        let hit = 0; for (let i = 1; i < B.length; i++) if (B[i].left < B[i - 1].right - 1) hit++; return { top: [Math.round(t.left), Math.round(t.right)], last: Math.round(B.at(-1).right), first: Math.round(B[0].left), hit, pop: [q.left, q.right, q.bottom].map(Math.round) }; });
      if (w >= 700) ok(r.first >= 0 && r.last <= w && r.hit === 0, `${w}×${h} ${n}쪽: 도구줄 단추 화면 안·안 겹침`, JSON.stringify(r)); ok(r.pop[0] >= 0 && r.pop[1] <= w && r.pop[2] <= h, `${w}×${h} ${n}쪽: 메뉴 화면 안`, r.pop.join()); await p.keyboard.press('Escape'); } }
  // 영상 칸이 보일 때(단추 3개 더): v12.72에서 들어가던 폭은 그대로 들어감
  await p.keyboard.press('Escape'); await T.start(1); await p.evaluate(() => { document.querySelector('#rvPresentationMediaControls').hidden = false; });
  for (const w of [1500, 1141, 1140, 1093, 1024, 1010, 900]) { await p.setViewportSize({ width: w, height: 600 }); await p.waitForTimeout(260);
    const r = await p.evaluate(() => { const B = [...document.querySelectorAll('#presentation .presentation-top button')].filter(x => x.offsetWidth && !x.closest('#rvVolumePopover')).map(x => x.getBoundingClientRect()); return [Math.min(...B.map(x => x.left)), Math.max(...B.map(x => x.right))].map(Math.round); }); ok(r[0] >= 0 && r[1] <= w, `영상 칸 보임 ${w} 폭: 도구줄 화면 안`, r.join()); }
  ok(!p.errs.length, '화면 폭 오류 없음', JSON.stringify(p.errs)); await ctx.close();
}
// ④ 켬·끔 = 토글 스위치
async function switches(b) {
  const { ctx, p } = await open(b); const T = await kit(p);
  const css = (s, before) => p.evaluate(([s, before]) => { const e = document.querySelector(s); if (!e) return null; const c = getComputedStyle(e), k = getComputedStyle(e, '::before'); return { w: Math.round(e.getBoundingClientRect().width), bg: c.backgroundColor, ap: c.appearance, x: k.transform === 'none' ? 0 : +k.transform.split(',')[4], round: k.borderRadius }; }, [s, before]);
  const openAll = () => p.evaluate(() => document.querySelectorAll('#inspector details').forEach(d => d.open = true));
  const pickKind = async k => { await p.evaluate(k => { for (const g of Revival.getProject().pages) { const o = g.objects.find(o => o.kind === k && !o.hidden && !o.unplaced); if (o) { Revival.go(g.id); Revival.selectOne(o.id); return; } } }, k); await p.waitForTimeout(300); await openAll(); await p.waitForTimeout(200); };
  const BLUE = 'rgb(37, 99, 235)';
  // 발표: 클릭 넘김
  await T.start(1); const C = '#presentation [data-action=pcClickNext]';
  ok(await p.locator(C).getAttribute('role') === 'switch' && await p.locator(C).getAttribute('aria-checked') === 'true', '[클릭 넘김] = 스위치(기본 켬)');
  { const a = await css(C + ' .pc-sw'); await p.locator(C).click(); await p.waitForTimeout(350); const z = await css(C + ' .pc-sw'); ok(a.bg === BLUE && a.x > 8 && z.bg !== BLUE && z.x === 0, '켬 = 파랑·오른쪽, 끔 = 회색·왼쪽', JSON.stringify([a, z]));
    ok(!/켬|끔/.test(await p.locator(C).innerText()), '글자는 그대로(켬·끔 글자 없음)', (await p.locator(C).innerText()).trim()); const w1 = (await p.locator(C).boundingBox()).width; await p.locator(C).click(); await p.waitForTimeout(350); ok(Math.abs((await p.locator(C).boundingBox()).width - w1) < 1, '켜고 꺼도 단추 폭 그대로'); }
  await p.locator(C).focus(); await p.keyboard.press('Tab'); await p.keyboard.press('Shift+Tab'); await p.keyboard.press('Space'); await p.waitForTimeout(250); ok(await p.locator(C).getAttribute('aria-checked') === 'false' && await T.at() === 1, '키보드 Space로 켜고 끔(쪽 그대로)'); await p.locator(C).click();
  await p.keyboard.press('Escape'); await p.waitForTimeout(300);
  // 상세 설정
  const same = (o, m, on) => ok(o && o.ap === 'none' && o.w === 34 && (o.bg === BLUE) === on, m, JSON.stringify(o));
  await pickKind('chart'); same(await css('#inspector [data-chart-opt=thousands]'), '그래프 천 단위 쉼표 = 스위치', true);
  { const v = () => p.evaluate(() => Revival.getProject().pages.flatMap(g => g.objects).find(o => o.id === Revival.getSelected()[0]).chart.thousands !== false), a = await v(); await p.locator('#inspector [data-chart-opt=thousands]').click(); await p.waitForTimeout(300); ok(await v() === !a, '눌러서 값 바뀜(그래프)'); }
  await pickKind('table'); const box = async (sel, m) => ok(await p.evaluate(q => { const e = document.querySelector(q); return !!e && getComputedStyle(e).appearance !== 'none'; }, sel), m + ' = 체크칸 그대로'); await box('#inspector [data-table-style=bold]', '선택 셀 글자 굵게'); await box('#inspector [data-prop=locked]', '배치 잠금');
  await pickKind('chart'); await p.evaluate(() => document.querySelector('#inspector [data-action=pcColumns]').click()); await p.waitForTimeout(500);
  for (const i of ['pcHeaders', 'pcTotals', 'pcKeep']) await box('#' + i, '그래프 데이터 창 ' + i); await p.keyboard.press('Escape'); await p.waitForTimeout(200);
  // 페이지 설정: 양식 장식선
  await p.evaluate(() => { Revival.go(Revival.getProject().pages[0].id); document.querySelector('[data-inspector-tab=page]').click(); }); await p.waitForTimeout(300); await openAll(); const D = '#inspector [data-action=pageToggleDecor]';
  ok(await p.locator(D).getAttribute('aria-checked') === 'false', '양식 장식선 숨기기 = 스위치(기본 끔)'); await p.locator(D).click(); await p.waitForTimeout(400); await openAll();
  ok(await p.locator(D).getAttribute('aria-checked') === 'true' && await p.evaluate(() => Revival.getCurrentPage().hideDecor === true) && /숨기기/.test(await p.locator(D).innerText()), '켜면 숨김 · 글자 그대로'); await p.locator(D).click(); await p.waitForTimeout(300); ok(await p.evaluate(() => !('hideDecor' in Revival.getCurrentPage())), '끄면 저장 값 없음');
  await box('#rvDiscardUnplacedOnChange', '미배치 콘텐츠 삭제');
  ok(!p.errs.length, '스위치 오류 없음', JSON.stringify(p.errs)); await ctx.close();
}
(async () => {
  const b = await chromium.launch();
  await Promise.all([rules(b), menu(b), widths(b), switches(b)]);
  await b.close(); console.log(`== ${pass}/${pass + fail} 통과`); process.exit(fail ? 1 : 0);
})().catch(e => { console.log('FAIL 예외 ' + e.message); console.log(`== ${pass}/${pass + fail + 1} 통과`); process.exit(1); });
