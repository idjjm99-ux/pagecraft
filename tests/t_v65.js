// v12.65.0 시험(노드 Playwright): node tests/t_v65.js <PageCraft_v12.65.0_Lite.html>
// 편집 막대 본문 가림 수정 · 작은 화면 좌우 패널 접기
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
  // ── 1) 좌우 패널 접기(1500×950) ──
  const lay = () => p.evaluate(() => { const r = s => { const e = document.querySelector(s); if (!e) return null; const b = e.getBoundingClientRect(); return { l: Math.round(b.left), w: Math.round(b.width), vis: getComputedStyle(e).visibility }; };
    const ws = document.querySelector('.workspace'); return { cols: getComputedStyle(ws).gridTemplateColumns, lp: r('.left-pane'), rp: r('.right-pane'), sv: r('#stageViewport'), sh: r('#stageHost'), fl: ws.classList.contains('pc-fold-l'), fr: ws.classList.contains('pc-fold-r'),
      el: document.querySelector('.pc-pane-tog[data-pc-fold=l]')?.getAttribute('aria-expanded'), er: document.querySelector('.pc-pane-tog[data-pc-fold=r]')?.getAttribute('aria-expanded'), ls: localStorage.getItem('pc-pane-fold') }; });
  const tl = p.locator('.pc-pane-tog[data-pc-fold=l]'), tr = p.locator('.pc-pane-tog[data-pc-fold=r]');
  ok(await tl.isVisible() && await tr.isVisible(), '접기 단추 2개 보임');
  ok(await p.locator('.stage-nav > div:first-child > .pc-pane-tog[data-pc-fold=l]').count() === 1 && await p.locator('.zoom-ui > .pc-pane-tog[data-pc-fold=r]').count() === 1, '자리: 왼쪽 = 편집 칸 막대 왼쪽 끝, 오른쪽 = 확대 단추 끝');
  const L0 = await lay();
  ok(/^232px .* 305px$/.test(L0.cols) && L0.lp.w === 232 && !L0.fl && !L0.fr && L0.el === 'true' && L0.er === 'true' && L0.ls === null, '처음: 예전 너비 그대로(232·305)·펼침·기억 없음', L0.cols);
  const data0 = await p.evaluate(() => JSON.stringify(Revival.getProject()));
  await tl.click(); await p.waitForTimeout(400); const L1 = await lay();
  ok(L1.fl && L1.lp.w === 0 && L1.lp.vis === 'hidden' && L1.sv.l === 0 && L1.sv.w >= L0.sv.w + 230, '왼쪽 접음 → 열 0·숨김, 편집 칸 넓어짐', `편집 칸 ${L0.sv.w}→${L1.sv.w}`);
  ok(L1.el === 'false' && /펼치기/.test(await tl.getAttribute('title')) && L1.ls === 'l', '단추 상태(aria-expanded·풍선말)·기억 l');
  ok(L1.sh.w >= L0.sh.w, '화면 맞춤 다시 계산(페이지 안 줄어듦)', `${L0.sh.w}→${L1.sh.w}`);
  await tr.click(); await p.waitForTimeout(400); const L2 = await lay();
  ok(L2.fr && L2.rp.w === 0 && L2.rp.vis === 'hidden' && L2.sv.w === 1500 && L2.ls === 'lr', '오른쪽도 접음 → 편집 칸 = 화면 폭, 기억 lr', `편집 칸 ${L2.sv.w}`);
  ok(!await p.locator('#pcFindInput').isVisible() && !await p.locator('#pageList .page-row').first().isVisible(), '접힌 칸 안 조작 요소 안 보임(Tab도 안 감)');
  ok(await p.evaluate(() => JSON.stringify(Revival.getProject())) === data0, '문서 데이터 그대로(접기는 화면 설정만)');
  await tl.focus(); await p.keyboard.press('Enter'); await p.waitForTimeout(400); const L3 = await lay();
  ok(!L3.fl && L3.lp.w === 232 && L3.el === 'true' && L3.ls === 'r', '키보드 Enter로 왼쪽 펼침, 기억 r');
  // 상세 설정을 여는 동작 → 접힌 상세 설정 자동 펼침
  await p.click('.ribbon [data-action=pageLockMenu]'); await p.waitForTimeout(400);
  ok((await lay()).fr && await p.locator('#pcLockPop').isVisible(), "'배치 잠금'은 작은 창(설정 칸 안 씀) → 접힌 채 그대로"); await p.keyboard.press('Escape'); await p.mouse.click(700, 600); await p.waitForTimeout(250);
  await p.evaluate(() => { const o = Revival.getCurrentPage().objects.find(o => !o.locked && o.kind === 'text') || Revival.getCurrentPage().objects[0]; Revival.selectOne(o.id); }); await p.waitForTimeout(300);
  await p.click('.ribbon [data-action=link]'); await p.waitForTimeout(600); const L4 = await lay();
  ok(!L4.fr && L4.rp.w === 305 && L4.ls === '', "위 '연결'(설정 칸 여는 단추) → 상세 설정 자동 펼침", JSON.stringify([L4.rp.w, L4.ls]));
  for (let i = 0; i < 2; i++) { await p.keyboard.press('Escape'); await p.waitForTimeout(250); }
  await p.evaluate(() => document.querySelectorAll('dialog[open]').forEach(d => d.close())); await p.waitForTimeout(200);
  await tr.click(); await p.waitForTimeout(300);
  const chartPg = await p.evaluate(() => { const P = Revival.getProject(); const pg = P.pages.find(g => g.objects.some(o => o.kind === 'chart')); return pg && { pg: pg.id, id: pg.objects.find(o => o.kind === 'chart').id }; });
  if (chartPg) { await p.evaluate(c => { Revival.go(c.pg); Revival.selectOne(c.id); }, chartPg); await p.waitForTimeout(300);
    const okHint = await p.evaluate(() => { const b = document.querySelector('#quickBar .pc-chart-data-btn'); if (!b) return null; b.click(); return true; }); await p.waitForTimeout(500);
    if (okHint) { const L5 = await lay(); ok(!L5.fr && L5.rp.w === 305, "그래프 '수치' 단추(openInspector) → 상세 설정 자동 펼침"); } else console.log('  미검증: 그래프 수치 단추 없음'); }
  await p.keyboard.press('Escape'); await p.waitForTimeout(200);
  // 사용법(길잡이) → 둘 다 펼침
  await tl.click(); await p.waitForTimeout(200); if ((await lay()).er === 'true') await tr.click(); await p.waitForTimeout(300);
  ok((await lay()).ls === 'lr', '둘 다 접음(사용법 시험 준비)');
  await p.click('.header-actions .rv-guide-btn'); await p.waitForTimeout(200);
  if (await p.locator('#pcHelpPanel [data-pc-help=tour]').isVisible().catch(() => false)) await p.click('#pcHelpPanel [data-pc-help=tour]');
  await p.waitForTimeout(600); const L6 = await lay();
  ok(!L6.fl && !L6.fr, '사용법 열면 좌우 패널 펼침(길잡이가 가리키는 칸 보이게)'); await p.keyboard.press('Escape'); await p.waitForTimeout(300);
  for (let i = 0; i < 3 && await p.locator('.rv-guide').count(); i++) { await p.keyboard.press('Escape'); await p.waitForTimeout(250); }
  // 다시 열어도 기억 · 발표 다녀와도 그대로
  await tl.click(); await tr.click(); await p.waitForTimeout(300);
  await p.reload(); await p.waitForTimeout(1500);
  if (await p.locator('#presentation').isVisible()) { await p.locator('#presentation button', { hasText: '편집' }).first().click(); await p.waitForTimeout(1200); }
  await p.addStyleTag({ content: '.rv-guide{display:none!important;pointer-events:none!important}' }); await p.keyboard.press('Escape'); await p.waitForTimeout(300);
  const L7 = await lay(); ok(L7.fl && L7.fr && L7.el === 'false' && L7.er === 'false' && L7.lp.w === 0 && L7.sv.w === 1500, '다시 열어도 접힌 상태 기억', JSON.stringify([L7.ls, L7.sv.w]));
  await p.click('[data-action=present]'); await p.waitForTimeout(1000); for (let i = 0; i < 4 && !await p.evaluate(() => document.querySelector('#presentation').hidden); i++) { await p.keyboard.press('Escape'); await p.waitForTimeout(500); }
  const L8 = await lay(); ok(L8.fl && L8.fr && L8.sv.w === 1500, '발표 다녀와도 그대로');
  await p.click('.pc-pane-tog[data-pc-fold=l]'); await p.click('.pc-pane-tog[data-pc-fold=r]'); await p.waitForTimeout(300);
  ok((await lay()).ls === '' && (await lay()).lp.w === 232, '둘 다 펼침 → 기억 빈 값');
  ok(!p.errs.length, '오류 없음(1500)', JSON.stringify(p.errs));
  await b.close();

  // ── 2) 편집 막대: 좁은 칸에서 두 줄 대신 한 줄(pc-qb-tight) ──
  const pick = async (p, kind) => { await p.evaluate(k => Revival.makeObject(k), kind); await p.waitForTimeout(300); if (await p.evaluate(() => !!Revival.getState().editing)) await p.keyboard.press('Control+Enter'); await p.keyboard.press('Escape'); await p.waitForTimeout(150);
    await p.evaluate(() => Revival.selectOne(Revival.getCurrentPage().objects.at(-1).id)); await p.waitForTimeout(350);
    return p.evaluate(() => { const q = document.getElementById('quickBar'), r = q.getBoundingClientRect(), v = document.getElementById('stageViewport').getBoundingClientRect(), k = q.querySelector('.quick-kind'), s = q.querySelector('.quick-size-wrap input');
      return { h: Math.round(r.height), l: r.left, r: r.right, vl: v.left, vr: v.right, tight: q.classList.contains('pc-qb-tight'), wrap: q.classList.contains('pc-qb-fit'), kind: !!k && !!k.getClientRects().length, size: !!s && !!s.getClientRects().length, sizeTip: s?.title || '', hidden: q.hidden }; }); };
  {
    const { b, p } = await open(file, { width: 1093, height: 491 });
    for (const k of ['text', 'shape']) { const q = await pick(p, k);
      ok(!q.hidden && q.h <= 80 && q.tight && !q.wrap, `1093×491 ${k}: 막대 한 줄(두 줄 → 한 줄)`, `높이 ${q.h}`);
      ok(!q.kind && q.size && /글자 크기/.test(q.sizeTip), `1093×491 ${k}: 종류 이름 숨김·글자 크기 칸은 보임(풍선말 '글자 크기')`);
      ok(q.l >= q.vl + 4 && q.r <= q.vr - 8, `1093×491 ${k}: 막대가 편집 칸 폭 안`, `${Math.round(q.l)}~${Math.round(q.r)} / ${Math.round(q.vl)}~${Math.round(q.vr)}`); }
    { const q = await pick(p, 'chart'); ok(!q.tight && q.kind && q.h <= 80, '1093×491 그래프: 좁은 막대는 그대로(종류 이름 보임)'); }
    { const q = await pick(p, 'text'); ok(q.tight, '그래프 → 글상자 다시 고름: 한 줄 맞춤 다시 적용');
      await p.click('#quickBar [data-qb-more]'); await p.waitForTimeout(400);
      const m = await p.evaluate(() => { const q = document.getElementById('quickBar'), r = q.getBoundingClientRect(), v = document.getElementById('stageViewport').getBoundingClientRect(); return { exp: q.classList.contains('rv-qb-expanded'), wrap: q.classList.contains('pc-qb-fit'), r: r.right, vr: v.right, h: r.height }; });
      ok(m.exp && m.wrap && m.r <= m.vr - 8, '더보기 펼침: 넓어진 막대는 예전처럼 두 줄·편집 칸 안', `높이 ${Math.round(m.h)}`);
      await p.click('#quickBar [data-qb-more]'); await p.waitForTimeout(400); }
    await p.click('.pc-pane-tog[data-pc-fold=l]'); await p.click('.pc-pane-tog[data-pc-fold=r]'); await p.waitForTimeout(400);
    { const q = await pick(p, 'text'); ok(!q.tight && q.kind && q.h <= 80, '1093×491 좌우 접음: 막대 넉넉 → 군더더기 숨김 풀림', `높이 ${q.h}`); }
    ok(!p.errs.length, '오류 없음(1093)', JSON.stringify(p.errs));
    await b.close();
  }
  {
    const { b, p } = await open(file, { width: 1024, height: 600 });
    { const q = await pick(p, 'text'); ok(q.wrap && q.h > 80, '1024×600 펼침: 칸이 좁아 두 줄(예전과 같음)', `높이 ${q.h}`); }
    await p.click('.pc-pane-tog[data-pc-fold=r]'); await p.waitForTimeout(400);
    { const q = await pick(p, 'text'); ok(!q.wrap && q.h <= 80, '1024×600 상세 설정만 접어도 한 줄', `높이 ${q.h}`); }
    ok(!p.errs.length, '오류 없음(1024)', JSON.stringify(p.errs));
    await b.close();
  }
  { // 처음 쓰는 PC('사용법 볼까요?' 질문이 뜸)에서도 기억한 접힘 유지 — 질문은 안 펼침, 실제 길잡이 단계만 펼침
    const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: 1280, height: 720 } });
    await ctx.addInitScript(() => { if (!sessionStorage.getItem('t65')) { sessionStorage.setItem('t65', '1'); localStorage.clear(); localStorage.setItem('pc-pane-fold', 'lr'); } });
    const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('dialog', d => d.accept());
    await p.goto('file://' + file); await p.waitForTimeout(1800);
    const r = await p.evaluate(() => ({ ws: document.querySelector('.workspace').className, ls: localStorage.getItem('pc-pane-fold'), sv: Math.round(document.getElementById('stageViewport').getBoundingClientRect().width) }));
    ok(/pc-fold-l/.test(r.ws) && /pc-fold-r/.test(r.ws) && r.ls === 'lr' && r.sv === 1280, '처음 쓰는 PC: 사용법 질문 떠도 접힘 유지', JSON.stringify(r));
    ok(!errs.length, '오류 없음(첫 실행)', JSON.stringify(errs)); await b.close();
  }
  {
    const { b, p } = await open(file, { width: 1920, height: 1080 });
    const q = await pick(p, 'text'); ok(!q.tight && !q.wrap && q.kind, '1920×1080: 막대 그대로(군더더기 숨김 없음)');
    for (const [w, h, a, c] of [[1920, 1080, 232, 305], [1280, 720, 198, 270], [1024, 700, 186, 232]]) {
      await p.setViewportSize({ width: w, height: h }); await p.waitForTimeout(400);
      const cols = await p.evaluate(() => getComputedStyle(document.querySelector('.workspace')).gridTemplateColumns.split(' '));
      ok(cols[0] === a + 'px' && cols[2] === c + 'px', `${w}×${h} 펼친 너비 예전 그대로 ${a}·${c}`, cols.join(' '));
    }
    ok(!p.errs.length, '오류 없음(1920)', JSON.stringify(p.errs));
    await b.close();
  }
  console.log(`== ${pass}/${pass + fail} 통과`); process.exit(fail ? 1 : 0);
})().catch(e => { console.log('FAIL 예외 ' + e.message); console.log(`== ${pass}/${pass + fail + 1} 통과`); process.exit(1); });
