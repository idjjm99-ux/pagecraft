// v12.62.0 시험(노드 Playwright): node tests/t_v62.js <PageCraft_v12.62.0_Lite.html>
// 색 → 그라데이션 순서 · 옛 문서 모양 · 나중에 준 색 저장 · 서식 반복 시 안 불어남 · 고른 글자 글꼴 저장
const { chromium } = require('playwright'); const path = require('path');
let pass = 0, fail = 0;
const ok = (c, m, x = '') => { c ? pass++ : fail++; console.log((c ? 'PASS ' : 'FAIL ') + m + ' ' + (x || '')); };
const file = path.resolve(process.argv[2]);
const pcVer = async (p, file) => { const bv = await p.evaluate(() => Revival.buildVersion()), v = (path.basename(file).match(/v(\d+\.\d+\.\d+)/) || [])[1] || (bv.match(/v(\d+\.\d+\.\d+)/) || [])[1], sig = await p.locator('#rv-app-signature').textContent(); return { v, bv, sig, okV: bv.startsWith('PageCraft v' + v), okSig: sig.includes('v' + v) }; };
const more = async p => { if (!(await p.isVisible('#quickBar [data-action=unifiedGradient]'))) { await p.click('#quickBar [data-qb-more]'); await p.waitForTimeout(250); } };
async function box(text = '업무 효율 개선 프로젝트') {
  const b = await chromium.launch(); const p = await (await b.newContext({ viewport: { width: 1500, height: 950 } })).newPage(); p.errs = []; p.on('pageerror', e => p.errs.push(e.message));
  await p.goto('file://' + file); await p.waitForTimeout(2800); await p.keyboard.press('Escape'); await p.waitForTimeout(200);
  await p.evaluate(() => Revival.makeObject('text')); await p.waitForTimeout(400); const id = await p.evaluate(() => Revival.getState().editing);
  await p.keyboard.press('Control+a'); await p.keyboard.type(text); await p.waitForTimeout(150); await more(p); return { b, p, id };
}
const pick = (p, a, z) => p.evaluate(([a, z]) => { const c = document.querySelector(`#stageViewport [data-object-id="${Revival.getState().editing}"] .rv-text-content`); c.focus(); const w = document.createTreeWalker(c, NodeFilter.SHOW_TEXT), r = document.createRange(); let n, k = 0, s = 0;
  while ((n = w.nextNode())) { const L = n.nodeValue.length; if (!s && a <= k + L) { r.setStart(n, a - k); s = 1; } if (z <= k + L) { r.setEnd(n, z - k); break; } k += L; } const g = getSelection(); g.removeAllRanges(); g.addRange(r); }, [a, z]);
// 글자마다 칠: ~ = 투명(그라데이션), W = 흰, B = 검정, · = 그 밖
const fills = (p, id) => p.evaluate(id => { const c = document.querySelector(`#stageViewport [data-object-id="${id}"] .rv-text-content`), w = document.createTreeWalker(c, NodeFilter.SHOW_TEXT); let n, o = '';
  while ((n = w.nextNode())) { const f = getComputedStyle(n.parentElement).webkitTextFillColor; for (const ch of n.nodeValue) o += f === 'rgba(0, 0, 0, 0)' ? '~' : f === 'rgb(255, 255, 255)' ? 'W' : f === 'rgb(0, 0, 0)' ? 'B' : '·'; } return o; }, id);
const grad = async p => { await p.click('#quickBar [data-action=unifiedGradient]'); await p.waitForTimeout(200); await p.selectOption('#rvGradientTarget', 'text'); await p.click('[data-gradient-apply]'); await p.waitForTimeout(200); await p.click('[data-gradient-close]'); await p.waitForTimeout(150); };
const finish = async p => { await p.keyboard.press('Escape'); await p.waitForTimeout(400); await p.evaluate(() => Revival.selectOne(null)); await p.waitForTimeout(150); };
const reopen = async p => { await p.evaluate(() => Revival.importProject(JSON.parse(JSON.stringify(Revival.getProject())))); await p.waitForTimeout(500); };
const swatch = (p, c) => p.click(`#quickBar [data-action=textSwatch][data-color="${c}"]`);

