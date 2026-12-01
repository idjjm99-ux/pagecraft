// v12.57.0 시험(노드 Playwright): node tests/t_v57.js <PageCraft_v12.57.0_Lite.html>
// 사용법 카드 안 움직이는 그림: 14단계마다 카드 안 가짜 화면 + 마우스(되풀이). 실제 문서·화면은 안 건드림. 연습 페이지 없음
const { chromium } = require('playwright'); const path = require('path');
let pass = 0, fail = 0;
const ok = (c, m, x = '') => { c ? pass++ : fail++; console.log((c ? 'PASS ' : 'FAIL ') + m + ' ' + (x || '')); };
const file = path.resolve(process.argv[2]);
const pcVer = async (p, file) => { const bv = await p.evaluate(() => Revival.buildVersion()), v = (path.basename(file).match(/v(\d+\.\d+\.\d+)/) || [])[1] || (bv.match(/v(\d+\.\d+\.\d+)/) || [])[1], sig = await p.locator('#rv-app-signature').textContent(); return { v, bv, sig, okV: bv.startsWith('PageCraft v' + v), okSig: sig.includes('v' + v) }; };
async function guidePage(vp, opt = {}) {
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: vp, ...opt }); const p = await ctx.newPage(); p.errs = []; p.on('pageerror', e => p.errs.push(e.message));
  await p.goto('file://' + file); await p.waitForTimeout(3000); return { b, p };
}
const until = async (p, fn, arg, ms = 9000) => { const t = Date.now(); while (Date.now() - t < ms) { if (await p.evaluate(fn, arg).catch(() => false)) return true; await p.waitForTimeout(120); } return false; };
const KEYS = ['addPage', 'text', 'find', 'shape', 'bg', 'theme', 'swap', 'lock', 'table', 'media', 'trans', 'undo', 'save', 'present'];
const geo = p => p.evaluate(() => { const c = document.querySelector('.rv-guide-card').getBoundingClientRect(), s = document.querySelector('.rv-guide-spot'), r = s.getBoundingClientRect(), a = document.querySelector('.rv-guide-card .pc-ga');
  return { t: document.querySelector('.rv-guide-card h3')?.textContent, ga: a?.dataset.ga || '', w: Math.round(c.width), inView: c.top >= 0 && c.bottom <= innerHeight && c.left >= 0 && c.right <= innerWidth,
    cover: !s.classList.contains('pc-nospot') && r.right > c.left && r.left < c.right && r.bottom > c.top && r.top < c.bottom }; });

