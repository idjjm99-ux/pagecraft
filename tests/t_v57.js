// v12.57.0 시험(노드 Playwright): node tests/t_v57.js <PageCraft_v12.57.0_Lite.html>
// 사용법 자동 시연 · 연습 페이지: 사용법 동안 연습 문서로 바꿔 끼우고, 단계마다 가짜 마우스가 실제 단추를 눌러 보임. 끝나면 내 문서·기록 그대로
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

  // 도우미
  const until = async (p, fn, arg, ms = 8000) => { const t0 = Date.now(); while (Date.now() - t0 < ms) { if (await p.evaluate(fn, arg).catch(() => false)) return true; await p.waitForTimeout(120); } return false; };
  const fresh = async (vp = { width: 1366, height: 768 }, keepAsk = false) => { const b = await chromium.launch(); const ctx = await b.newContext({ viewport: vp, acceptDownloads: true }); const p = await ctx.newPage(); p.errs = []; p.on('pageerror', e => p.errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' || /guide demo/.test(m.text())) p.errs.push('console: ' + m.text()); }); p.on('dialog', d => d.accept()); p.downloads = 0; p.on('download', () => p.downloads++); await p.goto('file://' + file); await p.waitForTimeout(3000); if (!keepAsk) { await p.keyboard.press('Escape'); await p.waitForTimeout(300); } return { b, p }; };
  const snap = p => p.evaluate(() => ({ proj: JSON.stringify(Revival.getProject()), hist: JSON.stringify(Revival.historyDiagnostics()), sel: Revival.getSelected().join(), title: document.getElementById('projectTitle').value, draft: Object.keys(localStorage).filter(k => /^page-workshop/.test(k)).sort().map(k => k + '=' + localStorage[k]).join('|') }));
  const step = p => p.evaluate(() => document.querySelector('.rv-guide-card h3')?.textContent || null);
  const goStep = async (p, title) => { for (let i = 0; i < 16; i++) { if (await step(p) === title) return true; await p.keyboard.press('Enter'); await p.waitForTimeout(160); } return false; };
  const geo = p => p.evaluate(() => { const R = e => e && e.getBoundingClientRect(), s = R(document.querySelector('.rv-guide-spot')), c = R(document.querySelector('.rv-guide-card')), t = document.getElementById('pcToast'), tr = t && t.classList.contains('is-in') ? R(t) : null, cur = R(document.querySelector('.rv-guide .pc-guide-cursor'));
    const hit = (a, b) => !!a && !!b && a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom;
    const ns = document.querySelector('.rv-guide-spot')?.classList.contains('pc-nospot');
    return { ns, spotCard: !ns && hit({ left: s.left + 6, right: s.right - 6, top: s.top + 6, bottom: s.bottom - 6 }, c), toastCard: hit(tr, c), cardIn: c.top >= 0 && c.bottom <= innerHeight + 1, cur: cur && [Math.round(cur.left), Math.round(cur.top)] }; });
  const prObj = (p, id) => p.evaluate(id => { const o = Revival.getCurrentPage().objects.find(o => o.id === id); return o ? JSON.parse(JSON.stringify(o)) : null; }, id);

  // ── 1) 사용법 = 연습 페이지에서 14단계 자동 시연, 끝나면 내 문서 그대로 (1366×768) ──
  { const { b, p } = await fresh();
    // 내 문서: 개체 하나 옮겨 실행 취소 기록 1개 + 고름
    await p.keyboard.press('Escape'); await p.evaluate(() => Revival.go(Revival.getProject().pages[1].id)); await p.waitForTimeout(500);
    const mine = await p.evaluate(() => Revival.getCurrentPage().objects.find(o => !o.locked && o.kind === 'shape').id);
    await p.evaluate(id => Revival.selectOne(id), mine); await p.waitForTimeout(300); const x0 = (await prObj(p, mine)).x;
    // 방향키로 옮기고 0.4초(기록 확정) 안에 바로 사용법 → 이동이 내 문서 기록으로 먼저 확정돼야 함
    await p.keyboard.press('ArrowRight'); await p.evaluate(() => document.querySelector('.header-actions [data-action=showGuide]').click()); await p.waitForTimeout(500);
    const before = await p.evaluate(() => ({ sel: '', title: '', draft: Object.keys(localStorage).filter(k => /^page-workshop/.test(k)).sort().map(k => k + '=' + localStorage[k]).join('|') }));
    const pr = await p.evaluate(() => ({ t: Revival.getProject().title, n: Revival.getProject().pages.length, ids: Revival.getCurrentPage().objects.map(o => o.id).join(), h: Revival.historyDiagnostics().undo, html: document.documentElement.classList.contains('pc-practice'), name: document.getElementById('projectTitle').value }));
    ok(pr.t === '연습 페이지' && pr.n === 1 && /pcpr-title/.test(pr.ids) && /pcpr-body/.test(pr.ids) && pr.h === 0 && pr.html && pr.name === '연습 페이지', '사용법 열면 연습 페이지 한 장(제목 잠김·글상자·도형), 실행 취소 기록 0', JSON.stringify(pr));
    ok((await prObj(p, 'pcpr-title')).locked && !(await prObj(p, 'pcpr-body')).locked, '연습 제목은 잠김(잠금 시연용), 글상자는 풀림');
    const G = {}, cursors = [];
    const chk = async (name, fn, arg) => { const r = await until(p, fn, arg); const g = await geo(p); G[name] = g; cursors.push(g.cur ? g.cur.join(',') : '-'); return r; };
    ok(await chk('1', () => Revival.getProject().pages.length === 2 && !!document.querySelector('.rv-guide .pc-guide-cursor')), '1 페이지 추가: 마우스가 [페이지 추가] 눌러 연습 문서에 실제로 한 장 더함');
    ok(await until(p, () => { const s = document.querySelector('.rv-guide-spot').getBoundingClientRect(), t = document.querySelectorAll('#pageList .page-row')[1]?.getBoundingClientRect(); return t && s.left <= t.left + 1 && s.right >= t.right - 1 && s.top <= t.top + 1 && s.bottom >= t.bottom - 1 && s.height < t.height + 40; }), '1 새 썸네일만 짚음');
    await p.keyboard.press('Enter');
    ok(await chk('2', () => Revival.getSelected()[0] === 'pcpr-body' && document.getElementById('quickBar').classList.contains('rv-qb-expanded') && !!document.querySelector('#quickBar #fontFamily')?.getClientRects().length), '2 글씨: 글상자 골라 간편편집바, ⋯ 더보기 실제로 펼침(글꼴 칸 보임)');
    await p.waitForTimeout(400); { const g = await geo(p); ok(!g.spotCard && g.cardIn, '2 카드가 간편편집바를 안 가림(위로 비킴)', JSON.stringify(g)); }
    await p.keyboard.press('Enter');
    ok(await p.evaluate(() => Revival.getSelected().length === 0 && document.getElementById('quickBar').hidden && localStorage.getItem('pc-qb-more') !== '1'), '2→3 넘기면 고름·펼침 원래대로');
    ok(await chk('3', () => document.getElementById('pcFindInput').value === '투명' && /배경 투명도/.test(document.getElementById('pcFindList').textContent)), "3 설정 찾기: '투명' 한 글자씩 입력돼 '배경 투명도' 뜸");
    await p.keyboard.press('Enter');
    ok(await p.evaluate(() => document.getElementById('pcFindInput').value === ''), '3→4 찾기 칸 비움');
    ok(await chk('4', () => { const o = Revival.getCurrentPage().objects.find(o => o.text === '새 도형'); return !!o && o.x === 602 && Revival.getSelected()[0] === o.id; }), '4 도형: 새 도형 넣고 끌어 옮김(x 840 → 602)');
    await p.keyboard.press('Enter');
    ok(await chk('5', () => (Revival.getCurrentPage().pageBgColor || '').toUpperCase() === '#FFF4D6'), '5 배경색: 위 도구줄 페이지 배경 칸으로 실제로 칠함');
    await p.keyboard.press('Enter'); const th0 = await p.evaluate(() => Revival.getCurrentPage().themeId);
    ok(await chk('6', t => Revival.getCurrentPage().themeId !== t, th0), '6 테마: 테마 칸에서 다른 테마로 바꿈');
    await p.keyboard.press('Enter');
    ok(await chk('7', () => !!Revival.getCurrentPage().mirrored), '7 좌우 교환: 페이지 설정 탭 → 좌우 교환 실제로 누름');
    await p.keyboard.press('Enter');
    ok(await chk('8', () => Revival.getSelected()[0] === 'pcpr-title' && document.querySelector('#quickBar [data-action=locked]')?.dataset.lockState === 'locked' && !!document.getElementById('pcLockPop')), '8 배치 잠금: 잠긴 제목 골라 빨간 자물쇠 → 배치 잠금 창 열림');
    await p.keyboard.press('Enter');
    ok(await p.evaluate(() => !document.getElementById('pcLockPop')), '8→9 잠금 창 닫힘');
    ok(await chk('9', () => { const o = Revival.getCurrentPage().objects.find(o => o.kind === 'table'); const s = document.querySelector('#inspector details[data-accordion="table"] > summary'); return !!o && Revival.getSelected()[0] === o.id && !!s && s.getClientRects().length && !document.querySelector('.rv-guide-spot').classList.contains('pc-nospot') && Math.abs(document.querySelector('.rv-guide-spot').getBoundingClientRect().top - s.getBoundingClientRect().top) < 12; }), '9 표: 표 넣고 골라 오른쪽 표 설정 칸 짚음');
    await p.keyboard.press('Enter'); const hu = await p.evaluate(() => Revival.historyDiagnostics().undo);
    ok(await chk('10', () => { const c = document.querySelector('.rv-guide .pc-guide-cursor')?.getBoundingClientRect(), m = document.querySelector('.ribbon [data-action=media]').getBoundingClientRect(); return c && c.left >= m.left && c.left <= m.right && c.top >= m.top && c.top <= m.bottom; }), '10 영상: 마우스가 [미디어] 짚음(파일 창은 안 엶)');
    await p.keyboard.press('Enter');
    ok(await chk('11', () => { const s = document.querySelector('#inspector [data-prop=transitionType]'); return !!s && s.getClientRects().length > 0 && document.querySelector('#inspector').dataset.panel === 'page'; }), '11 화면 전환: 페이지 설정 탭 열어 전환 칸 짚음');
    await p.keyboard.press('Enter'); await p.waitForTimeout(1500);
    ok(await until(p, () => Revival.historyDiagnostics().redo === 1, null, 3000), '12 실행 취소: 실제로 한 번 되돌림');
    ok(await chk('12', h => Revival.historyDiagnostics().redo === 0 && Revival.historyDiagnostics().undo === h, hu), '12 다시 실행: 다시 살림(기록 그대로)');
    await p.keyboard.press('Enter');
    ok(await chk('13', () => !document.getElementById('pcSavePanel').hidden), '13 저장: 저장 ▾ 메뉴 실제로 열림');
    await p.keyboard.press('Enter');
    ok(await p.evaluate(() => document.getElementById('pcSavePanel').hidden), '13→14 저장 메뉴 닫힘');
    ok(await chk('14', () => { const c = document.querySelector('.rv-guide .pc-guide-cursor')?.getBoundingClientRect(), m = document.querySelector('.header-actions [data-action=present]').getBoundingClientRect(); return c && c.left >= m.left && c.left <= m.right; }) && await p.evaluate(() => document.getElementById('presentation').hidden), '14 발표: 마우스가 [발표] 짚음(발표는 안 시작)');
    const badCard = Object.entries(G).filter(([k, g]) => g.spotCard || g.toastCard || !g.cardIn).map(([k, g]) => k + JSON.stringify(g));
    ok(!badCard.length, '모든 단계: 카드가 짚은 곳·알림을 안 가림, 화면 안', badCard.join(' '));
    ok(new Set(cursors).size >= 10, '마우스가 단계마다 다른 자리로 움직임', cursors.join(' '));
    ok(await p.evaluate(() => /▶ 다시 보기/.test(document.querySelector('.rv-guide-card').textContent) && /직접 해 보기/.test(document.querySelector('.rv-guide-card').textContent)), '카드에 [▶ 다시 보기]·[직접 해 보기]');
    await p.keyboard.press('Enter'); await p.waitForTimeout(800);
    const after = await snap(p);
    ok(await p.locator('.rv-guide').count() === 0 && !await p.evaluate(() => document.documentElement.classList.contains('pc-practice')), '끝 → 안내·연습 표시 사라짐');
    const pg = await p.evaluate(() => Revival.getProject().pages.length);
    ok(pg > 2 && (await prObj(p, mine))?.x === x0 + 1, '끝나면 내 문서로(방향키 이동 그대로)', 'x ' + (await prObj(p, mine))?.x);
    ok(JSON.parse(after.hist).undo === 1 && JSON.parse(after.hist).redo === 0 && after.sel === mine && after.title !== '연습 페이지', '실행 취소 기록(1)·고름·문서 제목 그대로', after.hist + ' ' + after.sel);
    ok(after.draft === before.draft, '연습 중 임시저장 안 함(브라우저 임시저장본 그대로)');
    await p.keyboard.press('Control+z'); await p.waitForTimeout(400);
    ok((await prObj(p, mine)).x === x0, '돌아온 뒤 Ctrl+Z = 사용법 직전 방향키 이동 되돌림', String((await prObj(p, mine)).x) + ' vs ' + x0);
    ok(!p.errs.length, '자동 시연 오류 없음', JSON.stringify(p.errs)); await b.close(); }

  // ── 2) 다시 보기 · 빨리 넘기기 · Esc ──
  { const { b, p } = await fresh(); const before = await snap(p);
    await p.click('.header-actions [data-action=showGuide]'); await p.waitForTimeout(300);
    for (let i = 0; i < 14; i++) { await p.keyboard.press('Enter'); await p.waitForTimeout(90); }
    await p.waitForTimeout(800);
    ok(await p.locator('.rv-guide').count() === 0 && (await snap(p)).proj === before.proj, '빨리 넘겨 끝까지 → 시연 중단, 내 문서 그대로');
    await p.click('.header-actions [data-action=showGuide]'); await p.waitForTimeout(300); await goStep(p, '도형');
    await until(p, () => Revival.getCurrentPage().objects.filter(o => o.text === '새 도형').length === 1);
    await p.waitForTimeout(1200); await p.click('.rv-guide [data-guide=try]');
    ok(await until(p, () => Revival.getCurrentPage().objects.filter(o => o.text === '새 도형').length === 2), '[▶ 다시 보기] → 시연 다시(도형 하나 더)');
    await p.click('.rv-guide [data-guide=try]'); await p.waitForTimeout(150); await p.keyboard.press('Escape'); await p.waitForTimeout(1500);
    const a = await snap(p);
    ok(await p.locator('.rv-guide').count() === 0 && a.proj === before.proj && a.draft === before.draft, '시연 중 Esc → 바로 내 문서, 늦게 끝난 시연도 문서에 안 닿음');
    ok(!p.errs.length, '다시 보기·Esc 오류 없음', JSON.stringify(p.errs)); await b.close(); }

  // ── 3) 직접 해 보기: 안내 걷고 연습 페이지에서 마음대로 ──
  { const { b, p } = await fresh(); const before = await snap(p);
    await p.click('.header-actions [data-action=showGuide]'); await p.waitForTimeout(300); await goStep(p, '글씨'); await p.waitForTimeout(300);
    await p.click('.rv-guide [data-guide=free]'); await p.waitForTimeout(500);
    const f = await p.evaluate(() => { const bar = document.getElementById('pcPracticeBar'), r = bar?.getBoundingClientRect(), v = document.getElementById('stageViewport').getBoundingClientRect(); return { guide: !!document.querySelector('.rv-guide'), bar: !!bar, txt: bar?.textContent, inStage: r && r.left >= v.left && r.right <= v.right && r.top >= v.top, title: Revival.getProject().title }; });
    ok(!f.guide && f.bar && /사용법 이어 보기/.test(f.txt) && /내 문서로 돌아가기/.test(f.txt) && f.inStage && f.title === '연습 페이지', '직접 해 보기 → 안내 걷힘, 편집 칸 위에 연습 띠([사용법 이어 보기][내 문서로 돌아가기])', JSON.stringify(f));
    await p.evaluate(() => Revival.selectOne('pcpr-body')); await p.keyboard.press('Delete'); await p.waitForTimeout(300);
    ok(!await prObj(p, 'pcpr-body'), '연습 페이지에서 실제로 고침(글상자 지움)');
    await p.keyboard.press('Control+s'); await p.waitForTimeout(800);
    ok(p.downloads === 0 && /연습 페이지는 저장/.test(await p.evaluate(() => document.getElementById('pcToast')?.textContent || '')), 'Ctrl+S → 저장 안 하고 알림');
    await p.click('#pcSaveMenu .pc-save-toggle'); await p.click('#pcSavePanel [data-action=saveJSON]'); await p.waitForTimeout(600);
    ok(p.downloads === 0, '저장 메뉴 [자료만 저장]도 막힘');
    ok((await snap(p)).draft === before.draft, '연습 중 고쳐도 임시저장본 그대로');
    await p.click('#pcPracticeBar [data-pc-pr=guide]'); await p.waitForTimeout(500);
    ok(await step(p) === '글씨' && !await p.evaluate(() => !!document.getElementById('pcPracticeBar')) && await p.evaluate(() => Revival.getProject().title === '연습 페이지'), '[사용법 이어 보기] → 보던 단계(글씨)부터, 연습 페이지 그대로');
    await p.click('.rv-guide [data-guide=free]'); await p.waitForTimeout(300);
    await p.click('#pcPracticeBar [data-pc-pr=back]'); await p.waitForTimeout(600);
    const a = await snap(p);
    ok(a.proj === before.proj && a.hist === before.hist && !await p.evaluate(() => !!document.getElementById('pcPracticeBar') || document.documentElement.classList.contains('pc-practice')), '[내 문서로 돌아가기] → 내 문서·기록 그대로, 띠 사라짐');
    // 연습 중 새 문서 = 연습 끝, 새 문서로
    await p.click('.header-actions [data-action=showGuide]'); await p.waitForTimeout(300); await p.click('.rv-guide [data-guide=free]'); await p.waitForTimeout(300);
    await p.click('.header-actions [data-action=new]'); await p.waitForTimeout(800);
    const n = await p.evaluate(() => ({ t: Revival.getProject().title, bar: !!document.getElementById('pcPracticeBar'), pr: !!window.pcPractice }));
    ok(n.t === '새 프레젠테이션' && !n.bar && !n.pr, '연습 중 [새 문서] → 연습 끝, 새 문서(되돌아가기 없음)', JSON.stringify(n));
    ok(!p.errs.length, '직접 해 보기 오류 없음', JSON.stringify(p.errs)); await b.close(); }

  // ── 4) 처음 안내 · 작은 화면 ──
  { const { b, p } = await fresh(undefined, true);
    const ask = await p.locator('.rv-guide-card').textContent();
    ok(/연습 페이지/.test(ask) && /내 문서는 그대로/.test(ask), '처음 안내 문구: 연습 페이지에서 보여 줌·내 문서 그대로', ask.replace(/\s+/g, ' ').slice(0, 80));
    await p.click('.rv-guide [data-guide=later]'); await p.waitForTimeout(300);
    ok(await p.evaluate(() => !window.pcPractice && Revival.getProject().title !== '연습 페이지'), '[괜찮아요] → 연습 페이지로 안 바뀜'); await b.close(); }
  for (const [w, h] of [[1093, 491], [1920, 1080]]) {
    const { b, p } = await fresh({ width: w, height: h }, true); const L = `${w}×${h}`; const before = await snap(p);
    await p.click('.rv-guide [data-guide=start]'); const bad = [], ns = [];
    for (let i = 0; i < 14; i++) { await p.waitForTimeout(4800); const g = await geo(p), t = await step(p); if (g.ns) ns.push(t); if (g.spotCard || g.toastCard || !g.cardIn) bad.push(t + JSON.stringify(g)); await p.keyboard.press('Enter'); }
    await p.waitForTimeout(800);
    ok(!ns.length, `${L}: 14단계 모두 실제 자리를 짚음`, ns.join(','));
    ok(!bad.length, `${L}: 카드가 짚은 곳·알림을 안 가림`, bad.join(' '));
    ok((await snap(p)).proj === before.proj && !p.errs.length, `${L}: 끝나면 내 문서 그대로·오류 없음`, JSON.stringify(p.errs)); await b.close(); }
  console.log(`== ${pass}/${pass + fail} 통과`); process.exit(fail ? 1 : 0);
})().catch(e => { console.log('FAIL 예외 ' + e.message); console.log(`== ${pass}/${pass + fail + 1} 통과`); process.exit(1); });