(async () => {
  { const { b, p } = await box(); const r = await pcVer(p, file); ok(r.okV, '버전 = 파일 이름 v' + r.v, r.bv); ok(r.okSig, '서명 버전', r.sig); await b.close(); }

  // 1) 일부 흰색 → 넓게 고른 글자 그라데이션: 흰 글자도 그라데이션
  { const { b, p, id } = await box(); await pick(p, 3, 5); await swatch(p, '#FFFFFF'); await p.waitForTimeout(150); await pick(p, 0, 8); await grad(p);
    const f = await fills(p, id); ok(f.slice(0, 8) === '~~~~~~~~', '일부 흰색 → 넓게 그라데이션: 흰 글자도 그라데이션', f);
    await finish(p); await reopen(p); const g = await fills(p, id); ok(g.slice(0, 8) === '~~~~~~~~', '저장·다시 열어도 그대로', g);
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await b.close(); }
  // 2) 일부 흰색 → 글상자 전체 그라데이션: 모든 글자 그라데이션
  { const { b, p, id } = await box(); await pick(p, 3, 5); await swatch(p, '#FFFFFF'); await p.waitForTimeout(150); await finish(p); await p.evaluate(id => Revival.selectOne(id), id); await p.waitForTimeout(250); await more(p); await grad(p);
    const f = await fills(p, id); ok(/^~+$/.test(f), '일부 흰색 → 글상자 전체 그라데이션: 모든 글자 그라데이션', f); await b.close(); }
  // 3) 옛 문서(부분 흰색 + 전체 그라데이션, 칠 값 없음): v12.60 모양 그대로(모두 그라데이션)
  { const { b, p, id } = await box(); await finish(p);
    await p.evaluate(id => { const pr = Revival.getProject(), pg = pr.pages.find(x => x.id === pr.currentPageId), o = pg.objects.find(o => o.id === id); o.textHtml = '업무 <span style="color:#ffffff">효율</span> 개선 프로젝트'; o.style.textGradient = { from: '#e11d48', to: '#2563eb', angle: 90 }; Revival.importProject(pr); }, id); await p.waitForTimeout(500);
    const f = await fills(p, id); ok(/^~+$/.test(f), '옛 문서(부분 색 + 전체 그라데이션) 모양 v12.60 그대로', f); await b.close(); }
  // 4) 그라데이션 → 나중에 준 검정: 저장·다시 열어도 검정 보임(칠 값 저장)
  { const { b, p, id } = await box(); await pick(p, 0, 8); await grad(p); await pick(p, 3, 5); await swatch(p, '#000000'); await p.waitForTimeout(150);
    let f = await fills(p, id); ok(f.slice(0, 8) === '~~~BB~~~', '그라데이션 위 검정: 그 글자만 검정', f);
    await finish(p); await reopen(p); f = await fills(p, id); ok(f.slice(0, 8) === '~~~BB~~~', '저장·다시 열어도 검정 보임', f);
    const h = await p.evaluate(id => Revival.getCurrentPage().objects.find(o => o.id === id).textHtml, id); ok(/-webkit-text-fill-color:currentcolor/.test(h), '저장본에 칠 값(currentcolor) 남음', h.slice(0, 160)); await b.close(); }
  { const { b, p, id } = await box(); await finish(p); await p.evaluate(id => Revival.selectOne(id), id); await p.waitForTimeout(250); await more(p); await grad(p);
    await p.locator(`#stageViewport [data-object-id="${id}"]`).dblclick(); await p.waitForTimeout(300); await more(p); await pick(p, 0, 2); await swatch(p, '#000000'); await p.waitForTimeout(150); await finish(p); await reopen(p);
    const f = await fills(p, id); ok(f.slice(0, 3) === 'BB~', '전체 그라데이션 → 일부 검정: 저장·다시 열어도 검정', f); await b.close(); }
  // 5) 같은 곳에 굵게·밑줄 10번: 저장 내용 안 불어남, 빈 span 없음
  { const { b, p, id } = await box('가나다라마바사'); const L = [];
    for (let i = 0; i < 5; i++) { await pick(p, 1, 3); await p.click('#quickBar [data-action=bold]'); await p.waitForTimeout(100); await pick(p, 2, 5); await p.click('#quickBar [data-action=underline]'); await p.waitForTimeout(100); L.push(await p.evaluate(() => document.activeElement.innerHTML.length)); }
    const empty = await p.evaluate(() => (document.activeElement.innerHTML.match(/<span[^>]*><\/span>/g) || []).length);
    ok(L[0] === L[2] && L[2] === L[4] && L[1] === L[3], '굵게·밑줄 반복해도 길이 안 늘어남(켜고 끔이라 두 값 번갈아)', L.join(','));
    ok(empty === 0, '빈 span 없음', String(empty));
    await pick(p, 0, 7); const sel = await p.evaluate(() => String(getSelection())); ok(sel === '가나다라마바사', '정리 뒤에도 글자·고르기 정상', sel);
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await b.close(); }
  // 6) 고른 글자 글꼴(이름에 띄어쓰기): 저장·다시 열어도 유지
  { const { b, p, id } = await box('가나다라마'); await pick(p, 0, 2);
    const s = p.locator('#quickBar .pc-qb-font select, #quickBar select[aria-label="발표용 글꼴"]').first(); const v = await s.evaluate(e => [...e.options].map(o => o.value).find(v => / /.test(v) && v !== e.value)); await s.selectOption(v); await p.waitForTimeout(300);
    await finish(p); await reopen(p);
    const ff = await p.evaluate(id => { const c = document.querySelector(`#stageViewport [data-object-id="${id}"] .rv-text-content`); return getComputedStyle(document.createTreeWalker(c, NodeFilter.SHOW_TEXT).nextNode().parentElement).fontFamily; }, id);
    ok(ff.includes(v), '고른 글자 글꼴(' + v + ') 저장·다시 열어도 유지', ff); await b.close(); }
  // 7) 편집 중 그라데이션 창 X로 닫고 바로 입력 → 글자 들어감
  { const { b, p, id } = await box('가나다라마'); await p.keyboard.press('Shift+Home'); await p.click('#quickBar [data-action=unifiedGradient]'); await p.waitForTimeout(200); await p.click('[data-gradient-apply]'); await p.waitForTimeout(200); await p.click('[data-gradient-close]'); await p.waitForTimeout(200);
    await p.keyboard.press('End'); await p.keyboard.type('X'); await p.waitForTimeout(150);
    const t = await p.evaluate(id => document.querySelector(`#stageViewport [data-object-id="${id}"] .rv-text-content`).textContent, id); ok(t === '가나다라마X', '그라데이션 창 닫고 바로 입력 → 글상자에 들어감', t); await b.close(); }
  console.log(`== ${pass}/${pass + fail} 통과`); process.exit(fail ? 1 : 0);
})().catch(e => { console.log('FAIL 예외 ' + e.message.split('\n')[0]); console.log(`== ${pass}/${pass + fail + 1} 통과`); process.exit(1); });
