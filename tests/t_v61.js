// v12.61.0 시험(노드 Playwright): node tests/t_v61.js <PageCraft_v12.61.0_Lite.html>
// 글자 편집 서식: 여러 줄·글머리 걸친 서식 · 굵게/밑줄 끄기 · 고른 글자 '자동' · 그라데이션 위 색 · 넓게 다시 칠하기 · 들여쓰기 저장
const { chromium } = require('playwright'); const path = require('path');
let pass = 0, fail = 0;
const ok = (c, m, x = '') => { c ? pass++ : fail++; console.log((c ? 'PASS ' : 'FAIL ') + m + ' ' + (x || '')); };
const file = path.resolve(process.argv[2]);
const pcVer = async (p, file) => { const bv = await p.evaluate(() => Revival.buildVersion()), v = (path.basename(file).match(/v(\d+\.\d+\.\d+)/) || [])[1] || (bv.match(/v(\d+\.\d+\.\d+)/) || [])[1], sig = await p.locator('#rv-app-signature').textContent(); return { v, bv, sig, okV: bv.startsWith('PageCraft v' + v), okSig: sig.includes('v' + v) }; };
const more = async p => { if (!(await p.isVisible('#quickBar [data-action=unifiedGradient]'))) { await p.click('#quickBar [data-qb-more]'); await p.waitForTimeout(250); } };
// 새 글상자에 세 줄 입력(편집 중) → {b,p,id}
async function box(lines = ['첫째 줄 글자', '둘째 줄 글자', '셋째 줄']) {
  const b = await chromium.launch(); const p = await (await b.newContext({ viewport: { width: 1500, height: 950 } })).newPage(); p.errs = []; p.on('pageerror', e => p.errs.push(e.message));
  await p.goto('file://' + file); await p.waitForTimeout(2800); await p.keyboard.press('Escape'); await p.waitForTimeout(200);
  await p.evaluate(() => Revival.makeObject('text')); await p.waitForTimeout(400); const id = await p.evaluate(() => Revival.getState().editing);
  await p.keyboard.press('Control+a'); for (let i = 0; i < lines.length; i++) { if (i) await p.keyboard.press('Enter'); await p.keyboard.type(lines[i]); }
  await p.waitForTimeout(150); return { b, p, id };
}
// 글자 위치(띄어쓰기 포함, 줄바꿈 제외)로 고르기 — chars()도 같은 기준
const pick = (p, a, z) => p.evaluate(([a, z]) => { const c = document.activeElement, w = document.createTreeWalker(c, NodeFilter.SHOW_TEXT), r = document.createRange(); let n, k = 0, s = 0;
  while ((n = w.nextNode())) { const L = n.nodeValue.length; if (!s && a <= k + L) { r.setStart(n, a - k); s = 1; } if (z <= k + L) { r.setEnd(n, z - k); break; } k += L; } const g = getSelection(); g.removeAllRanges(); g.addRange(r); return String(g); }, [a, z]);
const content = (p, id) => `#stageViewport [data-object-id="${id}"] .rv-text-content`;
const chars = (p, id) => p.evaluate(sel => { const c = document.querySelector(sel), o = [], w = document.createTreeWalker(c, NodeFilter.SHOW_TEXT); let n;
  while ((n = w.nextNode())) { const e = n.parentElement, cs = getComputedStyle(e); let u = false, gi = false, blk = false, a = e;
    while (a && a !== c.parentElement) { const s = getComputedStyle(a), g = s.backgroundImage !== 'none' && s.webkitBackgroundClip === 'text'; if (/underline/.test(s.textDecorationLine)) u = true; if (!gi && !g && ['block', 'list-item'].includes(s.display)) blk = true; if (!gi && g) gi = !blk || ['block', 'list-item'].includes(s.display); a = a.parentElement; } // 줄(블록) 안 글자는 바깥 inline 그라데이션이 못 칠함
    for (const ch of n.nodeValue) if (ch !== '\n') o.push({ ch, w: parseInt(cs.fontWeight), u, color: cs.color, fill: cs.webkitTextFillColor, inv: cs.webkitTextFillColor === 'rgba(0, 0, 0, 0)' && !gi }); }
  return { o, html: c.innerHTML, blockInSpan: /<span[^>]*>(?:(?!<\/span>).)*<(div|li|p|ul|ol)[ >]/i.test(c.innerHTML), emptyLi: /<li>(<br>)?<\/li>/.test(c.innerHTML) }; }, content(p, id));
