// v12.60.0 시험(노드 Playwright): node tests/t_v60.js <PageCraft_v12.60.0_Lite.html>
// 그라데이션: 고른 글자만 · 페이지 배경과 같게 · 각도 보존 · 작은 그림 제목
const { chromium } = require('playwright'); const path = require('path');
let pass = 0, fail = 0;
const ok = (c, m, x = '') => { c ? pass++ : fail++; console.log((c ? 'PASS ' : 'FAIL ') + m + ' ' + (x || '')); };
const file = path.resolve(process.argv[2]);
const pcVer = async (p, file) => { const bv = await p.evaluate(() => Revival.buildVersion()), v = (path.basename(file).match(/v(\d+\.\d+\.\d+)/) || [])[1] || (bv.match(/v(\d+\.\d+\.\d+)/) || [])[1], sig = await p.locator('#rv-app-signature').textContent(); return { v, bv, sig, okV: bv.startsWith('PageCraft v' + v), okSig: sig.includes('v' + v) }; };
async function open() {
  const b = await chromium.launch(); const p = await (await b.newContext({ viewport: { width: 1500, height: 950 } })).newPage(); p.errs = []; p.on('pageerror', e => p.errs.push(e.message));
  await p.goto('file://' + file); await p.waitForTimeout(3000); await p.keyboard.press('Escape'); await p.waitForTimeout(300); return { b, p };
}
const big = p => p.evaluate(() => Revival.getCurrentPage().objects.find(o => o.kind === 'text' && o.style.fontSize >= 60).id);
const obj = (p, id) => p.evaluate(id => Revival.getCurrentPage().objects.find(o => o.id === id), id);
const setColors = (p, f, t) => p.evaluate(([f, t]) => { document.querySelector('#rvGradientFrom').value = f; document.querySelector('#rvGradientTo').value = t; }, [f, t]);
async function gradBtn(p) { // ⋯ 더보기는 켜고 끄는 단추 → 그라데이션 단추가 안 보일 때만 누름
  if (!(await p.isVisible('#quickBar [data-action=unifiedGradient]'))) { await p.click('#quickBar [data-qb-more]'); await p.waitForTimeout(300); }
  await p.click('#quickBar [data-action=unifiedGradient]'); await p.waitForTimeout(300);
}
async function editSelect(p, id, a, z) { // 글자 두 번 눌러 편집 → a~z 글자 고름 → ⋯ 더보기 → 그라데이션
  await p.locator(`#stageViewport [data-object-id="${id}"]`).dblclick(); await p.waitForTimeout(400);
  await p.evaluate(([a, z]) => { const w = document.createTreeWalker(document.activeElement, NodeFilter.SHOW_TEXT), r = document.createRange(); let n, k = 0; while ((n = w.nextNode())) { const L = n.nodeValue.length; if (a >= k && a <= k + L && !r.__s) { r.setStart(n, a - k); r.__s = 1; } if (z >= k && z <= k + L) { r.setEnd(n, z - k); break; } k += L; } const s = getSelection(); s.removeAllRanges(); s.addRange(r); }, [a, z]);
  await p.waitForTimeout(250); await gradBtn(p);
}

