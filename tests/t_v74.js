// v12.74.0 시험(노드 Playwright): node tests/t_v74.js <PageCraft_v12.74.0_Lite.html>
// 발표 숫자 이어 누르면 두 자리 쪽으로 바로
const { chromium } = require('playwright'); const path = require('path');
let pass = 0, fail = 0;
const ok = (c, m, x = '') => { c ? pass++ : fail++; console.log((c ? 'PASS ' : 'FAIL ') + m + ' ' + (x || '')); };
const file = path.resolve(process.argv[2]);
async function open(b, vp = { width: 1500, height: 950 }) {
  const ctx = await b.newContext({ viewport: vp, acceptDownloads: true });
  await ctx.grantPermissions(['clipboard-read', 'clipboard-write']);
  const p = await ctx.newPage(); p.errs = []; p.on('pageerror', e => p.errs.push(e.message)); p.on('dialog', d => d.accept());
  await p.goto('file://' + file); await p.waitForTimeout(1500);
  if (await p.locator('#presentation').isVisible()) { await p.locator('#presentation button', { hasText: '편집' }).first().click(); await p.waitForTimeout(1200); }
  await p.addStyleTag({ content: '.rv-guide{display:none!important;pointer-events:none!important}' });
  await p.keyboard.press('Escape'); await p.waitForTimeout(300);
  return { ctx, p };
}
// 버전: 파일 이름의 버전(없으면 앱 자신)과 BUILD_VERSION·서명이 같은지
const pcVer = async (p, file) => { const bv = await p.evaluate(() => Revival.buildVersion()), v = (path.basename(file).match(/v(\d+\.\d+\.\d+)/) || [])[1] || (bv.match(/v(\d+\.\d+\.\d+)/) || [])[1], sig = await p.locator('#rv-app-signature').textContent(); return { v, bv, sig, okV: bv.startsWith('PageCraft v' + v), okSig: sig.includes('v' + v) }; };
// n쪽 문서. link = 1쪽 목차 → 2·3쪽 카드, 2쪽 → 4·5쪽 카드(나머지는 연결 없음)
const doc = async (p, n, link) => { await p.evaluate(([n, link]) => { const pr = JSON.parse(JSON.stringify(Revival.getProject())), one = pr.pages.find(g => g.objects.some(o => o.kind === 'text' || o.kind === 'shape')), base = one.objects.find(o => o.kind === 'text' || o.kind === 'shape');
    const obj = (id, x, to) => { const o = { ...JSON.parse(JSON.stringify(base)), id, x, y: 300, w: 260, h: 140, text: id, hidden: false, unplaced: false, locked: false }; delete o.linkTo; if (to) o.linkTo = to; return o; };
    pr.pages = Array.from({ length: n }, (_, i) => ({ ...JSON.parse(JSON.stringify(one)), id: 'q' + (i + 1), title: (i + 1) + '쪽', objects: [obj('t' + (i + 1), 40)] }));
    if (link) { pr.pages[0].objects.push(obj('hubA', 320, 'q2'), obj('hubB', 620, 'q3')); pr.pages[1].objects.push(obj('chA', 320, 'q4'), obj('chB', 620, 'q5')); }
    pr.currentPageId = 'q1'; Revival.importProject(pr); }, [n, link]); await p.waitForTimeout(500); };
