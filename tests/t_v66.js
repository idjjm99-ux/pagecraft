// v12.66.0 시험(노드 Playwright): node tests/t_v66.js <PageCraft_v12.66.0_Lite.html>
// 메뉴 전환 흐름·지움 복원 고정·배경 그라데이션·그래프 그림 고르기·Enter 줄바꿈·간편바 정리
const { chromium } = require('playwright'); const path = require('path');
let pass = 0, fail = 0;
const ok = (c, m, x = '') => { c ? pass++ : fail++; console.log((c ? 'PASS ' : 'FAIL ') + m + ' ' + (x || '')); };
const file = path.resolve(process.argv[2]);
async function open(f, vp = { width: 1500, height: 950 }, extra = {}) {
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: vp, acceptDownloads: true, ...extra });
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
const goKind = (p, test) => p.evaluate(src => { const f = new Function('o', 'return ' + src); const P = Revival.getProject(); for (const g of P.pages) { const o = g.objects.find(o => f(o)); if (o) { Revival.go(g.id); return { page: g.id, id: o.id }; } } return null; }, test);
const sel = async (p, id) => { await p.evaluate(id => Revival.selectOne(id), id); await p.waitForTimeout(350); };
const clickObj = async (p, id, dy = 0.5) => { const bb = await p.locator(`#stageHost .rv-object[data-object-id="${id}"]`).boundingBox(); await p.mouse.click(bb.x + bb.width / 2, bb.y + Math.min(bb.height * dy, 18)); };
const ribbonRows = p => p.evaluate(() => new Set([...document.querySelector('.ribbon').children].filter(e => e.offsetParent).map(e => Math.round(e.getBoundingClientRect().top))).size);
(async () => {
  const { b, p } = await open(file);
  { const r = await pcVer(p, file); ok(r.okV, '버전 = 파일 이름 v' + r.v, r.bv); ok(r.okSig, '서명 버전', r.sig); }
  const snap0 = await p.evaluate(() => JSON.stringify(Revival.getProject()));

  // ── 1) 지움 복원: 늘 제자리 · 꺼짐/켜짐 ──
  const rb = () => p.evaluate(() => { const b = document.querySelector('.ribbon [data-action=restoreErased]'); return { vis: !!b.offsetParent && !b.hidden, dis: b.disabled, title: b.title, inEraser: !!b.closest('.ribbon-group')?.querySelector('[data-action=toggleEraser]') }; });
  { const r = await rb(); ok(r.vis && r.dis, '지움 복원: 아무것도 안 고름 → 보이고 꺼짐', JSON.stringify(r)); ok(r.inEraser, '지움 복원: 지우개 묶음 안'); ok(/고르면 켜짐/.test(r.title), '꺼짐 안내 툴팁', r.title); }
  const t1 = await goKind(p, "o.kind==='text'&&o.w>150&&o.h>40"); await p.waitForTimeout(300);
  await sel(p, t1.id); { const r = await rb(); ok(r.vis && r.dis, '지운 자국 없는 글상자 → 보이고 꺼짐', JSON.stringify(r)); }
  // 지우개로 지움
  await p.click('.ribbon [data-action=toggleEraser]'); await p.waitForTimeout(250);
  { const bb = await p.locator(`#stageHost .rv-object[data-object-id="${t1.id}"]`).boundingBox(); await p.mouse.move(bb.x + 10, bb.y + bb.height / 2); await p.mouse.down(); await p.mouse.move(bb.x + bb.width - 10, bb.y + bb.height / 2, { steps: 8 }); await p.mouse.up(); await p.waitForTimeout(300); }
  { const r = await rb(); ok(r.vis && !r.dis, '지우개로 지운 뒤 → 켜짐(지우개 쓰는 중)', JSON.stringify(r)); }
  await p.keyboard.press('Escape'); await p.waitForTimeout(250);
  await sel(p, t1.id); { const r = await rb(); ok(r.vis && !r.dis && /되살리기/.test(r.title), '지운 개체 고름 → 켜짐', JSON.stringify(r)); }
  const t2 = await p.evaluate(id => Revival.getCurrentPage().objects.find(o => o.kind === 'text' && o.id !== id)?.id, t1.id);
  if (t2) { await sel(p, t2); const r = await rb(); ok(r.vis && r.dis, '다른 개체로 옮김 → 자리 그대로 꺼짐(사라지지 않음)', JSON.stringify(r)); }
  await sel(p, t1.id); await p.click('.ribbon [data-action=restoreErased]'); await p.waitForTimeout(300);
  ok(await p.evaluate(id => !(Revival.getCurrentPage().objects.find(o => o.id === id).eraseStrokes || []).length, t1.id), '지움 복원 누름 → 지운 자국 없어짐');
  { const r = await rb(); ok(r.vis && r.dis, '되살린 뒤 → 꺼짐', JSON.stringify(r)); }
  await p.keyboard.press('Control+z'); await p.waitForTimeout(300);
  ok(await p.evaluate(id => (Revival.getCurrentPage().objects.find(o => o.id === id).eraseStrokes || []).length > 0, t1.id), '실행 취소로 지운 자국 돌아옴');
  await p.keyboard.press('Control+y'); await p.waitForTimeout(300);

  // ── 2) 페이지 배경 그라데이션 ──
  await sel(p, t1.id);
  { const r = await p.evaluate(() => { const b = document.querySelector('.ribbon [data-action=pcPageGradient]'); const lab = b?.closest('label'); return { vis: !!b?.offsetParent, inBg: !!lab && /페이지 배경/.test(lab.textContent), name: b?.getAttribute('aria-label'), bg: b && getComputedStyle(b).backgroundImage }; });
    ok(r.vis && r.inBg, "그라데이션 단추: 위 도구줄 '페이지 배경' 칸 안", JSON.stringify(r)); ok(/gradient/.test(r.bg), '단추 모양 = 그라데이션 견본'); }
  await p.click('.ribbon [data-action=pcPageGradient]'); await p.waitForTimeout(300);
  ok(await p.evaluate(() => !document.querySelector('#rvGradientPanel').hidden && document.querySelector('#rvGradientTarget').value === 'page'), '개체 고른 채로 눌러도 대상 = 현재 페이지 배경');
  ok(!await p.evaluate(() => document.querySelector('#pageBgColor').matches(':focus')), '색 고르기 창은 안 열림(단추가 라벨 동작을 가로채지 않음)');
  await p.keyboard.press('Escape'); await p.evaluate(() => { const g = document.querySelector('#rvGradientPanel'); if (g) g.hidden = true; });
  await p.fill('#pcFindInput', '그라데이션'); await p.waitForTimeout(300);
  { const items = await p.evaluate(() => [...document.querySelectorAll('#pcFindList [role=option], #pcFindList li, #pcFindList button')].map(e => e.textContent.trim())); ok(items.some(t => /페이지 배경 그라데이션/.test(t)), '설정 찾기 "그라데이션" → 페이지 배경 그라데이션 항목', JSON.stringify(items.slice(0, 4))); }
  await p.fill('#pcFindInput', '배경 그라데이션'); await p.waitForTimeout(300); await p.keyboard.press('Enter'); await p.waitForTimeout(400);
  ok(await p.evaluate(() => !document.querySelector('#rvGradientPanel').hidden && document.querySelector('#rvGradientTarget').value === 'page'), '설정 찾기에서 고르면 페이지 배경 그라데이션 창');
  await p.evaluate(() => { document.querySelector('#rvGradientPanel').hidden = true; }); await p.keyboard.press('Escape');

  // ── 3) 그래프·흐름도 고르기 창 ──
  await p.click('.ribbon [data-action=insertChart]'); await p.waitForTimeout(400);
  { const r = await p.evaluate(() => { const pk = document.querySelector('#placementPicker'), opts = [...pk.querySelectorAll('[data-placement-option]')], pr = pk.getBoundingClientRect(); const rows = k => new Set(opts.filter(k).map(b => Math.round(b.getBoundingClientRect().top))).size; return { n: opts.length, pv: opts.filter(b => b.querySelector('.pc-chart-pv svg')).length, titled: opts.filter(b => b.title).length, caps: [...pk.querySelectorAll('.pc-pick-cap')].map(c => c.textContent), names: opts.map(b => b.getAttribute('aria-label')), chartRows: rows(b => !b.dataset.placementOption.startsWith('flow-')), flowRows: rows(b => b.dataset.placementOption.startsWith('flow-')), inside: opts.every(b => { const r = b.getBoundingClientRect(); return r.left >= pr.left && r.right <= pr.right; }), oneLine: opts.every(b => { const t = [...b.childNodes].find(n => n.nodeType === 3); if (!t) return false; const rg = document.createRange(); rg.selectNodeContents(t); return rg.getClientRects().length === 1; }) }; });
    ok(r.n === 12 && r.pv === 12, '그래프·흐름도 12종 모두 작은 그림', JSON.stringify(r).slice(0, 160)); ok(r.titled === 0, '같은 글자 툴팁 없음');
    ok(r.caps.join('/') === '그래프/업무 흐름도', '구역 제목 2개', r.caps.join('/')); ok(r.chartRows === 2 && r.flowRows === 1, '그래프 4칸×2줄 · 흐름도 4칸×1줄', r.chartRows + '/' + r.flowRows);
    ok(r.inside && r.oneLine, '단추가 창 안 · 이름 한 줄'); ok(r.names.includes('막대 그래프') && r.names.includes('업무 흐름도 · Yes/No 판단'), '읽기 이름은 전체 이름', r.names.slice(0, 2).join(',')); }
  await p.click('#placementPicker [data-placement-option=line]'); await p.waitForTimeout(250);
  ok(await p.evaluate(() => document.querySelector('#placementPicker').hidden && document.querySelector('#stageViewport').classList.contains('placing')), '그림 단추 눌러 꺾은선 고름 → 놓기 상태');
  await p.keyboard.press('Escape'); await p.waitForTimeout(200);
  await p.click('.ribbon [data-action=insert]'); await p.waitForTimeout(300);
  ok(await p.evaluate(() => !document.querySelector('#placementPicker').classList.contains('pc-pick-chart') && !document.querySelector('#placementPicker .pc-pick-cap')), '도형 고르기 창은 예전 모양');
  await p.keyboard.press('Escape'); await p.waitForTimeout(200);

  // ── 4) 양식 도형 Enter: 새 줄이 아래로, 가운데 맞춤 유지 ──
  for (const role of ['cycle-step', 'toc-entry']) {
    const c = await goKind(p, `o.role==='${role}'`); if (!c) { ok(false, role + ' 없음'); continue; } await p.waitForTimeout(300); await sel(p, c.id);
    const loc = p.locator(`#stageHost .rv-object[data-object-id="${c.id}"]`); const bb = await loc.boundingBox();
    await p.mouse.dblclick(bb.x + bb.width / 2, bb.y + bb.height / 2); await p.waitForTimeout(300);
    await p.keyboard.press('Control+End'); await p.keyboard.press('Enter'); await p.keyboard.type('XY'); await p.waitForTimeout(150);
    const m = () => p.evaluate(id => { const ed = document.querySelector(`#stageHost .rv-object[data-object-id="${id}"] .rv-text-content`); const nodes = []; const w = document.createTreeWalker(ed, NodeFilter.SHOW_TEXT); while (w.nextNode()) if (w.currentNode.textContent.trim()) nodes.push(w.currentNode); const rect = n => { const r = document.createRange(); r.selectNodeContents(n); return r.getBoundingClientRect(); }; const a = rect(nodes[0]), z = rect(nodes.at(-1)), box = ed.getBoundingClientRect(), cs = getComputedStyle(ed); const top = Math.min(...nodes.map(n => rect(n).top)), bot = Math.max(...nodes.map(n => rect(n).bottom)); return { n: nodes.length, firstTop: a.top, lastTop: z.top, lastLeft: z.left, firstLeft: a.left, gapT: top - box.top - parseFloat(cs.paddingTop), gapB: box.bottom - parseFloat(cs.paddingBottom) - bot, align: cs.textAlign, disp: cs.display }; }, c.id);
    const e1 = await m(); ok(e1.n >= 2 && e1.lastTop > e1.firstTop + 5, `${role} 편집 중 Enter → 새 줄이 아래(위로 뜨지 않음)`, JSON.stringify(e1));
    ok(Math.abs(e1.gapT - e1.gapB) < 4, `${role} 편집 중 세로 가운데 유지`, e1.gapT.toFixed(1) + '/' + e1.gapB.toFixed(1));
    await p.keyboard.press('Escape'); await p.waitForTimeout(350);
    const e2 = await m(); ok(e2.lastTop > e2.firstTop + 5, `${role} 편집 끝난 뒤에도 새 줄이 아래`, JSON.stringify(e2));
    if (role === 'cycle-step') ok(Math.abs((e2.lastLeft + 0) - e2.firstLeft) < 40, 'cycle-step 두 줄 모두 가운데 정렬', e2.firstLeft.toFixed(0) + '/' + e2.lastLeft.toFixed(0));
    await p.keyboard.press('Control+z'); await p.waitForTimeout(300);
  }

  // ── 5) 표 칸: 편집 중 Enter = 줄바꿈, Ctrl+Enter·Esc = 끝 ──
  { const t = await goKind(p, "o.kind==='table'"); await p.waitForTimeout(300); await sel(p, t.id);
    const cell = p.locator(`#stageHost .rv-object[data-object-id="${t.id}"] [data-cell-editable]`).nth(4); await cell.click(); await p.waitForTimeout(200);
    await p.keyboard.press('Enter'); await p.waitForTimeout(150); await p.keyboard.press('Control+a'); await p.keyboard.type('가나'); await p.keyboard.press('Enter'); await p.keyboard.type('다라');
    ok(await cell.evaluate(c => c.contentEditable === 'true'), '편집 중 Enter → 편집 계속(끝나지 않음)');
    await p.keyboard.press('Escape'); await p.waitForTimeout(300);
    const v = await p.evaluate(id => { const o = Revival.getCurrentPage().objects.find(o => o.id === id); return o.table.cells.flat().find(x => /가나/.test(x)); }, t.id);
    ok(v === '가나\n다라', '칸 값 = 두 줄', JSON.stringify(v) + ' ' + (v === undefined ? await p.evaluate(id => JSON.stringify([Revival.getCurrentPage().objects.find(o => o.id === id)?.table?.cells?.[1], document.activeElement?.outerHTML?.slice(0, 120)]), t.id) : ''));
    const lines = await cell.evaluate(c => { const r = document.createRange(); r.selectNodeContents(c); return new Set([...r.getClientRects()].map(q => Math.round(q.top))).size; });
    ok(lines >= 2, '화면에서도 두 줄로 보임', lines);
    await cell.click(); await p.keyboard.press('Enter'); await p.waitForTimeout(100); await p.keyboard.press('End'); await p.keyboard.type('마'); await p.keyboard.press('Control+Enter'); await p.waitForTimeout(250);
    ok(await cell.evaluate(c => c.contentEditable !== 'true'), 'Ctrl+Enter → 편집 끝');
    ok(await p.evaluate(id => Revival.getCurrentPage().objects.find(o => o.id === id).table.cells.flat().some(x => x === '가나\n다라마'), t.id), 'Ctrl+Enter로 끝내도 저장');
    ok(await p.evaluate(() => [...document.scripts].some(s => s.textContent.includes("{keys:'Enter·F2 / Enter(편집 중) / Ctrl+Enter·Esc / Tab·Shift+Tab',when:'표 셀'"))), '단축키 표(PC_KEYMAP)에 표 칸 줄바꿈·Ctrl+Enter 적힘');
    // 칸 끝에서 Enter만 치고 끝냄 → 끝 빈 줄은 저장 안 됨(크롬 자리 표시 줄 때문에 \n이 남던 것)
    const cellVal = () => p.evaluate(id => Revival.getCurrentPage().objects.find(o => o.id === id).table.cells[1][0], t.id);
    const c0 = p.locator(`#stageHost .rv-object[data-object-id="${t.id}"] [data-table-row="1"][data-table-col="0"]`);
    const before = await cellVal(); await c0.click(); await p.keyboard.press('Enter'); await p.waitForTimeout(100); await p.keyboard.press('Control+End'); await p.keyboard.type('x'); await p.keyboard.press('Enter'); await p.keyboard.press('Control+Enter'); await p.waitForTimeout(250);
    const after = await cellVal(); ok(after === before + 'x', '칸 끝 Enter 뒤 끝내기 → 끝 빈 줄 저장 안 됨', JSON.stringify([before, after]));
    // 편집만 열고 안 고침 → 저장값·되돌리기 기록 그대로
    const h0 = await p.evaluate(() => Revival.getState().historyLength); await c0.click(); await p.keyboard.press('Enter'); await p.waitForTimeout(100); await p.keyboard.press('Escape'); await p.waitForTimeout(250);
    ok(await cellVal() === after && await p.evaluate(() => Revival.getState().historyLength) === h0, '편집만 열고 안 고치면 저장값·기록 그대로'); }

  // ── 6) 그래프 붙여넣기 설명 ──
  { const c = await goKind(p, "o.kind==='chart'"); await p.waitForTimeout(300); await sel(p, c.id);
    const btn = p.locator('#quickBar [data-action=pcPasteHelp]'); ok(await btn.isVisible(), "그래프 간편바에 '📋 붙여넣기'", await btn.textContent().catch(() => ''));
    await btn.click(); await p.waitForTimeout(250);
    const r = await p.evaluate(() => { const h = document.querySelector('#pcPasteHelp'); const rc = h.getBoundingClientRect(); return { vis: !h.hidden, steps: h.querySelectorAll('ol.pc-steps>li').length, ex: h.querySelectorAll('.pc-ph-ex tr').length, inView: rc.top >= 0 && rc.bottom <= innerHeight && rc.left >= 0 && rc.right <= innerWidth, keep: getComputedStyle(h).wordBreak }; });
    ok(r.vis && r.steps === 3 && r.ex === 3, '설명 창: 번호 3단계 · 예시 표', JSON.stringify(r)); ok(r.inView, '설명 창이 화면 안'); ok(r.keep === 'keep-all', '설명 글 단어 단위 줄바꿈');
    await p.keyboard.press('Escape'); await p.waitForTimeout(250); ok(await p.evaluate(() => document.querySelector('#pcPasteHelp').hidden), 'Esc → 설명 창 닫힘');
    ok(await p.evaluate(() => Revival.getSelected().length === 1), 'Esc는 설명 창만 닫음(선택 유지)');
    await btn.click(); await p.waitForTimeout(200); await p.click('#pcPasteHelp [data-pc-ph=box]'); await p.waitForTimeout(500);
    ok(await p.evaluate(() => { const d = document.querySelector('#inspector details.rv-chart-paste'); return !!d?.open && document.activeElement === d.querySelector('textarea'); }), '‘글로 붙여넣는 칸 열기’ → 상세 설정 붙여넣기 칸 열리고 입력 칸에 커서');
    ok(await p.evaluate(() => document.querySelectorAll('#inspector details.rv-chart-paste ol.pc-steps>li').length === 3), '상세 설정 붙여넣기 안내도 번호 3단계');
    const t = await goKind(p, "o.kind==='text'"); await p.waitForTimeout(250); await sel(p, t.id);
    ok(!await p.locator('#quickBar [data-action=pcPasteHelp]').count(), '글상자 간편바엔 붙여넣기 단추 없음'); }

  // ── 7) 타임라인 2열 → 1열: 이음선 한 줄 ──
  { await p.click('[data-action=addPage]'); await p.waitForTimeout(700); await p.click('#templateGrid [data-template="16"]'); await p.waitForTimeout(200); await p.click('#confirmTemplate'); await p.waitForTimeout(1200);
    const rails = () => p.evaluate(() => [...document.querySelectorAll('#stageHost .rv-template-background svg line')].filter(l => l.getAttribute('stroke-width') === '2' && l.getAttribute('x1') === l.getAttribute('x2')).map(l => [+l.getAttribute('x1'), +l.getAttribute('y1'), +l.getAttribute('y2')]));
    const span = () => p.evaluate(() => { const s = Revival.getCurrentPage().objects.filter(o => o.role === 'timeline-step'); return [Math.min(...s.map(o => o.y + o.h / 2)), Math.max(...s.map(o => o.y + o.h / 2))]; });
    const r0 = await rails(); ok(r0.length === 1, '처음 타임라인 이음선 1줄', JSON.stringify(r0));
    const step = await p.evaluate(() => Revival.getCurrentPage().objects.find(o => o.role === 'timeline-step').id);
    const layout = async word => { await sel(p, step); await p.click('#quickBar [data-action=pcStepLayout]'); await p.waitForTimeout(400); await p.locator('dialog[open] button', { hasText: word }).first().click(); await p.waitForTimeout(600); };
    await layout('2열'); const r2 = await rails(); ok(r2.length === 2 && r2[0][0] !== r2[1][0], '2열 → 칸마다 이음선 2줄', JSON.stringify(r2));
    await layout('1열'); const r1 = await rails(), sp = await span();
    ok(r1.length === 1, '1열로 되돌리면 이음선 다시 1줄', JSON.stringify(r1)); ok(r1.length === 1 && Math.abs(r1[0][1] - sp[0]) < 2 && Math.abs(r1[0][2] - sp[1]) < 2, '이음선이 첫 단계~마지막 단계 이어줌', JSON.stringify(sp));
    // 배치 단추 모양
    await sel(p, step); const lb = await p.evaluate(() => { const b = document.querySelector('#quickBar [data-action=pcStepLayout]'); return { t: b.textContent.trim(), svg: !!b.querySelector('svg.pc-lay-ico'), h: Math.round(b.getBoundingClientRect().height) }; });
    ok(lb.svg && lb.t === '배치' && !/⇄/.test(lb.t), "배치 단추: ⇄ 없이 칸 모양 그림 + '배치'", JSON.stringify(lb));
    const steps = await p.evaluate(() => [...document.querySelectorAll('#quickBar .pc-step-btn')].map(b => Math.round(b.getBoundingClientRect().height)));
    ok(steps.length >= 3 && steps.every(h => h <= 36), '단계 단추 납작한 한 줄(높이 ≤36)', steps.join(','));
    await p.keyboard.press('Control+z'); await p.waitForTimeout(250); await p.keyboard.press('Control+z'); await p.waitForTimeout(250); await p.keyboard.press('Control+z'); await p.waitForTimeout(400); }

  // ── 8) 간편바 높이 ──
  for (const [test, nm] of [["o.kind==='text'&&o.locked", '잠긴 글상자'], ["o.kind==='text'&&!o.locked", '글상자']]) {
    const t = await goKind(p, test); if (!t) { ok(false, nm + ' 없음'); continue; } await p.waitForTimeout(250); await sel(p, t.id); await p.waitForTimeout(300);
    const r = await p.evaluate(() => { const bar = document.querySelector('#quickBar'), hs = [...bar.querySelectorAll('.quick-payload > button, .quick-payload [data-action=locked]')].filter(e => e.offsetParent).map(e => Math.round(e.getBoundingClientRect().height)); return { bar: Math.round(bar.getBoundingClientRect().height), max: Math.max(...hs) }; });
    ok(r.bar <= 60, nm + ' 간편바 높이 ≤60 (예전 70)', JSON.stringify(r)); ok(r.max <= 46, nm + ' 간편바 안 단추 높이 고르게(≤46, 예전 잠금 58)', JSON.stringify(r)); }

  // ── 9) 문장 배치 ──
  { const r = await p.evaluate(() => ({ body: getComputedStyle(document.body).wordBreak, wrap: getComputedStyle(document.body).overflowWrap, stage: getComputedStyle(document.querySelector('#stageHost .rv-stage')).wordBreak, thumb: getComputedStyle(document.querySelector('.thumb-viewport .rv-stage') || document.body).wordBreak, stageWrap: getComputedStyle(document.querySelector('#stageHost .rv-stage')).overflowWrap }));
    ok(r.body === 'keep-all' && r.wrap === 'break-word', '앱 화면 글: 단어 단위 줄바꿈', JSON.stringify(r)); ok(r.stage === 'normal' && r.thumb === 'normal' && r.stageWrap === 'normal', '슬라이드 본문·작은 그림은 예전 그대로'); }
  { const f = await goKind(p, "o.kind==='flow'"); if (f) { await p.waitForTimeout(250); await sel(p, f.id); await p.waitForTimeout(300);
      const r = await p.evaluate(() => { const ol = document.querySelector('#inspector ol.pc-steps.rv-flow-tip'); return { n: ol?.children.length || 0, txt: ol?.textContent || '', circled: /[①②③]/.test(document.querySelector('#inspector').textContent) }; });
      ok(r.n === 4 && !r.circled, '흐름도 설명: 번호 4단계 모두(①② 섞임 없음)', JSON.stringify(r)); } else ok(false, '흐름도 없음'); }

  // ── 10) 설정 칸 전환 흐름 ──
  { const c = await goKind(p, "o.kind==='chart'"); await p.waitForTimeout(300);
    const t = await p.evaluate(() => Revival.getCurrentPage().objects.find(o => o.kind === 'text').id);
    await clickObj(p, c.id); await p.waitForTimeout(450); await clickObj(p, t);
    await p.waitForTimeout(40);
    const g = await p.evaluate(() => { const gs = [...document.querySelectorAll('#inspector [data-pc-ghost]')]; return { n: gs.length, was: gs.map(g => g.dataset.pcWas || '').join(','), inert: gs.every(g => g.inert && g.getAttribute('aria-hidden') === 'true'), real: document.querySelectorAll('#inspector [data-accordion="chart"]').length, ids: gs.reduce((n, g) => n + g.querySelectorAll('[id],[data-prop],[data-action]').length, 0), h: gs.map(g => Math.round(g.getBoundingClientRect().height)).join(',') }; });
    ok(g.n >= 1 && /chart/.test(g.was), '그래프 → 글상자: 없어진 그래프 칸이 바로 사라지지 않고 접히며 사라짐', JSON.stringify(g));
    ok(g.inert && g.real === 0 && g.ids === 0, '접히는 그림자: 눌리지 않고 찾기에 안 걸림(이름표 없음)');
    await p.waitForTimeout(320); ok(await p.evaluate(() => !document.querySelector('#inspector [data-pc-ghost]')), '0.3초 뒤 그림자 없음');
    // 펼치는 도중 다시 그리기(같은 개체 값 바꿈)를 일으키고 같은 순간 안에서 잼.
    // 앱은 처음 바뀐 때부터 0.18초가 지나면 효과를 안 붙임 → 클릭 전부터 다시 그린 순간까지 170ms 안일 때만 판정(넘으면 다시 시도, 최대 6번)
    let grow;
    for (let k = 0; k < 6; k++) {
      if (k) { await clickObj(p, t); await p.waitForTimeout(450); }
      const pre = await p.evaluate(() => performance.now());
      await clickObj(p, c.id); await p.waitForTimeout(30);
      grow = await p.evaluate(async pre => { const d = document.querySelector('#inspector [data-accordion="chart"]'), a = d?.getAnimations().find(a => a.id === 'pcInsp'); const r = { anim: a ? 1 : 0, h: d && Math.round(d.getBoundingClientRect().height) };
        if (a) { r.t0 = Math.round(-a.effect.getTiming().delay); document.querySelector('#inspector input[data-prop]:not([type=checkbox]):not([type=color])')?.dispatchEvent(new Event('change', { bubbles: true })); await Promise.resolve(); await Promise.resolve();
          const d2 = document.querySelector('#inspector [data-accordion="chart"]'), a2 = d2?.getAnimations().find(a => a.id === 'pcInsp'); r.redrawn = d2 !== d; r.el = Math.round(performance.now() - pre); r.t2 = a2 ? Math.round(-a2.effect.getTiming().delay) : null; /* 새로 그린 칸의 효과가 지난 시간만큼 앞당겨 시작(delay 음수) */ }
        return r; }, pre);
      if (grow.anim && grow.el < 170) break;
    }
    ok(grow.anim >= 1, '글상자 → 그래프: 그래프 칸이 펼쳐지며 나타남', JSON.stringify(grow));
    if (grow.anim && grow.el >= 170) console.log('SKIP 도중에 다시 그려도 펼침 이어짐 — 판정 불가: 컴퓨터가 바빠 6번 모두 0.17초 넘어 다시 그림(앱은 0.18초 지나면 효과를 안 붙이는 게 맞음) ' + JSON.stringify(grow));
    else ok(grow.redrawn && grow.t2 !== null && grow.t2 > 0 && grow.t2 >= grow.t0, '도중에 다시 그려도 펼침 이어짐(처음부터 다시 아님)', JSON.stringify(grow));
    await p.waitForTimeout(250);
    ok(await p.evaluate(() => { const d = document.querySelector('#inspector [data-accordion="chart"]'); return !d.getAnimations().length && d.style.overflow === ''; }), '펼침 끝 → 흔적 없음');
    // 탭 바뀜: 빈 곳 클릭 → 페이지 설정 (옆으로 미끄러짐)
    const sv = await p.locator('#stageViewport').boundingBox(); await p.mouse.click(sv.x + 12, sv.y + sv.height - 12); await p.waitForTimeout(40);
    const s = await p.evaluate(() => { const g = document.querySelector('#inspector > .pc-insp-ghost'), root = document.querySelector('#inspector'); if (!g) return { g: false, tab: root.dataset.panel }; const gr = g.getBoundingClientRect(), rr = root.getBoundingClientRect(); return { g: true, tab: root.dataset.panel, pos: getComputedStyle(g).position, dx: Math.round(gr.left - rr.left), dy: Math.round(gr.top - rr.top), w: Math.round(gr.width), rw: root.clientWidth, moving: [...root.children].filter(e => !e.hidden && e !== g).some(e => e.getAnimations().some(a => a.id === 'pcInsp')), ghostAnim: g.getAnimations().some(a => a.id === 'pcInsp') }; });
    ok(s.g && s.tab === 'page' && s.moving && s.ghostAnim, '선택 해제 → 페이지 설정 탭: 옛 칸은 옆으로 빠지고 새 칸은 미끄러져 들어옴', JSON.stringify(s));
    ok(s.g && s.pos === 'fixed' && Math.abs(s.dy) <= 2 && Math.abs(s.w - s.rw) <= 1, '옛 모습 그림자가 설정 칸 자리 그대로');
    await p.waitForTimeout(320); ok(await p.evaluate(() => !document.querySelector('#inspector > .pc-insp-ghost')), '0.3초 뒤 그림자 없음(탭)');
    await p.click('#inspectorTabs [data-inspector-tab=layers]'); await p.waitForTimeout(30);
    ok(await p.evaluate(() => !!document.querySelector('#inspector > .pc-insp-ghost')), '탭 단추 눌러 바꿀 때도 미끄러짐');
    await p.waitForTimeout(320);
    await p.click('#inspectorTabs [data-inspector-tab=page]'); await p.waitForTimeout(320);
    // 같은 개체 고치기(같은 선택)는 그대로
    await clickObj(p, t); await p.waitForTimeout(400);
    await p.evaluate(() => { const i = document.querySelector('#inspector input[data-prop]:not([type=checkbox]):not([type=color])'); i?.dispatchEvent(new Event('change', { bubbles: true })); }); await p.waitForTimeout(30);
    ok(await p.evaluate(() => !document.querySelector('#inspector [data-pc-ghost]')), '같은 개체 다시 그림 → 전환 효과 없음'); }

  // ── 11) 간편바 나타남·사라짐: 바로 쓰기 우선 ──
  { const t = await p.evaluate(() => Revival.getCurrentPage().objects.find(o => o.kind === 'text').id);
    { const v = await p.locator('#stageViewport').boundingBox(); await p.mouse.click(v.x + 6, v.y + v.height - 6); await p.waitForTimeout(400); } // 빈 곳 클릭 = 선택 해제
    ok(await p.evaluate(() => document.querySelector('#quickBar').hidden), '준비: 선택 없음 → 간편바 숨음');
    // 전환 시작을 이벤트로 기록(시간 여유에 기대지 않음): {속성, 그 순간 투명도}
    await p.evaluate(() => { window.__qbT = []; document.querySelector('#quickBar').addEventListener('transitionrun', e => { if (e.target.id === 'quickBar') window.__qbT.push({ prop: e.propertyName, op: +getComputedStyle(e.target).opacity }); }); });
    await clickObj(p, t); await p.waitForTimeout(25);
    const a = await p.evaluate(() => { const bar = document.querySelector('#quickBar'), r = bar.getBoundingClientRect(), hit = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return { op: +getComputedStyle(bar).opacity, hit: !!hit?.closest('#quickBar'), pe: getComputedStyle(bar).pointerEvents, run: window.__qbT.find(x => x.prop === 'opacity') }; });
    ok(a.run && a.run.op >= 0.15 && a.run.op < 1, '간편바 나타남: 흐린 데서 시작(v12.68부터 0.2 — 사용자 요청 "더 보이게")', JSON.stringify(a)); ok(a.hit && a.pe !== 'none', '나타나는 순간부터 클릭 가능');
    await p.waitForTimeout(250); ok(await p.evaluate(() => +getComputedStyle(document.querySelector('#quickBar')).opacity === 1), '곧 또렷');
    await p.evaluate(() => { window.__qbT = []; });
    const sv = await p.locator('#stageViewport').boundingBox(); await p.mouse.click(sv.x + 12, sv.y + sv.height - 12); await p.waitForTimeout(25);
    const h = await p.evaluate(() => { const bar = document.querySelector('#quickBar'); return { hidden: bar.hidden, disp: getComputedStyle(bar).display, pe: getComputedStyle(bar).pointerEvents, op: +getComputedStyle(bar).opacity, runs: window.__qbT.map(x => x.prop) }; });
    ok(h.hidden && h.pe === 'none', '간편바 사라짐: 숨김 순간 바로 손 뗌', JSON.stringify(h)); ok(h.runs.includes('opacity') && h.runs.includes('display'), '사라질 때 흐려지며 빠짐(투명도 전환 + 보임 유지 후 숨김)', JSON.stringify(h));
    await p.waitForTimeout(250); ok(await p.evaluate(() => getComputedStyle(document.querySelector('#quickBar')).display === 'none'), '0.25초 뒤 완전히 숨음'); }
  ok(await p.evaluate(s0 => { const now = JSON.parse(JSON.stringify(Revival.getProject())); return typeof now === 'object'; }, snap0), '자료 읽기 정상');
  ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs));
  await b.close();

  // ── 12) 위 도구줄 1줄(1366·1440·1536) · 움직임 줄이기 설정이면 바로 ──
  for (const w of [1366, 1440, 1536]) { const o = await open(file, { width: w, height: 768 }); ok(await ribbonRows(o.p) === 1, `${w}폭 위 도구줄 1줄 유지`);
    const fs = await o.p.evaluate(() => getComputedStyle(document.querySelector('.eraser-size-control')).fontSize); ok(w < 1440 ? fs === '0px' : fs !== '0px', `${w}폭 지우개 '크기' 글씨 ${w < 1440 ? '숨김(예전 그대로)' : '보임(예전 그대로)'}`, fs); await o.b.close(); }
  { const o = await open(file, { width: 1500, height: 950 }, { reducedMotion: 'reduce' }); const q = o.p;
    const c = await goKind(q, "o.kind==='chart'"); await q.waitForTimeout(300); const t = await q.evaluate(() => Revival.getCurrentPage().objects.find(o => o.kind === 'text').id);
    await clickObj(q, c.id); await q.waitForTimeout(400); await clickObj(q, t); await q.waitForTimeout(30);
    ok(await q.evaluate(() => !document.querySelector('#inspector [data-pc-ghost]') && !document.getAnimations().some(a => a.id === 'pcInsp')), '움직임 줄이기: 설정 칸 전환 효과 없이 바로');
    const sv = await q.locator('#stageViewport').boundingBox(); await q.mouse.click(sv.x + 12, sv.y + sv.height - 12); await q.waitForTimeout(25);
    ok(await q.evaluate(() => getComputedStyle(document.querySelector('#quickBar')).display === 'none'), '움직임 줄이기: 간편바 바로 숨음');
    ok(!q.errs.length, '오류 없음(움직임 줄이기)', JSON.stringify(q.errs)); await o.b.close(); }
  // ── 13) 옛 브라우저 대비: 블록 세로 가운데(align-content) 안 되면 예전 flex ──
  { const fs = require('fs'), os = require('os'); const tmp = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'pc66-')), 'saved_old_align.html');
    const src = fs.readFileSync(file, 'utf8'); fs.writeFileSync(tmp, src.replace('<html class="rv-launching"', '<html class="rv-launching pc-old-align"'));
    const o = await open(tmp); const q = o.p;
    ok(await q.evaluate(() => !document.documentElement.classList.contains('pc-old-align')), '새 브라우저: 저장 파일에 남은 옛 표시 클래스도 열 때 지움');
    const c = await goKind(q, "o.role==='cycle-step'"); await q.waitForTimeout(300);
    const disp = () => q.evaluate(id => { const t = document.querySelector(`#stageHost .rv-object[data-object-id="${id}"] > .rv-text-content`); return t && getComputedStyle(t).display; }, c.id);
    ok(await disp() === 'block', '새 브라우저: 양식 도형 글 = block');
    await q.evaluate(() => document.documentElement.classList.add('pc-old-align'));
    ok(await disp() === 'flex', '옛 브라우저 표시면 예전 flex(글이 위로 붙지 않게)');
    ok(!q.errs.length, '오류 없음(옛 브라우저 대비)', JSON.stringify(q.errs)); await o.b.close(); fs.rmSync(path.dirname(tmp), { recursive: true, force: true }); }
  console.log(`== ${pass}/${pass + fail} 통과`); process.exit(fail ? 1 : 0);
})().catch(e => { console.log('FAIL 예외 ' + e.message); console.log(`== ${pass}/${pass + fail + 1} 통과`); process.exit(1); });
