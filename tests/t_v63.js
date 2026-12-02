// v12.63.0 시험(노드 Playwright): node tests/t_v63.js <PageCraft_v12.63.0_Lite.html>
// 편집 중 서식·되돌리기: ① 커서만 둔 채 상자 서식 → 편집 유지·커서 제자리  ② 편집 중 Ctrl+Z·Ctrl+Y = 편집 기록
const { chromium } = require('playwright'); const path = require('path');
let pass = 0, fail = 0;
const ok = (c, m, x = '') => { c ? pass++ : fail++; console.log((c ? 'PASS ' : 'FAIL ') + m + ' ' + (x || '')); };
const file = path.resolve(process.argv[2]);
const pcVer = async (p, file) => { const bv = await p.evaluate(() => Revival.buildVersion()), v = (path.basename(file).match(/v(\d+\.\d+\.\d+)/) || [])[1] || (bv.match(/v(\d+\.\d+\.\d+)/) || [])[1], sig = await p.locator('#rv-app-signature').textContent(); return { v, bv, sig, okV: bv.startsWith('PageCraft v' + v), okSig: sig.includes('v' + v) }; };
const more = async p => { if (!(await p.isVisible('#quickBar [data-action=unifiedGradient]'))) { await p.click('#quickBar [data-qb-more]'); await p.waitForTimeout(250); } };
let B;
async function box(text = '가나다라마') {
  const p = await (await B.newContext({ viewport: { width: 1500, height: 950 } })).newPage(); p.errs = []; p.on('pageerror', e => p.errs.push(e.message));
  await p.goto('file://' + file); await p.waitForTimeout(2600); await p.keyboard.press('Escape'); await p.waitForTimeout(200);
  await p.evaluate(() => Revival.makeObject('text')); await p.waitForTimeout(400); const id = await p.evaluate(() => Revival.getState().editing);
  await p.keyboard.press('Control+a'); await p.keyboard.type(text); await p.waitForTimeout(150);
  // 새 상자 처음 입력은 '만들기' 한 묶음 → 한 번 마치고 다시 편집해서 시작(평소 편집과 같게)
  await p.keyboard.press('Escape'); await p.waitForTimeout(300); await p.locator(`#stageViewport [data-object-id="${id}"]`).dblclick(); await p.waitForTimeout(300); await more(p); return { p, id };
}
const C = id => `#stageViewport [data-object-id="${id}"] .rv-text-content`;
const pick = (p, a, z = a) => p.evaluate(([a, z]) => { const c = document.querySelector(`#stageViewport [data-object-id="${Revival.getState().editing}"] .rv-text-content`); c.focus(); const w = document.createTreeWalker(c, NodeFilter.SHOW_TEXT), r = document.createRange(); let n, k = 0, s = 0, last;
  while ((n = w.nextNode())) { last = n; const L = n.nodeValue.length; if (!s && a <= k + L) { r.setStart(n, a - k); s = 1; } if (s && z <= k + L) { r.setEnd(n, z - k); break; } k += L; } const g = getSelection(); g.removeAllRanges(); g.addRange(r); }, [a, z]);
const st = (p, id) => p.evaluate(([id, C]) => { const o = Revival.getCurrentPage().objects.find(o => o.id === id), c = document.querySelector(C); return { ed: Revival.getState().editing, fw: o.style.fontWeight, u: !!o.style.underline, fs: o.style.fontSize, ta: o.style.textAlign || 'left', lh: o.style.lineHeight ?? null, tc: o.style.textColor, fill: o.style.fill, txt: c ? c.textContent : null, html: c ? c.innerHTML : null, sel: String(getSelection()), focus: !!c && (document.activeElement === c || c.contains(document.activeElement)), saved: o.text }; }, [id, C(id)]);
const z = (p, k = 'Control+z') => p.keyboard.press(k).then(() => p.waitForTimeout(200));
const finish = async p => { await p.keyboard.press('Escape'); await p.waitForTimeout(400); };
const setIn = (p, sel, v) => p.evaluate(([sel, v]) => { const i = document.querySelector(sel); i.value = v; i.dispatchEvent(new Event('input', { bubbles: true })); i.dispatchEvent(new Event('change', { bubbles: true })); }, [sel, v]);