const kit = p => { const T = {
  at: () => p.evaluate(() => +String(Revival.navigationSnapshot().presentId).slice(1)), msg: () => p.evaluate(() => document.querySelector('#pcGoto')?.textContent || ''),
  start: async n => { if (await p.locator('#presentation').isVisible()) { await p.evaluate(() => Revival.closePresentation?.()); for (let i = 0; i < 3 && await p.locator('#presentation').isVisible(); i++) await p.keyboard.press('Escape'); await p.waitForTimeout(150); } await p.evaluate(id => Revival.startPresentation(id), 'q' + n); await p.waitForTimeout(450); },
  // 키 사이 gap(ms), 마지막 키 뒤 wait(ms)
  go: async (from, keys, want, name, wait = 250, gap = 120) => { await T.start(from); for (let i = 0; i < keys.length; i++) { if (i) await p.waitForTimeout(gap); await p.keyboard.press(keys[i]); } await p.waitForTimeout(wait); const n = await T.at(); ok(n === want, name, `${from}쪽 ${keys.join(' ')} → ${n}쪽`); },
  mode: async m => { if (!await p.locator('#presentation').isVisible()) await T.start(1); await p.locator('#presentation [data-action=pcNavMode]').click(); await p.locator(`#pcNavPop [data-nav-mode=${m}]`).click(); await p.waitForTimeout(150); } }; return T; };

