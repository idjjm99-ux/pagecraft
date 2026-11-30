// v12.56.0 시험(노드 Playwright): node tests/t_v56.js <PageCraft_v12.56.0_Lite.html>
// 한 기능 한 자리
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

  const vis = (p, sel) => p.evaluate(s => { const e = document.querySelector(s); if (!e) return false; const r = e.getBoundingClientRect(), c = getComputedStyle(e); return r.width > 0 && r.height > 0 && c.visibility !== 'hidden' && c.display !== 'none'; }, sel);
  const pickText = async (p, txt) => { const id = await p.evaluate(t => Revival.getCurrentPage().objects.find(o => o.kind === 'text' && (!t || o.text === t)).id, txt); await p.evaluate(id => Revival.selectOne(id), id); await p.waitForTimeout(350); return id; };
  const objOf = (p, id) => p.evaluate(id => JSON.parse(JSON.stringify(Revival.getCurrentPage().objects.find(o => o.id === id))), id);
  const find = async (p, q) => { await p.fill('#pcFindInput', q); await p.waitForTimeout(200); return p.evaluate(() => [...document.querySelectorAll('#pcFindList [data-pc-find]')].map(b => b.textContent.replace(/\s+/g, ' ').trim())); };
  const findGo = async (p, q, name) => { await find(p, q); const b = p.locator('#pcFindList [data-pc-find]', { hasText: name }).first(); if (!await b.count()) return false; await b.click(); await p.waitForTimeout(450); return true; };
  const flashed = p => p.evaluate(() => { const e = document.querySelector('.pc-flash'); if (!e) return null; const r = e.getBoundingClientRect(); return { inQb: !!e.closest('#quickBar'), inInsp: !!e.closest('#inspector'), inRib: !!e.closest('.ribbon'), inPop: !!e.closest('#pcLockPop'), vis: r.width > 0 && r.height > 0 && r.bottom <= innerHeight && r.top >= 0, t: (e.textContent || e.title || '').replace(/\s+/g, ' ').trim().slice(0, 30) }; });

  // ── 1) 위 서식 줄 없음 · 도구줄 2줄 · 무대 넓어짐 ──
  for (const [w, h] of [[1366, 657], [1093, 491], [1920, 1080]]) {
    const { b, p } = await open(file, { width: w, height: h }); const L = `${w}×${h}`;
    const g = await p.evaluate(() => { const R = s => document.querySelector(s)?.getBoundingClientRect(); return { fmt: !!document.querySelector('.ribbon-format'), swap: !!document.querySelector('.ribbon [data-action=swapLayout]'), bg: !!document.querySelector('.ribbon #pageBgColor'), lock: !!document.querySelector('.ribbon [data-action=pageLockMenu]'), rib: R('.ribbon').height, sv: R('#stageViewport').height }; });
    ok(!g.fmt && !g.swap && g.bg && g.lock, `${L}: 위 서식 줄·좌우 교환 단추 없음, 페이지 배경·배치 잠금은 위 도구줄`, JSON.stringify(g));
    ok(g.rib <= (w < 1200 ? 120 : 95), `${L}: 위 도구줄 높이 ${Math.round(g.rib)}px (v12.55 1366에서 153)`);
    ok(!p.errs.length, `${L}: 오류 없음`, JSON.stringify(p.errs)); await b.close();
  }

  // ── 2) 간편편집바 한 줄, 나머지는 ⋯ 더보기 ──
  for (const [w, h] of [[1366, 657], [1536, 737], [1280, 597]]) {
    const { b, p } = await open(file, { width: w, height: h }); const L = `${w}×${h}`;
    await pickText(p);
    const q = await p.evaluate(() => { const bar = document.getElementById('quickBar'), r = bar.getBoundingClientRect(); const v = s => { const e = bar.querySelector(s); return !!e && e.getClientRects().length > 0 && getComputedStyle(e).display !== 'none'; };
      return { h: r.height, size: v('[data-quick-font-size]'), bold: v('[data-action=bold]'), ul: v('[data-action=underline]'), al: v('[data-action=textAlignCenter]'), col: v('input[data-quick-color]'), fill: v('[data-quick-fill]'), lock: v('[data-action=locked]'), more: v('.rv-qb-more'),
        sw: v('.text-swatch'), bul: v('[data-rich=insertUnorderedList]'), font: v('#fontFamily') }; });
    ok(q.h <= 76, `${L}: 간편편집바 한 줄 (높이 ${Math.round(q.h)})`);
    ok(q.size && q.bold && q.ul && q.al && q.col && q.fill && q.lock && q.more, `${L}: 바에 크기·굵게·밑줄·맞춤·글씨색·배경·잠금·⋯`, JSON.stringify(q));
    ok(!q.sw && !q.bul && !q.font, `${L}: 자동·흰·검정·글머리·글꼴은 ⋯ 안`, JSON.stringify(q));
    ok(!p.errs.length, `${L}: 오류 없음`, JSON.stringify(p.errs)); await b.close();
  }

  // ── 3) 원칙: 빠진 18칸 각각 = 개체 고른 뒤 2번 안에 닿음 + 찾기 상위 3개 안 ──
  { const { b, p } = await open(file, { width: 1366, height: 768 });
    // [기능, 찾기 말, 찾기 결과 이름, 바/상세 설정 선택자]
    const T = [['개체 글꼴', '글꼴', '개체 글꼴', '#quickBar #fontFamily'], ['글자 크기', '글자 크기', '글자 크기·굵게', '#quickBar [data-quick-font-size]'], ['굵게', '굵게', '글자 크기·굵게', '#quickBar [data-action=bold]'],
      ['밑줄', '밑줄', '글자 크기·굵게', '#quickBar [data-action=underline]'], ['글자 맞춤', '맞춤', '글자 크기·굵게', '#quickBar [data-action=textAlignCenter]'], ['글씨색', '글씨색', '글씨색', '#quickBar input[data-quick-color]'],
      ['자동 글씨', '자동', '글씨색', '#quickBar .auto-swatch'], ['흰 글씨', '흰색', '글씨색', '#quickBar .white-swatch'], ['검정 글씨', '검정', '글씨색', '#quickBar .black-swatch'],
      ['개체 배경', '개체 배경', '개체 배경색', '#quickBar [data-quick-fill]'], ['그라데이션', '그라데이션', '그라데이션', '#quickBar [data-action=unifiedGradient]'], ['테두리색', '테두리', '테두리 색', '#inspector input[data-prop=stroke]'],
      ['테두리 두께', '두께', '테두리·선 두께', '#quickBar .rv-quick-stroke'], ['기호', '기호', '기호·특수문자', '#quickBar [data-action=symbols]'], ['배경 투명도', '투명', '배경 투명도', '#inspector #bgTransparency'],
      ['페이지 배경', '페이지 배경', '페이지 배경색', '.ribbon #pageBgColor'], ['좌우 교환', '좌우', '좌우 교환', null], ['배치 잠금 한꺼번에', '풀기', '이 페이지 잠금 모두 풀기', '.ribbon [data-action=pageLockMenu]']];
    for (const [n, q, name, sel] of T) {
      await p.evaluate(() => { try { localStorage.removeItem('pc-qb-more'); } catch (e) { } }); await p.keyboard.press('Escape'); await pickText(p, '전자 접수 도입');
      await p.locator('#inspectorTabs [data-inspector-tab="object"]').click(); await p.waitForTimeout(250);
      if (sel) { let clicks = 0; if (!await vis(p, sel) && await vis(p, '#quickBar .rv-qb-more') && !(await p.evaluate(() => document.getElementById('quickBar').classList.contains('rv-qb-expanded')))) { await p.click('#quickBar .rv-qb-more'); await p.waitForTimeout(350); clicks++; }
        ok(await vis(p, sel), `${n}: 고른 뒤 ${clicks + 1}번 안에 닿음`, sel);
        if (clicks) { await p.click('#quickBar .rv-qb-more'); await p.waitForTimeout(300); } }
      const res = await find(p, q); const top = res.slice(0, 3).some(t => t.startsWith(name));
      ok(top, `${n}: 찾기 '${q}' 상위 3개에 '${name}'`, res.slice(0, 3).join(' / '));
      if (top) { await findGo(p, q, name); const f = await flashed(p); ok(f && f.vis, `${n}: 찾기 → 그 자리 보임·깜빡임`, JSON.stringify(f)); }
      await p.evaluate(() => document.getElementById('pcLockPop')?.remove());
    }
    ok(!p.errs.length, '원칙 시험 오류 없음', JSON.stringify(p.errs)); await b.close(); }

  // ── 4) 개체 글꼴(⋯ 안 같은 칸) · 배경 투명도(상세 설정) 실제로 바뀜 ──
  { const { b, p } = await open(file, { width: 1366, height: 768 });
    const id = await pickText(p); await p.click('#quickBar .rv-qb-more'); await p.waitForTimeout(300);
    const og = await p.evaluate(() => document.querySelectorAll('#fontFamily optgroup').length);
    await p.selectOption('#quickBar #fontFamily', 'NanumMyeongjo'); await p.waitForTimeout(400);
    ok((await objOf(p, id)).style.fontFamily === 'NanumMyeongjo', '⋯ 글꼴 → 개체 글꼴 바뀜', '');
    ok(og >= 2 && await p.evaluate(() => document.querySelectorAll('#fontFamily').length === 1), '글꼴 칸 하나(내장/PC 묶음 유지)', 'optgroup ' + og);
    await p.evaluate(() => { Revival.makeObject('chart'); }); await p.waitForTimeout(300); await p.evaluate(() => Revival.selectOne(Revival.getCurrentPage().objects.at(-1).id)); await p.waitForTimeout(300);
    ok(await p.evaluate(() => document.getElementById('fontFamily')?.parentElement?.id === 'pcPark' && document.querySelectorAll('#fontFamily').length === 1), '그래프 고르면 글꼴 칸은 보관함으로(바에 없음)');
    await p.evaluate(id => Revival.selectOne(id), id); await p.waitForTimeout(300); await p.locator('#inspectorTabs [data-inspector-tab="object"]').click(); await p.waitForTimeout(300);
    await p.evaluate(() => { const r = document.querySelector('#inspector #bgTransparency'); r.value = 40; r.dispatchEvent(new Event('input', { bubbles: true })); r.dispatchEvent(new Event('change', { bubbles: true })); }); await p.waitForTimeout(400);
    ok((await objOf(p, id)).style.bgTransparency === 40 && /40%/.test(await p.locator('#bgTransparencyValue').textContent()), '상세 설정 배경 투명도 40% 적용');
    await p.evaluate(() => { const c = document.getElementById('pageBgColor'); c.value = '#ffeecc'; c.dispatchEvent(new Event('change', { bubbles: true })); }); await p.waitForTimeout(400);
    ok(/ffeecc/i.test(await p.evaluate(() => Revival.getCurrentPage().pageBgColor || '')), '위 도구줄 페이지 배경 적용');
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await b.close(); }

  // ── 4-2) 글상자 고르고 ⋯ 펼친 채 HTML 저장 → 저장본에도 글꼴 칸 그대로 ──
  { const { b, ctx, p } = await open(file, { width: 1366, height: 768 });
    await pickText(p); await p.click('#quickBar .rv-qb-more'); await p.waitForTimeout(300);
    await p.click('.pc-save-toggle'); const [dl] = await Promise.all([p.waitForEvent('download', { timeout: 20000 }), p.click('#pcSavePanel [data-action=saveHTML]')]);
    const saved = path.join(require('os').tmpdir(), 'saved_v56.html'); await dl.saveAs(saved); await b.close();
    const html = require('fs').readFileSync(saved, 'utf8');
    ok(/<div id="pcPark" hidden(="")?><select[^>]*id="fontFamily"/.test(html) && (html.match(/id="fontFamily"/g) || []).length === 1, '저장본: 글꼴 칸은 보관함에 하나');
    const r = await open(saved, { width: 1366, height: 768 }); await pickText(r.p); if (!await vis(r.p, '#quickBar #fontFamily')) { await r.p.click('#quickBar .rv-qb-more'); await r.p.waitForTimeout(300); }
    ok(await vis(r.p, '#quickBar #fontFamily'), '저장본 열어도 ⋯ 안 글꼴 칸 있음'); ok(!r.p.errs.length, '저장본 오류 없음', JSON.stringify(r.p.errs)); await r.b.close(); }

  // ── 4-3) 여러 글상자 고름 → ⋯ 안 글자 맞춤(예전 위 서식 줄) ──
  { const { b, p } = await open(file, { width: 1366, height: 768 });
    const ids = await p.evaluate(() => Revival.getCurrentPage().objects.filter(o => o.kind === 'text').slice(3, 5).map(o => o.id));
    await p.evaluate(ids => { Revival.selectOne(ids[0]); }, ids); await p.waitForTimeout(200);
    const bx = await p.locator(`#stageHost .rv-object[data-object-id="${ids[1]}"]`).boundingBox(); await p.keyboard.down('Shift'); await p.mouse.click(bx.x + 5, bx.y + bx.height / 2); await p.keyboard.up('Shift'); await p.waitForTimeout(300);
    const n = (await p.evaluate(() => Revival.getSelected())).length;
    if (n === 2) { if (!await vis(p, '#quickBar [data-action=textAlignCenter]')) { await p.click('#quickBar .rv-qb-more'); await p.waitForTimeout(300); }
      await p.click('#quickBar [data-action=textAlignCenter]'); await p.waitForTimeout(300);
      const al = await p.evaluate(ids => ids.map(id => Revival.getCurrentPage().objects.find(o => o.id === id).style.textAlign), ids);
      ok(al.every(a => a === 'center'), '여러 글상자 ⋯ 글자 맞춤 → 모두 가운데', JSON.stringify(al)); }
    else ok(false, '여러 개 고름 준비', String(n));
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await b.close(); }

  // ── 5) 잠금: 클릭만 → 안내 없음, 끌면 → 까닭·풀기 단추 ──
  { const { b, p } = await open(file, { width: 1366, height: 768 });
    const ids = await p.evaluate(() => Revival.getCurrentPage().objects.filter(o => o.kind === 'text' && o.locked).map(o => o.id)); const id = ids[0];
    const box = await p.locator(`#stageHost .rv-object[data-object-id="${id}"]`).boundingBox(); const before = await objOf(p, id);
    await p.mouse.click(box.x + box.width / 2, box.y + box.height / 2); await p.waitForTimeout(600);
    const acts = () => p.evaluate(() => [...document.querySelectorAll('.pc-toast-act button')].filter(b => b.getClientRects().length).map(b => b.textContent.trim()));
    ok((await acts()).length === 0 && !(await p.locator('#pcLockTip.on').count()), '잠긴 글상자 클릭 → 안내 창 없음', JSON.stringify(await acts()));
    ok(await p.evaluate(id => Revival.getSelected().includes(id), id) && await p.evaluate(() => document.querySelector('#quickBar [data-action=locked]')?.dataset.lockState) === 'locked', '클릭하면 바로 고름 · 바 자물쇠 = 잠김');
    await p.mouse.move(box.x + box.width / 2, box.y + box.height / 2); await p.mouse.down(); await p.mouse.move(box.x + box.width / 2 + 40, box.y + box.height / 2 + 20, { steps: 5 }); await p.mouse.up(); await p.waitForTimeout(500);
    const a = await acts(); const after = await objOf(p, id);
    ok(a.some(t => /이것만 풀기/.test(t)) && a.some(t => /이 페이지 모두 풀기/.test(t)), '끌면 → [이것만 풀기][이 페이지 모두 풀기]', JSON.stringify(a));
    ok(after.x === before.x && after.y === before.y, '잠긴 개체는 안 움직임');
    await p.locator('.pc-toast-act button', { hasText: '이것만 풀기' }).click(); await p.waitForTimeout(400);
    ok(!(await objOf(p, id)).locked, '[이것만 풀기] → 풀림');
    // 찾기 '풀기'
    const res = await find(p, '풀기');
    ok(['이 페이지 잠금 모두 풀기', '문서 전체 잠금 풀기', '이 개체만 잠금 풀기'].every((n, i) => (res[i] || '').startsWith(n)), "찾기 '풀기' → 페이지·문서·이 개체 풀기가 맨 위 3개", res.slice(0, 4).join(' / '));
    await findGo(p, '풀기', '문서 전체 잠금 풀기');
    ok(await p.evaluate(() => document.activeElement?.dataset?.pcLock === 'doc:0' && !!document.getElementById('pcLockPop')), '→ 배치 잠금 창 열리고 [문서 전체 풀기]에 초점');
    for (const q of ['잠금 풀기', '전체 풀기', '해제']) { const r = await find(p, q); ok(r.slice(0, 3).some(t => /풀기|해제/.test(t) && /잠금/.test(t)), `찾기 '${q}' → 잠금 풀기 나옴`, r.slice(0, 3).join(' / ')); }
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await b.close(); }

  // ── 6) 버그: 잠긴 양식 글상자 글자 크기 올리면 그 크기로(상자만 늘고 자리 그대로) ──
  for (const [t, to] of [['2026 업무 보고', 40], ['2026 업무 보고', 72], ['전자 접수 도입', 96]]) {
    const { b, p } = await open(file, { width: 1366, height: 768 });
    const id = await p.evaluate(t => Revival.getCurrentPage().objects.find(o => o.text === t)?.id, t); if (!id) { ok(false, `글상자 ${t} 없음`); await b.close(); continue; }
    await p.evaluate(id => Revival.selectOne(id), id); await p.waitForTimeout(350); const o0 = await objOf(p, id);
    const inp = p.locator('#quickBar [data-quick-font-size]'); await inp.fill(String(to)); await inp.press('Enter'); await p.waitForTimeout(500);
    const o1 = await objOf(p, id); const g = await p.evaluate(id => { const c = document.querySelector(`#stageHost .rv-object[data-object-id="${id}"] .rv-text-content`); return { fs: parseFloat(getComputedStyle(c).fontSize), over: c.scrollHeight > c.clientHeight + 1 || c.scrollWidth > c.clientWidth + 1 }; }, id);
    const T = JSON.stringify(t).slice(1, 12);
    ok(g.fs === to, `${T} 잠김=${o0.locked} → ${to}: 화면 글자도 ${to}px`, 'got ' + g.fs);
    ok(o1.x === o0.x && o1.y === o0.y && o1.h >= o0.h && !g.over, `${T}: 자리 그대로·상자만 늘어 안 넘침`, `${o0.w}×${o0.h} → ${o1.w}×${o1.h}`);
    ok(o1.x + o1.w <= 1280 && o1.y + o1.h <= 720 + 1, `${T}: 페이지 밖으로 안 나감`);
    await p.keyboard.press('Escape'); await p.keyboard.press('Control+z'); await p.waitForTimeout(400); const o2 = await objOf(p, id);
    ok(o2.style.fontSize === o0.style.fontSize && o2.h === o0.h && o2.w === o0.w, `${T}: Ctrl+Z 한 번에 크기·상자 되돌림`);
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await b.close();
  }
  // 손으로 만든 글상자는 그대로(늘리지 않음)
  { const { b, p } = await open(file, { width: 1366, height: 768 });
    await p.evaluate(() => Revival.makeObject('text')); await p.keyboard.press('Escape'); await p.waitForTimeout(200); const id = await p.evaluate(() => Revival.getCurrentPage().objects.at(-1).id);
    await p.evaluate(id => Revival.selectOne(id), id); await p.waitForTimeout(300); const o0 = await objOf(p, id);
    const inp = p.locator('#quickBar [data-quick-font-size]'); await inp.fill('60'); await inp.press('Enter'); await p.waitForTimeout(400); const o1 = await objOf(p, id);
    ok(o1.style.fontSize === 60 && o1.w === o0.w && o1.h === o0.h, '직접 만든 글상자: 크기만 바뀜(상자 그대로, 예전과 같음)'); await b.close(); }

  // ── 7) 사용법 14단계 · 새 자리 ──
  { const bb = await chromium.launch(); const pg = await bb.newPage({ viewport: { width: 1500, height: 950 } }); const er = []; pg.on('pageerror', e => er.push(e.message));
    await pg.goto('file://' + file); await pg.waitForTimeout(3000); await pg.click('.rv-guide [data-guide=start]'); await pg.waitForTimeout(400);
    const titles = [], spots = []; for (let i = 0; i < 20; i++) { const h = await pg.locator('.rv-guide-card h3').textContent().catch(() => null); if (!h) break; titles.push(h); spots.push(await pg.evaluate(() => !document.querySelector('.rv-guide-spot')?.classList.contains('pc-nospot'))); await pg.keyboard.press('Enter'); await pg.waitForTimeout(250); }
    ok(titles.length === 14 && titles.includes('설정 찾기') && !titles.includes('그라데이션'), '사용법 14단계(그라데이션 → 설정 찾기)', titles.join('/'));
    ok(spots.every(Boolean), '모든 단계가 실제 단추를 짚음', titles.filter((_, i) => !spots[i]).join(','));
    ok(!er.length, '사용법 오류 없음', JSON.stringify(er)); await bb.close(); }
  // ── 7-2) 사용법 '▶ 해 보기': 실제 화면 동작, 넘기거나 닫으면 원래대로(문서 안 바뀜) ──
  { const bb = await chromium.launch(); const pg = await bb.newPage({ viewport: { width: 1366, height: 768 } }); const er = []; pg.on('pageerror', e => er.push(e.message));
    await pg.goto('file://' + file); await pg.waitForTimeout(3000); const proj0 = await pg.evaluate(() => JSON.stringify(Revival.getProject()));
    await pg.click('.rv-guide [data-guide=start]'); await pg.waitForTimeout(300); await pg.keyboard.press('Enter'); await pg.waitForTimeout(600);
    const spotOn = () => pg.evaluate(() => { const s = document.querySelector('.rv-guide-spot'), q = document.querySelector('#quickBar .quick-payload'); if (!s || s.classList.contains('pc-nospot') || !q) return false; const a = s.getBoundingClientRect(), b = q.getBoundingClientRect(); return a.left <= b.left + 1 && a.right >= b.right - 1 && a.top <= b.top + 1 && a.bottom >= b.bottom - 1; });
    ok(await pg.evaluate(() => Revival.getSelected().length === 1 && !document.getElementById('quickBar').hidden) && await spotOn(), '2 글씨: 글상자 하나 골라 간편편집바를 실제로 띄우고 짚음');
    await pg.click('.rv-guide [data-guide=try]'); await pg.waitForTimeout(600);
    ok(await pg.evaluate(() => document.getElementById('quickBar').classList.contains('rv-qb-expanded') && !!document.querySelector('#quickBar #fontFamily')?.getClientRects().length) && await spotOn(), "2 [▶ ⋯ 더보기] → 바가 실제로 펼쳐짐(글꼴 칸 보임)·하이라이트 따라감");
    ok(/간단히/.test(await pg.locator('.rv-guide .pc-guide-try').textContent()), '해 보기 단추 글자 = 간단히 보기');
    await pg.keyboard.press('Enter'); await pg.waitForTimeout(500);
    ok(await pg.evaluate(() => Revival.getSelected().length === 0 && document.getElementById('quickBar').hidden && localStorage.getItem('pc-qb-more') !== '1'), '다음 단계 → 고름·펼침 원래대로');
    await pg.click('.rv-guide [data-guide=try]'); await pg.waitForTimeout(1200);
    const fl = await pg.evaluate(() => ({ v: document.getElementById('pcFindInput').value, l: [...document.querySelectorAll('#pcFindList [data-pc-find]')].map(b => b.textContent.trim()).join('/') }));
    ok(fl.v === '투명' && /배경 투명도/.test(fl.l), "3 [▶ '투명' 쳐 보기] → 찾기 칸에 입력돼 결과 뜸", JSON.stringify(fl));
    for (let i = 0; i < 5; i++) { await pg.keyboard.press('Enter'); await pg.waitForTimeout(350); }
    ok(await pg.evaluate(() => document.getElementById('pcFindInput').value === '' && document.querySelector('.rv-guide-card h3').textContent === '배치 잠금'), '3 넘기면 찾기 칸 비움');
    ok(await pg.evaluate(() => { const id = Revival.getSelected()[0]; return !!id && Revival.getCurrentPage().objects.find(o => o.id === id)?.locked && document.querySelector('#quickBar [data-action=locked]')?.dataset.lockState === 'locked'; }), '8 배치 잠금: 잠긴 개체 골라 빨간 자물쇠 보여 줌');
    await pg.click('.rv-guide [data-guide=try]'); await pg.waitForTimeout(500);
    ok(await pg.evaluate(() => !!document.getElementById('pcLockPop') && !document.querySelector('.rv-guide-spot').classList.contains('pc-nospot')), '8 [▶ 한꺼번에 풀기 창] → 배치 잠금 창 실제로 열고 짚음');
    await pg.click('.rv-guide [data-guide=skip]'); await pg.waitForTimeout(400);
    ok(await pg.evaluate(() => !document.getElementById('pcLockPop') && Revival.getSelected().length === 0), '닫으면 창·고름 원래대로');
    ok(await pg.evaluate(() => JSON.stringify(Revival.getProject())) === proj0, '사용법 해 보기 뒤 문서 내용 그대로');
    ok(!er.length, '해 보기 오류 없음', JSON.stringify(er)); await bb.close(); }
  console.log(`== ${pass}/${pass + fail} 통과`); process.exit(fail ? 1 : 0);
})().catch(e => { console.log('FAIL 예외 ' + e.message); console.log(`== ${pass}/${pass + fail + 1} 통과`); process.exit(1); });