(async () => {
  // ── 1) 버전·질문 카드·14단계 그림 ──
  { const { b, p } = await guidePage({ width: 1500, height: 950 });
    { const r = await pcVer(p, file); ok(r.okV, '버전 = 파일 이름 v' + r.v, r.bv); ok(r.okSig, '서명 버전', r.sig); }
    ok(await p.evaluate(() => typeof window.pcPracticeOff === 'undefined' && !document.getElementById('pcPracticeBar') && !document.querySelector('[data-guide=free]')), '연습 페이지 없음(보류본 기능 안 들어감)');
    ok(await p.evaluate(() => { const c = document.querySelector('.rv-guide-card'); return !!c && !c.classList.contains('pc-ga-card') && !c.querySelector('.pc-ga') && Math.round(c.getBoundingClientRect().width) === 420; }), '첫 질문 카드는 그림 없이 그대로(넓이 420)');
    const proj0 = await p.evaluate(() => JSON.stringify(Revival.getProject())), hist0 = await p.evaluate(() => JSON.stringify(Revival.historyDiagnostics()));
    await p.click('.rv-guide [data-guide=start]'); await p.waitForTimeout(400);
    const G = [];
    for (let i = 0; i < 14; i++) { await p.waitForTimeout(350); G.push(await geo(p)); await p.keyboard.press('Enter'); }
    ok(G.map(g => g.ga).join() === KEYS.join(), '14단계 모두 그림(단계마다 다른 장면)', G.map(g => g.ga).join());
    ok(G.every(g => g.w === 600 && g.inView), '그림 카드 넓이 600·화면 안', G.filter(g => g.w !== 600 || !g.inView).map(g => g.t).join());
    ok(G.every(g => !g.cover), '1500×950: 카드가 짚은 단추 안 가림', G.filter(g => g.cover).map(g => g.t).join());
    await p.waitForTimeout(400);
    ok(await p.locator('.rv-guide').count() === 0, '끝 → 안내 닫힘');
    ok(await p.evaluate(() => JSON.stringify(Revival.getProject())) === proj0 && await p.evaluate(() => JSON.stringify(Revival.historyDiagnostics())) === hist0, '사용법 전부 본 뒤 문서·실행 취소 기록 그대로');
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await b.close(); }

  // ── 2) 그림이 실제로 움직임: 마우스 자리 바뀜·장면 바뀜·되풀이, 넘기면 앞 그림 멈춤 ──
  { const { b, p } = await guidePage({ width: 1500, height: 950 });
    await p.click('.rv-guide [data-guide=start]'); for (let i = 0; i < 3; i++) { await p.keyboard.press('Enter'); await p.waitForTimeout(150); } // 4 도형
    const cur = () => p.evaluate(() => document.querySelector('.pc-ga .pga-cur')?.style.transform || '');
    const c0 = await cur(); await p.waitForTimeout(1300); const c1 = await cur();
    ok(c0 && c1 && c0 !== c1, '4 도형: 마우스가 움직임', c0 + ' → ' + c1);
    ok(await until(p, () => document.querySelector('.pc-ga .pga-sh')?.classList.contains('on')), '4 도형: [도형] 눌러 도형 나타남');
    ok(await until(p, () => document.querySelector('.pc-ga .pga-sh')?.classList.contains('rot') && /left: 84px/.test(document.querySelector('.pc-ga .pga-sh').getAttribute('style'))), '4 도형: 끌어 옮기고·키우고·돌림');
    ok(await until(p, () => !document.querySelector('.pc-ga .pga-sh')?.classList.contains('on'), null, 6000), '4 도형: 끝나면 처음 장면부터 다시(되풀이)');
    const run0 = await p.evaluate(() => document.querySelector('.pc-ga').dataset.run);
    await p.keyboard.press('Enter'); await p.waitForTimeout(300);
    ok(await p.evaluate(r => { const a = document.querySelectorAll('.pc-ga'); return a.length === 1 && a[0].dataset.ga === 'bg' && a[0].dataset.run !== r; }, run0), '다음 단계 → 그림 하나만(앞 그림은 떼어져 멈춤)');
    ok(await until(p, () => document.querySelector('.pc-ga .pga-sl')?.classList.contains('bgy')), '5 배경색: 노랑 골라 바탕 칠함');
    await p.keyboard.press('Enter'); await p.keyboard.press('Enter'); await p.waitForTimeout(200); // 7 좌우 교환
    ok(await until(p, () => /left: 60px/.test(document.querySelector('.pc-ga .pga-img')?.getAttribute('style') || '')), '7 좌우 교환: 그림이 오른쪽으로');
    await p.keyboard.press('Enter'); await p.waitForTimeout(200); // 8 잠금
    ok(await until(p, () => document.querySelector('.pc-ga .pga-tst')?.classList.contains('on')), '8 잠금: 끌면 알림 [풀기]');
    ok(await until(p, () => document.querySelector('.pc-ga .pga-lock')?.classList.contains('open')), '8 잠금: 풀기 눌러 풀림');
    await p.click('.rv-guide [data-guide=skip]'); await p.waitForTimeout(2500);
    ok(await p.evaluate(() => !document.querySelector('.pc-ga') && !document.querySelector('.rv-guide')), '그만 보기 → 그림 사라짐');
    ok(!p.errs.length, '닫은 뒤에도 오류 없음(멈춘 그림 안 돎)', JSON.stringify(p.errs)); await b.close(); }

  // ── 3) 동작 줄이기: 마우스 없이 끝 장면만 ──
  { const { b, p } = await guidePage({ width: 1500, height: 950 }, { reducedMotion: 'reduce' });
    await p.click('.rv-guide [data-guide=start]'); await p.waitForTimeout(150);
    const ends = { addPage: '.pga-new.on', text: '.pga-more.on', find: '.pga-rg.glow', shape: '.pga-sh.rot', bg: '.pga-sl.bgy', theme: '.pga-th.th3', swap: '.pga-pn2.on', lock: '.pga-lock.open',
      table: '.pga-tp.on', media: '.pga-vid.play', trans: '.pga-stg.go', undo: '.pga-tst.on', save: '.pga-file.on', present: '.pga-full.on' };
    const bad = [];
    for (let i = 0; i < 14; i++) { await p.waitForTimeout(120);
      const r = await p.evaluate(e => { const a = document.querySelector('.pc-ga'); return { k: a.dataset.ga, end: !!a.querySelector(e[a.dataset.ga]), rm: a.classList.contains('pga-rm'), cur: getComputedStyle(a.querySelector('.pga-cur')).display }; }, ends);
      if (!r.end || !r.rm || r.cur !== 'none') bad.push(JSON.stringify(r)); await p.keyboard.press('Enter'); }
    ok(!bad.length, '동작 줄이기: 14단계 모두 바로 끝 장면·마우스 숨김', bad.join(' '));
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await b.close(); }

  // ── 4) 낮은 화면(Windows 배율): 카드가 짚은 곳 안 가림(2·8단계는 고른 개체가 화면 가운데라 v12.56부터 같음) ──
  for (const vp of [{ width: 1093, height: 491 }, { width: 1280, height: 597 }, { width: 1024, height: 768 }, { width: 1920, height: 1080 }]) {
    const { b, p } = await guidePage(vp); await p.click('.rv-guide [data-guide=start]'); const G = [];
    for (let i = 0; i < 14; i++) { await p.waitForTimeout(300); G.push(await geo(p)); await p.keyboard.press('Enter'); }
    const bad = G.filter((g, i) => (g.cover && i !== 1 && i !== 7) || !g.inView).map(g => g.t);
    ok(!bad.length, `${vp.width}×${vp.height}: 카드 화면 안·짚은 단추 안 가림(1단계 양식 그림 포함)`, bad.join(','));
    ok(!p.errs.length, `${vp.width}×${vp.height} 오류 없음`, JSON.stringify(p.errs)); await b.close(); }

  console.log(`== ${pass}/${pass + fail} 통과`); process.exit(fail ? 1 : 0);
})().catch(e => { console.log('FAIL 예외 ' + e.message); console.log(`== ${pass}/${pass + fail + 1} 통과`); process.exit(1); });