// ① 연결 없는 문서
async function plain(b) {
  const { ctx, p } = await open(b), T = kit(p);
  { const r = await pcVer(p, file); ok(r.okV, '버전 = 파일 이름 v' + r.v, r.bv); ok(r.okSig, '서명 버전', r.sig); }
  await doc(p, 12); const before = await p.evaluate(() => JSON.stringify(Revival.getProject().pages));
  await T.go(3, ['1', '0'], 10, '12쪽 문서: 1 0 빠르게 → 10쪽(Enter 없이)'); await T.go(3, ['1', '2'], 12, '1 2 → 12쪽'); await T.go(3, ['1', '1'], 11, '1 1 → 11쪽(같은 숫자)');
  await T.go(3, ['1', '0'], 10, '느긋하게(0.4초 간격) 눌러도 10쪽', 250, 400);
  await T.go(3, ['1'], 3, '1만: 0.35초까지는 기다림', 350); ok(/^1쪽으로 이동$/.test(await T.msg()), '기다리는 동안 안내', await T.msg()); await p.waitForTimeout(450); ok(await T.at() === 1 && !await T.msg(), '1만: 0.6초 뒤 1쪽 · 안내 사라짐', await T.at());
  await T.go(3, ['1', 'Enter'], 1, '1 Enter → 기다림 없이 1쪽', 60, 30); for (const k of ['2', '5', '9']) await T.go(3, [k], +k, `${k} → 바로`, 60);
  await T.go(3, ['1', '0', 'Enter'], 10, '예전 습관 1 0 Enter → 10쪽 그대로(11쪽으로 안 넘어감)', 500); await T.go(3, ['5', 'Enter'], 5, '5 Enter → 5쪽 그대로', 500);
  await T.go(3, ['5', 'Enter', 'Enter'], 6, 'Enter 한 번 더 → 다음 쪽', 500); await T.go(3, ['5', 'Space'], 6, '5 Space → 다음 쪽(Space는 안 삼킴)', 500); await T.go(3, ['5', 'ArrowRight', 'Enter'], 7, '다른 키를 누른 뒤 Enter = 다음 쪽', 500);
  await T.go(3, ['5', 'Enter'], 6, '1초 지난 뒤 Enter = 다음 쪽', 400, 1100); await T.go(3, ['Enter'], 4, '그냥 Enter = 다음 쪽', 400);
  await T.go(3, ['1', '5'], 3, '1 5 → 없는 쪽이면 그대로', 100); ok(await T.msg() === '15쪽은 없습니다 · 1~12쪽', '없는 쪽 안내', await T.msg()); await p.waitForTimeout(900); ok(await T.at() === 3, '없는 쪽: 나중에도 안 넘어감', await T.at());
  await T.go(3, ['0'], 1, '0 → 처음', 60); await T.go(3, ['1', 'Escape'], 3, '1 Esc → 번호만 지움', 900); ok(await p.locator('#presentation').isVisible() && !await T.msg(), '발표는 계속');
  // 기다리는 동안 다른 동작
  await T.go(3, ['1', 'ArrowRight'], 4, '1 → : 다음 쪽(번호는 버림)', 900); await T.start(3); await p.keyboard.press('1'); await p.locator('#presentation [data-action=nextSlide]').click(); await p.waitForTimeout(900); ok(await T.at() === 4, '1 누르고 [뒷페이지] → 4쪽에 머묾', await T.at());
  await T.start(3); await p.keyboard.press('1'); { const v = await p.locator('#presentationViewport').boundingBox(); await p.mouse.click(v.x + 8, v.y + v.height - 8); } await p.waitForTimeout(900); ok(await T.at() === 4, '1 누르고 빈 곳 클릭 → 4쪽에 머묾', await T.at());
  await T.start(3); await p.keyboard.press('1'); await p.locator('#presentation button', { hasText: '편집' }).first().click(); await p.waitForTimeout(900); ok(await p.locator('#presentation').isHidden() && await p.evaluate(() => !document.querySelector('#pcGoto') && Revival.getCurrentPage().id) === 'q3', '1 누르고 편집으로 나가면 번호도 끝');
  { await T.start(3); await p.keyboard.down('1'); for (let i = 0; i < 3; i++) await p.keyboard.down('1'); await p.keyboard.up('1'); await p.waitForTimeout(100); ok(await T.msg() === '1쪽으로 이동', '길게 눌러도 한 번으로 봄', await T.msg()); await p.waitForTimeout(700); ok(await T.at() === 1, '길게 누름 → 1쪽', await T.at()); }
  await p.keyboard.press('Escape'); ok(await p.evaluate(() => JSON.stringify(Revival.getProject().pages)) === before, '문서 데이터 그대로');
  // 쪽 수에 따라 기다리는 숫자만 다름
  await doc(p, 9); for (const k of ['1', '9']) await T.go(3, [k], +k, `9쪽 문서: ${k} → 바로`, 60);
  await doc(p, 10); await T.go(3, ['1'], 3, '10쪽 문서: 1은 기다림', 60); await T.go(3, ['1', '0'], 10, '10쪽 문서: 1 0 → 10쪽', 60);
  await doc(p, 25); await T.go(3, ['2'], 3, '25쪽 문서: 2도 기다림', 60); await T.go(3, ['2', '5'], 25, '25쪽 문서: 2 5 → 25쪽', 60); await T.go(1, ['3'], 3, '25쪽 문서: 3은 바로', 60);
  await doc(p, 105); await T.go(3, ['1', '0'], 3, '105쪽 문서: 1 0은 한 번 더 기다림', 60); await p.waitForTimeout(700); ok(await T.at() === 10, '→ 10쪽', await T.at()); await T.go(3, ['1', '0', '4'], 104, '105쪽 문서: 1 0 4 → 104쪽', 60); await T.go(3, ['1', '1'], 11, '105쪽 문서: 1 1은 바로', 60);
  ok(!p.errs.length, '연결 없는 문서 오류 없음', JSON.stringify(p.errs)); await ctx.close();
}
// ② 목차 문서 · 발표자 보기 · 글
async function linked(b) {
  const { ctx, p } = await open(b), T = kit(p); await doc(p, 12, true);
  await T.go(1, ['1'], 1, '목차: 1은 기다림', 350); ok(await T.msg() === '1번 카드로 이동', '목차: 안내는 카드로', await T.msg()); await p.waitForTimeout(450); ok(await T.at() === 2, '목차: 0.6초 뒤 1번 카드(2쪽)', await T.at());
  await T.go(1, ['1', 'Enter'], 2, '목차: 1 Enter → 바로 1번 카드', 60, 30); await T.go(1, ['2'], 3, '목차: 2 → 바로 2번 카드(3쪽)', 60); await T.go(1, ['1', '0'], 10, '목차: 1 0 → 10쪽'); await T.go(1, ['1', '2'], 12, '목차: 1 2 → 12쪽');
  await T.go(1, ['7'], 1, '목차: 없는 카드 번호 → 그대로', 60); ok(await T.msg() === '7번 카드는 없습니다', '없는 카드 안내', await T.msg()); await T.go(4, ['2'], 2, '카드 없는 쪽: 2 → 2쪽', 60);
  await T.start(1); await p.keyboard.press('1'); { const q = await p.locator('#presentationViewport [data-object-id=hubB]').first().boundingBox(); await p.mouse.click(q.x + q.width / 2, q.y + q.height / 2); } await p.waitForTimeout(900); ok(await T.at() === 3, '목차: 1 누르고 2번 카드 클릭 → 3쪽에 머묾', await T.at());
  // 메뉴 글(칸 안에 들어감)
  await T.start(1); await p.locator('#presentation [data-action=pcNavMode]').click(); { const r = await p.evaluate(() => [...document.querySelectorAll('#pcNavPop button')].map(x => ({ t: x.innerText, over: x.scrollWidth > x.clientWidth + 1, lines: Math.round(x.querySelector('small').getBoundingClientRect().height / parseFloat(getComputedStyle(x.querySelector('small')).lineHeight)) }))); ok(/1~9 = 카드/.test(r[0].t) && /1 0 → 10쪽/.test(r[1].t) && r.every(x => !x.over && x.lines === 2), '이동 메뉴 글: 두 줄씩, 안 넘침', JSON.stringify(r)); } await p.keyboard.press('Escape');
  await T.mode('line'); await T.go(1, ['2'], 2, '순서대로: 목차에서도 2 → 2쪽', 60); await T.go(1, ['1', '0'], 10, '순서대로: 1 0 → 10쪽'); await T.go(3, ['1'], 1, '순서대로: 1만 → 0.6초 뒤 1쪽', 800);
  await T.mode('chapter'); await T.go(2, ['2'], 5, '장 포함: 한 자리 = 카드', 60); await T.go(2, ['1', '1'], 11, '장 포함: 1 1 → 11쪽'); await T.mode('auto');
  // 발표자 보기 창
  await T.start(1); { const [pv] = await Promise.all([ctx.waitForEvent('page'), p.locator('#presentation [data-action=presenterView]').click()]); await pv.waitForTimeout(700);
    await pv.keyboard.press('1'); await pv.waitForTimeout(100); ok(await pv.evaluate(() => document.querySelector('#pcGoto')?.textContent) === '1번 카드로 이동' && !await p.evaluate(() => !!document.querySelector('#pcGoto')), '발표자 보기: 안내는 그 창에만'); await pv.keyboard.press('0'); await p.waitForTimeout(300); ok(await T.at() === 10, '발표자 보기: 1 0 → 10쪽', await T.at());
    await pv.keyboard.press('Enter'); await p.waitForTimeout(300); ok(await T.at() === 10, '발표자 보기: 바로 뒤 Enter 한 번은 삼킴', await T.at()); await pv.keyboard.press('0'); await p.waitForTimeout(300); await pv.keyboard.press('1'); await p.waitForTimeout(1100); ok(await T.at() === 2, '발표자 보기: 1만 → 1번 카드', await T.at());
    await pv.keyboard.press('0'); await p.waitForTimeout(300); await pv.keyboard.press('1'); await pv.locator('#pvExit').click(); await p.waitForTimeout(900); ok(await p.locator('#presentation').isHidden(), '발표자 보기: 1 누르고 [발표 끝] → 발표 끝'); }
  { const km = await p.evaluate(() => Revival.keymap().find(k => /번호\+Enter/.test(k.keys))); ok(/1 0 → 10쪽/.test(km?.keys || '') && /10부터 그 쪽/.test(km.does), '단축키 표', km?.keys); }
  ok(!p.errs.length, '목차 문서 오류 없음', JSON.stringify(p.errs)); await ctx.close();
}
(async () => {
  const b = await chromium.launch(); await Promise.all([plain(b), linked(b)]); await b.close();
  console.log(`== ${pass}/${pass + fail} 통과`); process.exit(fail ? 1 : 0);
})().catch(e => { console.log('FAIL 예외 ' + e.message); console.log(`== ${pass}/${pass + fail + 1} 통과`); process.exit(1); });