(async () => {
  B = await chromium.launch();
  { const { p } = await box(); const r = await pcVer(p, file); ok(r.okV, '버전 = 파일 이름 v' + r.v, r.bv); ok(r.okSig, '서명 버전', r.sig); await p.close(); }

  // ── ① 커서만 둔 채 상자 서식: 상자 전체 적용 + 편집 그대로 + 바로 친 글자가 커서 자리에 ──
  const ACTS = [
    ['굵게', p => p.click('#quickBar [data-action=bold]'), s => s.fw >= 700],
    ['밑줄', p => p.click('#quickBar [data-action=underline]'), s => s.u],
    ['글자 크기', async p => { const s = p.locator('#quickBar input[aria-label="글자 크기"]'); await s.fill('40'); await s.dispatchEvent('change'); }, s => s.fs === 40],
    ['글씨색(직접)', p => setIn(p, '#quickBar input[data-quick-color]', '#ff0000'), s => /ff0000/i.test(s.tc)],
    ['흰 글씨', p => p.click('#quickBar [data-action=textSwatch][data-color="#FFFFFF"]'), s => /ffffff/i.test(s.tc)],
    ['개체 배경', p => setIn(p, '#quickBar input[data-quick-fill]', '#00ff00'), s => /00ff00/i.test(s.fill)],
    ['줄 간격', p => p.selectOption('#quickBar select[data-line-height]', '1.6'), s => s.lh === 1.6],
    ['가운데 맞춤', p => p.click('#quickBar [data-action=textAlignCenter]'), s => s.ta === 'center'],
  ];
  for (const [name, act, chk] of ACTS) {
    const { p, id } = await box(); await pick(p, 2); await act(p); await p.waitForTimeout(300);
    const s = await st(p, id); ok(chk(s), name + ': 상자 전체 적용', JSON.stringify({ fw: s.fw, u: s.u, fs: s.fs, tc: s.tc, fill: s.fill, lh: s.lh, ta: s.ta }));
    ok(s.ed === id && s.focus, name + ': 편집 그대로', JSON.stringify({ ed: s.ed, focus: s.focus }));
    await p.keyboard.type('X'); await p.waitForTimeout(150); const t = (await st(p, id)).txt; ok(t === '가나X다라마', name + ': 바로 친 글자가 커서 자리에', t);
    if (name === '굵게') { await finish(p); const f = await st(p, id); ok(f.saved === '가나X다라마' && f.fw >= 700, '굵게: 편집 마치면 글자·굵게 저장', f.saved + ' ' + f.fw); }
    ok(!p.errs.length, name + ': 오류 없음', JSON.stringify(p.errs)); await p.close();
  }
  // 고른 범위가 있을 때 상자 단위(배경·줄 간격): 고른 범위 그대로
  { const { p, id } = await box(); await pick(p, 1, 4); await setIn(p, '#quickBar input[data-quick-fill]', '#00ff00'); await p.waitForTimeout(300); let s = await st(p, id);
    ok(s.ed === id && s.sel === '나다라', '고른 범위 + 개체 배경: 편집·고른 범위 그대로', s.sel);
    await p.selectOption('#quickBar select[data-line-height]', '1.4'); await p.waitForTimeout(300); s = await st(p, id); ok(s.ed === id && s.sel === '나다라' && s.lh === 1.4, '고른 범위 + 줄 간격: 편집·고른 범위 그대로', s.sel + ' ' + s.lh); await p.close(); }

  // ── ② 편집 중 Ctrl+Z·Ctrl+Y ──
  // 고른 글자 굵게 → Ctrl+Z: 감싼 서식만 없어짐, 편집·고른 범위 그대로 → Ctrl+Y 다시
  { const { p, id } = await box(); const h0 = (await st(p, id)).html; await pick(p, 1, 3); await p.click('#quickBar [data-action=bold]'); await p.waitForTimeout(200);
    const h1 = (await st(p, id)).html; ok(h1 !== h0 && /font-weight/.test(h1), '고른 글자 굵게 적용(전제)', h1);
    await z(p); let s = await st(p, id); ok(s.html === h0 && s.ed === id, '편집 중 Ctrl+Z: 고른 글자 굵게 되돌림, 편집 그대로', s.html);
    ok(s.sel === '나다', 'Ctrl+Z 뒤 고른 범위 제자리', s.sel);
    await z(p, 'Control+y'); s = await st(p, id); ok(s.html === h1, 'Ctrl+Y: 다시 굵게', s.html);
    await z(p); await z(p, 'Control+Shift+z'); s = await st(p, id); ok(s.html === h1, 'Ctrl+Shift+Z도 다시 하기', s.html);
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await p.close(); }
  // 입력 → 서식 → 입력: 뒤에서부터 하나씩
  { const { p, id } = await box(); await pick(p, 5); await p.keyboard.type('AB'); await p.waitForTimeout(100); await pick(p, 0, 2); await p.click('#quickBar [data-action=underline]'); await p.waitForTimeout(200);
    await pick(p, 7); await p.keyboard.type('CD'); await p.waitForTimeout(150);
    let s = await st(p, id); ok(s.txt === '가나다라마ABCD' && /underline/.test(s.html), '입력·밑줄·입력(전제)', s.txt);
    await z(p); s = await st(p, id); ok(s.txt === '가나다라마AB' && /underline/.test(s.html), 'Ctrl+Z 1: 마지막 입력(CD)만', s.txt);
    await z(p); s = await st(p, id); ok(s.txt === '가나다라마AB' && !/underline/.test(s.html), 'Ctrl+Z 2: 밑줄', s.html);
    await z(p); s = await st(p, id); ok(s.txt === '가나다라마', 'Ctrl+Z 3: 처음 입력(AB)', s.txt);
    await z(p); s = await st(p, id); ok(s.txt === '가나다라마' && s.ed === id, 'Ctrl+Z 4: 기록 비면 아무것도 안 함(편집·글자 그대로)', s.txt);
    await z(p, 'Control+y'); await z(p, 'Control+y'); await z(p, 'Control+y'); s = await st(p, id); ok(s.txt === '가나다라마ABCD' && /underline/.test(s.html), 'Ctrl+Y 3번: 모두 다시', s.txt);
    await z(p); await p.keyboard.type('Q'); await p.waitForTimeout(150); await z(p, 'Control+y'); s = await st(p, id); ok(s.txt === '가나다라마ABQ', '되돌린 뒤 새로 입력하면 다시 하기 기록 비움', s.txt);
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await p.close(); }
  // 상자 단위 굵게(커서만) → Ctrl+Z: 상자 굵게 풀림 + 그 전 입력은 남음, 편집 그대로 → Ctrl+Y
  { const { p, id } = await box(); await pick(p, 5); await p.keyboard.type('AB'); await p.waitForTimeout(100); await p.click('#quickBar [data-action=bold]'); await p.waitForTimeout(300);
    let s = await st(p, id); ok(s.fw >= 700 && s.txt === '가나다라마AB', '입력 뒤 상자 굵게(전제)', s.fw + ' ' + s.txt);
    await z(p); s = await st(p, id); ok(s.fw < 700 && s.ed === id && s.txt === '가나다라마AB' && s.focus, '편집 중 Ctrl+Z: 상자 굵게 풀림, 입력 남음, 편집 그대로', JSON.stringify({ fw: s.fw, txt: s.txt, ed: s.ed, focus: s.focus }));
    await z(p, 'Control+y'); s = await st(p, id); ok(s.fw >= 700 && s.txt === '가나다라마AB', 'Ctrl+Y: 다시 굵게', s.fw + ' ' + s.txt);
    await z(p); await z(p); s = await st(p, id); ok(s.txt === '가나다라마' && s.fw < 700, '이어서 Ctrl+Z: 입력(AB)도', s.txt);
    await finish(p); s = await st(p, id); ok(s.saved === '가나다라마' && s.fw < 700, '편집 마치면 되돌린 상태로 저장', s.saved + ' ' + s.fw);
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await p.close(); }
  // 맞춤·줄 간격·배경도 편집 중 Ctrl+Z
  { const { p, id } = await box(); await pick(p, 2); await p.click('#quickBar [data-action=textAlignCenter]'); await p.waitForTimeout(200); await p.selectOption('#quickBar select[data-line-height]', '1.8'); await p.waitForTimeout(300);
    await setIn(p, '#quickBar input[data-quick-fill]', '#00ff00'); await p.waitForTimeout(300);
    await z(p); let s = await st(p, id); ok(!/00ff00/i.test(s.fill) && s.lh === 1.8, 'Ctrl+Z: 배경', s.fill);
    await z(p); s = await st(p, id); ok(s.lh == null && s.ta === 'center', 'Ctrl+Z: 줄 간격', String(s.lh));
    await z(p); s = await st(p, id); ok(s.ta === 'left' && s.ed === id, 'Ctrl+Z: 맞춤', s.ta);
    const dom = await p.evaluate(c => getComputedStyle(document.querySelector(c)).textAlign, C(id)); ok(dom === 'left' || dom === 'start', '화면 맞춤도 왼쪽', dom);
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await p.close(); }
  // 글머리(브라우저 명령)·고른 글자 그라데이션·고른 글자 색도 기록
  { const { p, id } = await box(); const h0 = (await st(p, id)).html; await pick(p, 2); await p.click('#quickBar [data-rich=insertUnorderedList]'); await p.waitForTimeout(200);
    let s = await st(p, id); ok(/<ul|<li/i.test(s.html), '글머리(전제)', s.html);
    await z(p); s = await st(p, id); ok(s.html === h0, 'Ctrl+Z: 글머리 되돌림', s.html);
    await pick(p, 0, 3); await p.click('#quickBar [data-action=unifiedGradient]'); await p.waitForTimeout(200); await p.selectOption('#rvGradientTarget', 'text'); await p.click('[data-gradient-apply]'); await p.waitForTimeout(200); await p.click('[data-gradient-close]'); await p.waitForTimeout(200);
    s = await st(p, id); ok(/background-image/.test(s.html), '고른 글자 그라데이션(전제)', s.html.slice(0, 80));
    await z(p); s = await st(p, id); ok(s.html === h0 && s.ed === id, 'Ctrl+Z: 고른 글자 그라데이션 되돌림', s.html);
    await pick(p, 1, 2); await p.click('#quickBar [data-action=textSwatch][data-color="#000000"]'); await p.waitForTimeout(200); s = await st(p, id); ok(/color/.test(s.html), '고른 글자 검정(전제)', s.html);
    await z(p); s = await st(p, id); ok(s.html === h0, 'Ctrl+Z: 고른 글자 색 되돌림', s.html);
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await p.close(); }
  // 위 도구줄 되돌리기 단추(편집 중) = 편집 기록, 편집 마친 뒤 Ctrl+Z = 앱 되돌리기(전과 같음)
  { const { p, id } = await box(); await pick(p, 5); await p.keyboard.type('AB'); await p.waitForTimeout(150);
    const btn = p.locator('[data-action=undo]').first(); const vis = await btn.isVisible(); if (vis) { await btn.click(); await p.waitForTimeout(250); }
    let s = await st(p, id); ok(!vis || (s.txt === '가나다라마' && s.ed === id), '도구줄 되돌리기(편집 중): 편집 기록 먼저, 편집 그대로', vis ? s.txt + ' ' + s.ed : '(단추 안 보임)');
    await pick(p, 5); await p.keyboard.type('CD'); await p.waitForTimeout(150); await finish(p); s = await st(p, id); ok(s.saved === '가나다라마CD' && !s.ed, '편집 마침 → 저장', s.saved);
    await z(p); s = await st(p, id); ok(s.saved === '가나다라마', '편집 밖 Ctrl+Z: 앱 되돌리기(글 변경 한 칸)', s.saved);
    await z(p, 'Control+y'); s = await st(p, id); ok(s.saved === '가나다라마CD', '편집 밖 Ctrl+Y: 다시', s.saved);
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await p.close(); }
  // 다른 상자 편집으로 옮기면 기록 새로(이전 상자 기록이 섞이지 않음) · 저장·다시 열기
  { const { p, id } = await box(); await pick(p, 5); await p.keyboard.type('AB'); await p.waitForTimeout(150); await finish(p);
    await p.evaluate(() => Revival.makeObject('text')); await p.waitForTimeout(400); await p.keyboard.type('새'); await finish(p);
    await p.locator(`#stageViewport [data-object-id="${id}"]`).dblclick({ position: { x: 8, y: 8 } }); await p.waitForTimeout(300); await z(p); let s = await st(p, id);
    ok(s.txt === '가나다라마AB' && s.ed === id, '다시 편집 시작하면 기록 새로(이전 입력 안 되돌림)', s.txt);
    await pick(p, 0, 2); await p.click('#quickBar [data-action=bold]'); await p.waitForTimeout(200); await z(p); await finish(p);
    await p.evaluate(() => Revival.importProject(JSON.parse(JSON.stringify(Revival.getProject())))); await p.waitForTimeout(500);
    const h = await p.evaluate(id => Revival.getCurrentPage().objects.find(o => o.id === id).textHtml || '', id); ok(!/font-weight/.test(h), '되돌린 서식은 저장본에도 없음', h);
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await p.close(); }
  // 한글 입력기(조합): 한 묶음으로 기록, Ctrl+Z·Ctrl+Y
  { const { p, id } = await box('가나'); await pick(p, 2); const cdp = await p.context().newCDPSession(p);
    const comp = async (seq, commit) => { for (const t of seq) { await cdp.send('Input.imeSetComposition', { text: t, selectionStart: t.length, selectionEnd: t.length }); await p.waitForTimeout(40); } await cdp.send('Input.insertText', { text: commit }); await p.waitForTimeout(80); };
    await comp(['ㄷ', '다'], '다'); await comp(['ㄹ', '라'], '라'); await p.waitForTimeout(1700); await comp(['ㅁ', '마'], '마');
    let s = await st(p, id); ok(s.txt === '가나다라마', '한글 조합 입력(전제)', s.txt);
    await z(p); s = await st(p, id); ok(s.txt === '가나다라', 'Ctrl+Z: 마지막 입력 묶음(마)', s.txt);
    await z(p); s = await st(p, id); ok(s.txt === '가나', 'Ctrl+Z: 앞 묶음(다라)', s.txt);
    await z(p, 'Control+y'); s = await st(p, id); ok(s.txt === '가나다라', 'Ctrl+Y: 다시', s.txt);
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await p.close(); }
  // 인쇄·PDF(인쇄 창 없이): beforeprint로 인쇄본 만들고 page.pdf() → 쪽 수 = 페이지 수, 고른 글자 서식(굵게·그라데이션)이 인쇄본에도
  { const { p, id } = await box('인쇄 굵게 그라데이션'); await pick(p, 3, 5); await p.click('#quickBar [data-action=bold]'); await p.waitForTimeout(150);
    await pick(p, 6, 11); await p.click('#quickBar [data-action=unifiedGradient]'); await p.waitForTimeout(200); await p.selectOption('#rvGradientTarget', 'text'); await p.click('[data-gradient-apply]'); await p.waitForTimeout(200); await p.click('[data-gradient-close]'); await p.waitForTimeout(150); await finish(p);
    await p.emulateMedia({ media: 'print' }); await p.evaluate(() => window.dispatchEvent(new Event('beforeprint'))); await p.waitForTimeout(800);
    const r = await p.evaluate(id => { const d = document.querySelector('#rvPrintDeck'), sh = d ? [...d.querySelectorAll('.rv-print-page')] : [], o = d?.querySelector(`[data-object-id="${id}"] .rv-text-content`);
      const spans = o ? [...o.querySelectorAll('span')].map(s => getComputedStyle(s)) : [];
      return { pages: Revival.getProject().pages.length, sheets: sh.length, empty: sh.filter(x => { const b = x.getBoundingClientRect(); return b.width < 50 || b.height < 50 || !x.querySelector('.rv-stage'); }).length,
        bold: spans.some(c => +c.fontWeight >= 700), grad: spans.some(c => /gradient/.test(c.backgroundImage) && c.webkitTextFillColor === 'rgba(0, 0, 0, 0)'), txt: o?.textContent || '' }; }, id);
    ok(r.sheets === r.pages && r.empty === 0, '인쇄본: 페이지마다 한 장, 빈 장 없음', JSON.stringify(r));
    ok(r.txt === '인쇄 굵게 그라데이션' && r.bold && r.grad, '인쇄본: 글자·고른 글자 굵게·그라데이션 그대로', JSON.stringify(r));
    const pdf = await p.pdf({ preferCSSPageSize: true, printBackground: true }), n = (pdf.toString('latin1').match(/\/Type\s*\/Page[^s]/g) || []).length;
    ok(n === r.pages, 'PDF 쪽 수 = 페이지 수(A4 가로, 빈 쪽 없음)', n + ' / ' + r.pages);
    const box0 = (pdf.toString('latin1').match(/\/MediaBox\s*\[\s*0 0 ([\d.]+) ([\d.]+)/) || []).slice(1).map(Number); ok(box0.length === 2 && box0[0] > box0[1] && Math.abs(box0[0] - 842) < 3, 'PDF 용지 A4 가로', box0.join('×'));
    await p.evaluate(() => window.dispatchEvent(new Event('afterprint'))); await p.waitForTimeout(100); ok(!(await p.$('#rvPrintDeck')), '인쇄 뒤 인쇄본 정리');
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await p.close(); }
  // 단축키 표에 편집 중 되돌리기 줄
  { const { p } = await box(); const k = await p.evaluate(() => Revival.keymap().some(r => /글 편집 중/.test(r.when) && /Ctrl\+Z/.test(r.keys))); ok(k, '단축키 표(PC_KEYMAP)에 편집 중 Ctrl+Z 줄'); await p.close(); }
  await B.close();
  console.log(`== ${pass}/${pass + fail} 통과`); process.exit(fail ? 1 : 0);
})().catch(e => { console.log('FAIL 예외 ' + e.message.split('\n')[0]); console.log(`== ${pass}/${pass + fail + 1} 통과`); process.exit(1); });