const finish = async (p, id) => { await p.keyboard.press('Escape'); await p.waitForTimeout(400); await p.evaluate(() => Revival.selectOne(null)); await p.waitForTimeout(150); };
const reopen = async p => { await p.evaluate(() => Revival.importProject(JSON.parse(JSON.stringify(Revival.getProject())))); await p.waitForTimeout(500); };
async function grad(p, f = '#e11d48', t = '#2563eb') { await more(p); await p.click('#quickBar [data-action=unifiedGradient]'); await p.waitForTimeout(200); await p.selectOption('#rvGradientTarget', 'text');
  await p.evaluate(([f, t]) => { document.querySelector('#rvGradientFrom').value = f; document.querySelector('#rvGradientTo').value = t; }, [f, t]); await p.click('[data-gradient-apply]'); await p.waitForTimeout(200); await p.click('[data-gradient-close]'); await p.waitForTimeout(150); }

(async () => {
  { const { b, p } = await box(); const r = await pcVer(p, file); ok(r.okV, '버전 = 파일 이름 v' + r.v, r.bv); ok(r.okSig, '서명 버전', r.sig); await b.close(); }

  // 1) 여러 줄·전체·글머리 걸친 그라데이션: 글자 안 사라짐, 줄이 span 안으로 안 들어감
  for (const mode of ['두 줄', '전체(Ctrl+A)', '글머리 전체']) {
    const { b, p, id } = await box();
    if (mode === '글머리 전체') { await p.keyboard.press('Control+a'); await more(p); await p.click('#quickBar .rv-qb-extra >> text=글머리'); await p.waitForTimeout(250); }
    if (mode === '두 줄') await pick(p, 3, 9); else await p.keyboard.press('Control+a');
    await grad(p); const live = await chars(p, id); await finish(p, id); const saved = await chars(p, id); await reopen(p); const re = await chars(p, id);
    const inv = x => x.o.filter(c => c.inv).map(c => c.ch).join('');
    ok(!inv(live) && !inv(saved) && !inv(re), `그라데이션 ${mode}: 사라진 글자 없음(편집·저장·다시 열기)`, [inv(live), inv(saved), inv(re)].join('/'));
    ok(!live.blockInSpan && !saved.blockInSpan && !saved.emptyLi, `그라데이션 ${mode}: 줄·목록 구조 그대로(span 안에 줄 없음, 빈 글머리 없음)`, saved.html.slice(0, 200));
    ok(saved.o.filter(c => c.fill === 'rgba(0, 0, 0, 0)').length >= (mode === '두 줄' ? 6 : 15), `그라데이션 ${mode}: 고른 글자에 실제로 칠해짐`, String(saved.o.filter(c => c.fill === 'rgba(0, 0, 0, 0)').length));
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await b.close(); }

  // 2) 굵게 두 줄 걸침: 구조 그대로 · 두 번 누르면 풀림 · 밑줄도
  { const { b, p, id } = await box(); await pick(p, 3, 9); await p.click('#quickBar [data-action=bold]'); await p.waitForTimeout(200);
    let s = await chars(p, id); ok(!s.blockInSpan && s.o.slice(3, 9).every(c => c.w >= 700) && s.o[0].w < 600 && s.o[10].w < 600, '굵게 두 줄 걸침: 고른 글자만 굵게, 줄 구조 그대로', s.html.slice(0, 200));
    await pick(p, 3, 9); await p.click('#quickBar [data-action=bold]'); await p.waitForTimeout(200); s = await chars(p, id);
    ok(s.o.every(c => c.w < 600), '굵게 다시 누르면 풀림', s.html.slice(0, 200));
    await pick(p, 0, 4); await p.click('#quickBar [data-action=underline]'); await p.waitForTimeout(150); await pick(p, 0, 4); await p.click('#quickBar [data-action=underline]'); await p.waitForTimeout(150); s = await chars(p, id);
    ok(s.o.every(c => !c.u), '밑줄 다시 누르면 풀림', s.html.slice(0, 200));
    await pick(p, 0, 4); await p.click('#quickBar [data-action=underline]'); await p.waitForTimeout(150); await pick(p, 1, 2); await p.click('#quickBar [data-action=underline]'); await p.waitForTimeout(150); s = await chars(p, id);
    ok(s.o[0].u && !s.o[1].u && s.o[2].u && s.o[3].u, '밑줄 안 가운데 한 글자만 풀기(앞뒤는 그대로)', s.html.slice(0, 200));
    await finish(p, id); await reopen(p); s = await chars(p, id); ok(s.o[0].u && !s.o[1].u && s.o[3].u && s.o.every(c => c.w < 600), '저장·다시 열어도 그대로', s.html.slice(0, 200));
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await b.close(); }

  // 3) 고른 글자 '자동': 그 글자만 (다른 부분색 유지)
  { const { b, p, id } = await box(['업무 효율 개선 프로젝트']); await more(p);
    await pick(p, 2, 4); await p.click('#quickBar [data-action=textSwatch][data-color="#FFFFFF"]'); await p.waitForTimeout(150);
    await pick(p, 9, 10); await p.click('#quickBar [data-action=textSwatch][data-color="#000000"]'); await p.waitForTimeout(150);
    await pick(p, 2, 4); await p.click('#quickBar [data-action=textSwatch][data-color=auto]'); await p.waitForTimeout(250);
    const s = await chars(p, id); const editing = await p.evaluate(() => Revival.getState().editing);
    ok(s.o[2].color !== 'rgb(255, 255, 255)' && s.o[9].color === 'rgb(0, 0, 0)', "고른 글자 '자동': 그 글자만 풀리고 다른 부분색은 그대로", s.html);
    ok(!!editing, "고른 글자 '자동' 뒤 편집 그대로");
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await b.close(); }

  // 4) 그라데이션 위 글씨색이 보임 · 넓게 다시 칠하면 안쪽 옛 색도 바뀜
  { const { b, p, id } = await box(['업무 효율 개선 프로젝트']); await more(p);
    await pick(p, 2, 4); await grad(p); await pick(p, 2, 4); await p.click('#quickBar [data-action=textSwatch][data-color="#000000"]'); await p.waitForTimeout(200);
    let s = await chars(p, id); ok(s.o[2].fill === 'rgb(0, 0, 0)' && s.o[3].fill === 'rgb(0, 0, 0)', '고른 글자 그라데이션 뒤 검정: 실제로 검정 보임', JSON.stringify(s.o.slice(2, 4)));
    await pick(p, 2, 4); await p.click('#quickBar [data-action=textSwatch][data-color="#FFFFFF"]'); await p.waitForTimeout(150);
    await pick(p, 0, 7); await p.click('#quickBar [data-action=textSwatch][data-color="#000000"]'); await p.waitForTimeout(150); s = await chars(p, id);
    ok(s.o.slice(0, 7).every(c => c.color === 'rgb(0, 0, 0)'), '넓게 다시 칠하면 안쪽 옛 색(흰)도 검정으로', s.html);
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await b.close(); }
  { const { b, p, id } = await box(['업무 효율 개선 프로젝트']); await finish(p, id); await p.evaluate(id => Revival.selectOne(id), id); await p.waitForTimeout(250); await grad(p); // 글상자 전체 그라데이션
    await p.locator(`#stageViewport [data-object-id="${id}"]`).dblclick(); await p.waitForTimeout(300); await more(p); await pick(p, 0, 2); await p.click('#quickBar [data-action=textSwatch][data-color="#000000"]'); await p.waitForTimeout(150);
    await finish(p, id); const s = await chars(p, id);
    ok(s.o[0].fill === 'rgb(0, 0, 0)' && s.o[5].fill === 'rgba(0, 0, 0, 0)', '글상자 전체 그라데이션 + 일부 검정: 검정 보이고 나머지는 그라데이션', JSON.stringify([s.o[0], s.o[5]]));
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await b.close(); }

  // 5) 들여쓰기(글머리 밖) 저장·다시 열기
  { const { b, p, id } = await box(['첫째 줄', '둘째 줄']); await p.keyboard.press('Control+a'); await more(p); await p.click('#quickBar .rv-qb-extra >> text=들여쓰기'); await p.waitForTimeout(250);
    const x0 = await p.evaluate(sel => document.querySelector(sel).getBoundingClientRect().left, content(p, id));
    const t0 = await p.evaluate(sel => { const r = document.createRange(); r.selectNodeContents(document.querySelector(sel)); return r.getClientRects()[0]?.left; }, content(p, id));
    await finish(p, id); await reopen(p);
    const m = await p.evaluate(id => Revival.getCurrentPage().objects.find(o => o.id === id).textHtml, id);
    const t1 = await p.evaluate(sel => { const w = document.createTreeWalker(document.querySelector(sel), NodeFilter.SHOW_TEXT); const n = w.nextNode(); const r = document.createRange(); r.selectNodeContents(n); return r.getClientRects()[0]?.left; }, content(p, id));
    ok(/<blockquote style="margin:0 0 0 40px;border:none;padding:0">/.test(m || ''), '들여쓰기 저장(textHtml에 남음)', m);
    ok(t1 - x0 > 30, '다시 열어도 들여쓴 자리 그대로', String(t1 - x0));
    await p.locator(`#stageViewport [data-object-id="${id}"]`).dblclick(); await p.waitForTimeout(300); await p.keyboard.press('Control+a'); await more(p); await p.click('#quickBar .rv-qb-extra >> text=내어쓰기'); await p.waitForTimeout(250); await finish(p, id);
    const m2 = await p.evaluate(id => Revival.getCurrentPage().objects.find(o => o.id === id).textHtml, id);
    ok(!/blockquote/.test(m2 || ''), '내어쓰기로 되돌림', m2);
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await b.close(); }
  console.log(`== ${pass}/${pass + fail} 통과`); process.exit(fail ? 1 : 0);
})().catch(e => { console.log('FAIL 예외 ' + e.message.split('\n')[0]); console.log(`== ${pass}/${pass + fail + 1} 통과`); process.exit(1); });