(async () => {
  { const { b, p } = await open(); const r = await pcVer(p, file); ok(r.okV, '버전 = 파일 이름 v' + r.v, r.bv); ok(r.okSig, '서명 버전', r.sig); await b.close(); }

  // ── 1) 고른 글자만 ──
  { const { b, p } = await open(); const id = await big(p); const before = (await obj(p, id)).text;
    await editSelect(p, id, 0, 2);
    ok(await p.evaluate(() => document.querySelector('#rvGradientTarget').value) === 'text', '글자 골라 열면 대상 = 선택 글자');
    await setColors(p, '#e11d48', '#2563eb'); await p.click('[data-gradient-apply]'); await p.waitForTimeout(400);
    const live = await p.evaluate(id => { const c = document.querySelector(`#stageViewport [data-object-id="${id}"] .rv-text-content`), s = c.querySelector('span[style*="background-image"]');
      return { editing: Revival.getState().editing === id, span: s?.textContent || '', fill: s && getComputedStyle(s).webkitTextFillColor, clip: s && getComputedStyle(s).webkitBackgroundClip, whole: Revival.getCurrentPage().objects.find(o => o.id === id).style.textGradient }; }, id);
    ok(live.editing, '적용 뒤에도 편집 그대로', JSON.stringify(live));
    ok(live.span === before.slice(0, 2), '고른 두 글자만 그라데이션', JSON.stringify(live));
    ok(live.fill === 'rgba(0, 0, 0, 0)' && live.clip === 'text', '그 글자 실제로 그라데이션 칠(글자 모양으로 자름)', JSON.stringify(live));
    ok(!live.whole, '글상자 전체 글자 그라데이션은 안 생김', JSON.stringify(live.whole));
    await p.click('[data-gradient-close]'); await p.keyboard.press('Escape'); await p.waitForTimeout(500);
    const saved = await obj(p, id);
    ok(/background-image:linear-gradient\(90deg,rgb\(225, 29, 72\),rgb\(37, 99, 235\)\)/.test(saved.textHtml || '') && /-webkit-text-fill-color:transparent/.test(saved.textHtml || ''), '편집 끝나면 저장(textHtml)에 남음', saved.textHtml);
    ok(saved.text === before, '글자 내용 그대로', saved.text);
    const rendered = await p.evaluate(id => { const s = document.querySelector(`#stageViewport [data-object-id="${id}"] .rv-text-content span`); return s && getComputedStyle(s).backgroundImage; }, id);
    ok(/linear-gradient/.test(rendered || ''), '다시 그려도 그라데이션 보임', rendered);
    ok(await p.evaluate(() => { Revival.importProject(JSON.parse(JSON.stringify(Revival.getProject()))); return true; }).catch(() => false) !== false, '저장본 다시 열기 오류 없음');
    // 해제: 다시 골라 해제
    await editSelect(p, id, 0, 2); await p.click('[data-gradient-clear]'); await p.waitForTimeout(300); await p.click('[data-gradient-close]'); await p.keyboard.press('Escape'); await p.waitForTimeout(500);
    ok(!/background-image/.test((await obj(p, id)).textHtml || ''), '고른 글자 해제', (await obj(p, id)).textHtml);
    // 고른 글자 없이(개체만 선택) → 글상자 전체(예전 동작 그대로)
    await p.evaluate(id => Revival.selectOne(id), id); await p.waitForTimeout(300); await gradBtn(p);
    await p.selectOption('#rvGradientTarget', 'text'); await setColors(p, '#e11d48', '#2563eb'); await p.click('[data-gradient-apply]'); await p.waitForTimeout(400);
    ok(!!(await obj(p, id)).style.textGradient, '고른 글자 없으면 글상자 전체(예전 동작)', JSON.stringify((await obj(p, id)).style.textGradient));
    // 4) 작은 그림: 테마 제목 그라데이션이 비치지 않음
    const th = await p.evaluate(id => [...document.querySelectorAll(`[data-object-id="${id}"] .rv-text-content`)].filter(n => !n.closest('#stageViewport')).map(n => getComputedStyle(n).backgroundImage), id);
    ok(th.length > 0 && th.every(x => x === 'none'), '작은 그림: 글자 그라데이션 넣은 큰 제목에 테마 그라데이션 안 비침', JSON.stringify(th));
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await b.close(); }

  // ── 2) 페이지 배경과 같게 · 3) 각도 보존 ──
  { const { b, p } = await open();
    const sid = await p.evaluate(() => { const o = Revival.makeObject('shape'); return o.id; }); await p.keyboard.press('Escape'); await p.waitForTimeout(300);
    await p.evaluate(id => Revival.selectOne(id), sid); await p.waitForTimeout(300);
    await gradBtn(p);
    const pg = await p.evaluate(() => Revival.getCurrentPage().gradient);
    ok(await p.evaluate(() => document.querySelector('#rvGradientTarget').value) === 'object' && await p.isVisible('[data-gradient-page]'), "개체 대상: '페이지 배경과 같게' 단추 보임");
    await setColors(p, '#e11d48', '#2563eb'); await p.click('[data-gradient-apply]'); await p.waitForTimeout(300);
    ok((await obj(p, sid)).style.gradient?.from === '#e11d48', '먼저 다른 색 그라데이션 넣음');
    await p.click('[data-gradient-page]'); await p.waitForTimeout(300);
    const g = (await obj(p, sid)).style.gradient;
    ok(g && g.from.toUpperCase() === pg.from.toUpperCase() && g.to.toUpperCase() === pg.to.toUpperCase() && g.angle === pg.angle, "'페이지 배경과 같게' 한 번 → 페이지 배경 그라데이션 색·각도 그대로", JSON.stringify({ g, pg }));
    await p.selectOption('#rvGradientTarget', 'text'); await p.waitForTimeout(150);
    ok(!(await p.isVisible('[data-gradient-page]')), '글자 대상엔 단추 숨김(글자가 배경에 묻히지 않게)');
    // 각도 보존: 페이지 대상 열고 색만 바꿔 적용 → 각도 그대로
    await p.selectOption('#rvGradientTarget', 'page'); await p.waitForTimeout(150);
    const angle0 = pg.angle, shown = await p.evaluate(() => document.querySelector('#rvGradientAngle').value);
    ok(shown === String(angle0), '페이지 각도 ' + angle0 + '° 그대로 보임', shown);
    await setColors(p, '#0f766e', '#fde68a'); await p.click('[data-gradient-apply]'); await p.waitForTimeout(300);
    const pg2 = await p.evaluate(() => Revival.getCurrentPage().gradient);
    ok(pg2.angle === angle0 && pg2.from === '#0f766e', '색만 바꿔 적용해도 각도 안 바뀜', JSON.stringify(pg2));
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await b.close(); }
  console.log(`== ${pass}/${pass + fail} 통과`); process.exit(fail ? 1 : 0);
})().catch(e => { console.log('FAIL 예외 ' + e.message.split('\n')[0]); console.log(`== ${pass}/${pass + fail + 1} 통과`); process.exit(1); });
