// v12.54.0 시험(노드 Playwright): node tests/t_v54.js <PageCraft_v12.54.0_Lite.html>
// 안내 한 곳으로
const { chromium } = require('playwright'); const path = require('path');
let pass = 0, fail = 0;
const ok = (c, m, x = '') => { c ? pass++ : fail++; console.log((c ? 'PASS ' : 'FAIL ') + m + ' ' + (x || '')); };
const file = path.resolve(process.argv[2]);
async function open(f, vp = { width: 1500, height: 950 }) {
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: vp, acceptDownloads: true });
  await ctx.grantPermissions(['clipboard-read', 'clipboard-write']);
  const p = await ctx.newPage(); p.errs = []; p.on('pageerror', e => p.errs.push(e.message)); p.dialogs = []; p.on('dialog', d => { p.dialogs.push(d.message()); d.accept(); });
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
  const fs = require('fs'), src = fs.readFileSync(file, 'utf8');
  const toast = () => p.evaluate(() => { const t = document.getElementById('pcToast'); return t ? { on: t.classList.contains('is-in'), text: t.querySelector('.pc-toast-tx').textContent, kind: t.dataset.kind, stay: !!t.dataset.stay, acts: [...t.querySelectorAll('.pc-toast-act button')].map(b => b.textContent), ws: getComputedStyle(t).whiteSpace, h: t.getBoundingClientRect().height } : null; });
  const save = () => p.textContent('#saveStatus');
  // ── 1) 알림 = 토스트만, 머리줄 칸 = 저장 상태만 ──
  const s0 = await save();
  await p.locator('#stageHost .rv-object').nth(2).click(); await p.waitForTimeout(400);
  await p.keyboard.press('Control+c'); await p.waitForTimeout(500);
  let t = await toast();
  ok(t && t.on && /복사됨/.test(t.text), '알림 → 토스트', t && t.text);
  ok(!/복사됨/.test(await save()) && (await save()) === s0, '알림이 머리줄 칸을 안 바꿈', await save());
  await p.evaluate(() => { const ob = Revival.getProject().pages[0].objects; }); // noop
  await p.keyboard.press('Control+v'); await p.waitForTimeout(900);
  ok(/자동 임시저장됨/.test(await save()), '자동 임시저장 → 머리줄 칸', await save());
  t = await toast(); ok(t && !/자동 임시저장/.test(t.text), '자동 임시저장은 토스트 아님', t && t.text);
  await p.keyboard.press('Control+z'); await p.waitForTimeout(500);
  // ── 2) 막는 창 없음: 잘못된 자료 불러오기 → 머무는 경고 토스트 ──
  const bad = path.join(require('os').tmpdir(), 'pc_v54_bad.json'); fs.writeFileSync(bad, '{나쁜 자료');
  const d0 = p.dialogs.length;
  await p.setInputFiles('#jsonInput', bad); await p.waitForTimeout(800);
  t = await toast();
  ok(p.dialogs.length === d0, '오류에 막는 창 안 뜸', JSON.stringify(p.dialogs.slice(d0)));
  ok(t && t.on && /자료를 불러올 수 없습니다/.test(t.text) && t.kind === 'warn' && t.stay && t.acts.join() === '확인', '오류 → 경고 토스트 + [확인]', t && JSON.stringify([t.text, t.kind, t.stay, t.acts]));
  await p.waitForTimeout(7200); t = await toast(); ok(t && t.on, '7초 지나도 오류 남아 있음');
  await p.keyboard.press('ArrowRight'); await p.waitForTimeout(300);
  t = await toast(); ok(t && t.on && /자료를 불러올 수 없습니다/.test(t.text), '머무는 동안 다른 알림이 안 덮음', t && t.text);
  await p.click('#pcToast .pc-toast-act button'); await p.waitForTimeout(300);
  t = await toast(); ok(t && !t.on && !t.stay, '[확인] → 닫힘');
  await p.evaluate(() => pcAlert('첫째 줄\n둘째 줄\n셋째 줄')); await p.waitForTimeout(300);
  t = await toast(); ok(t && t.on && t.ws === 'pre-line' && t.h > 70, '여러 줄 글 줄바꿈', t && JSON.stringify([t.ws, t.h]));
  await p.keyboard.press('Escape'); await p.waitForTimeout(300); t = await toast(); ok(t && !t.on, 'Esc → 닫힘');
  await p.evaluate(() => pcAlert('잠깐 경고', { sticky: false })); await p.waitForTimeout(300);
  t = await toast(); ok(t && t.on && t.kind === 'warn' && !t.stay && !t.acts.length, '단순 안내 = 잠깐 경고(단추 없음)', t && JSON.stringify(t));
  await p.evaluate(() => pcAlert('바깥 클릭 시험')); await p.waitForTimeout(200);
  await p.mouse.click(700, 120); await p.waitForTimeout(300); t = await toast(); ok(t && !t.on, '바깥 클릭 → 닫힘');
  {
    const left = src.replace(/\(window\.pcAlert\|\|alert\)\(/g, '').replace('{alert(text);return;}', '');
    const raw = (left.match(/[^\w.]alert\(/g) || []).length;
    ok(raw === 0, '코드에 막는 alert 없음(발표 중 대체만)', raw);
    ok((src.match(/\(window\.pcAlert\|\|alert\)\(/g) || []).length === 17, 'alert 17곳 → pcAlert', (src.match(/\(window\.pcAlert\|\|alert\)\(/g) || []).length);
    ok(!/status\('PPT 저장 실패/.test(src), 'PPT 실패 두 번 표시 없앰');
  }
  // ── 3) 상시 설명 줄임 ──
  ok((await p.textContent('#selectedStatus')) === '', '선택 없음 = 빈칸');
  await p.locator('#stageHost .rv-object').nth(2).click(); await p.waitForTimeout(300);
  {
    const r = await p.evaluate(() => ({ line: document.querySelector('.status-line').innerText, foot: !!document.querySelector('.left-pane .pane-foot'), head: document.querySelector('.right-pane .pane-head').innerText.trim(), sel: document.getElementById('selectedStatus').textContent }));
    ok(!/기본 양식은|방향키/.test(r.line), '바닥 줄 조작 설명 없음', r.line);
    ok(!r.foot, '페이지 목록 아래 설명 없음');
    ok(r.head === '상세 설정', '상세 설정 머리 설명 없음', r.head);
    ok(/^1개 선택 · (배치 잠금|이동 가능)$/.test(r.sel), '선택 표시 짧게', r.sel);
    await p.keyboard.press('Escape'); await p.mouse.click(700, 905); await p.waitForTimeout(300);
  }
  await p.locator('#stageHost .rv-object').nth(2).click(); await p.waitForTimeout(300);
  await p.locator('[data-inspector-tab="object"]').click(); await p.waitForTimeout(500);
  {
    const r = await p.evaluate(() => { const l = document.querySelector('.rv-snap-toggle'), rot = document.querySelector('.pc-rot-field'); return { snap: l?.innerText.trim(), snapT: l?.title || l?.dataset.pcTipTitle || '', rotTip: !!document.querySelector('.pc-rot-tip'), rotT: rot ? (rot.title || rot.dataset.pcTipTitle || '') : null }; });
    ok(r.snap === '정렬 안내선' && /Alt/.test(r.snapT), '정렬 안내선 글 짧게·자세히는 title', JSON.stringify(r));
    ok(!r.rotTip && (r.rotT === null || /손잡이/.test(r.rotT)), '회전 설명 문단 → title', JSON.stringify(r));
  }
  // ── 4) 상세 설정 탭: :has() 없이도 파란 바탕이 고른 탭 따라감 ──
  {
    const removed = await p.evaluate(() => { let n = 0; for (const s of document.styleSheets) { let r; try { r = s.cssRules; } catch (e) { continue; } for (let i = r.length - 1; i >= 0; i--) if (r[i].cssText.includes(':has(')) { s.deleteRule(i); n++; } } return n; });
    const pill = () => p.evaluate(() => { const n = document.getElementById('inspectorTabs'), pb = getComputedStyle(n, '::before'), nr = n.getBoundingClientRect(), sel = n.querySelector('[aria-selected=true]').getBoundingClientRect(), m = new DOMMatrix(pb.transform); return Math.abs(nr.left + parseFloat(pb.left) + m.m41 - sel.left) < 2 && pb.opacity === '1'; });
    let good = true;
    for (const k of ['object', 'layers', 'page', 'layers', 'object']) { await p.locator(`#inspectorTabs [data-inspector-tab="${k}"]`).click(); await p.waitForTimeout(400); good = good && await pill(); }
    ok(good && removed > 0, ':has 없이 탭 바탕 = 고른 탭(5번 오감)', 'removed ' + removed);
  }
  // ── 5) 발표 중 오류 → 예전 창(놓치지 않게) ──
  await p.evaluate(() => document.getElementById('presentation').hidden = false); const d1 = p.dialogs.length;
  await p.evaluate(() => pcAlert('발표 중 오류')); await p.waitForTimeout(300);
  ok(p.dialogs.length === d1 + 1 && p.dialogs[d1] === '발표 중 오류', '발표 화면 중 = 예전 창');
  await p.evaluate(() => document.getElementById('presentation').hidden = true);
  ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs));
  await b.close();
  console.log(`== ${pass}/${pass + fail} 통과`); process.exit(fail ? 1 : 0);
})().catch(e => { console.log('FAIL 예외 ' + e.message); console.log(`== ${pass}/${pass + fail + 1} 통과`); process.exit(1); });
