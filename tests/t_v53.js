// v12.53.0 시험(노드 Playwright): node tests/t_v53.js <PageCraft_v12.53.0_Lite.html>
// 길잡이 안내 주황: 열기 단추·안내 줄·가야 할 탭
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
  // ── 1) 길잡이 주황 ──
  const rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
  const lum = c => { const a = c.map(v => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }); return .2126 * a[0] + .7152 * a[1] + .0722 * a[2]; };
  const cr = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); };
  const parse = s => (s.match(/\d+(\.\d+)?/g) || []).slice(0, 3).map(Number);
  const isOrange = c => c[0] > 180 && c[1] > 60 && c[1] < 200 && c[2] < 120;       // 주황 계열(빨강↑ 초록 중간 파랑↓)
  const isBlue = c => c[2] > 150 && c[0] < 120;
  const info = () => p.evaluate(() => { const bar = document.getElementById('pcCueBar'); if (!bar) return null; const btn = bar.querySelector('button'), cue = document.querySelector('.pc-cue'), sel = document.querySelector('#inspectorTabs [aria-selected="true"]');
    const cs = e => e ? getComputedStyle(e) : null; return { bar: cs(bar).backgroundColor, barBorder: cs(bar).borderTopColor, barColor: cs(bar).color, btn: cs(btn).backgroundColor, btnColor: cs(btn).color, btnText: btn.textContent,
      cueTab: cue ? cue.dataset.inspectorTab || cue.tagName : null, cueShadow: cs(cue)?.boxShadow || '', cueBg: cs(cue)?.backgroundColor, selTab: sel?.dataset.inspectorTab, selBg: sel ? getComputedStyle(sel, '::after').borderTopColor : '' }; });
  const r0 = await p.evaluate(() => { const pr = Revival.getProject(), i = pr.pages.findIndex(x => x.toc), o = pr.pages[i].objects.find(x => x.role === 'toc-entry'); return { id: o.id, pid: pr.pages[i].id }; });
  await p.evaluate(r => Revival.go(r.pid), r0); await p.waitForTimeout(600);
  await p.locator(`#stageHost [data-object-id="${r0.id}"]`).click({ force: true }); await p.waitForTimeout(3600); // 깜빡임 2번 끝난 뒤
  let c = await info();
  ok(c, '목차 항목 고름 → 안내 줄 뜸');
  ok(c && isOrange(parse(c.btn)), '[열기] 단추 = 주황', c && c.btn);
  ok(c && cr(parse(c.btn), parse(c.btnColor)) >= 4.5, '단추 흰 글씨 대비 4.5 이상', c && cr(parse(c.btn), parse(c.btnColor)).toFixed(2));
  ok(c && isOrange(parse(c.barBorder)) && parse(c.bar)[0] > 250 && parse(c.bar)[2] < 245, '안내 줄 = 연한 주황 바탕·주황 테두리', c && c.bar + ' / ' + c.barBorder);
  ok(c && cr(parse(c.bar), parse(c.barColor)) >= 7, '안내 줄 글씨 대비 7 이상', c && cr(parse(c.bar), parse(c.barColor)).toFixed(2));
  ok(c && c.cueTab === 'page' && /249, 115, 22/.test(c.cueShadow) && !/37, 99, 235/.test(c.cueShadow), '가야 할 탭(페이지 설정) 테두리 = 주황, 파랑 없음', c && c.cueTab + ' ' + c.cueShadow);
  ok(c && c.selTab === 'object' && isBlue(parse(c.selBg)), '지금 고른 탭(선택 개체)은 파랑 그대로', c && c.selBg);
  ok(c && /열기/.test(c.btnText), '단추 문구 그대로(열기 →)', c && c.btnText);
  // 누르면 페이지 설정 탭 + 목차 칸 열림, 안내 줄 사라짐(동작 그대로)
  await p.locator('#pcCueBar button').click(); await p.waitForTimeout(700);
  const after = await p.evaluate(() => ({ tab: document.querySelector('#inspectorTabs [aria-selected="true"]')?.dataset.inspectorTab, open: !!document.querySelector('#inspector details[data-accordion="toc"]')?.open, bar: !!document.getElementById('pcCueBar'), cue: document.querySelectorAll('.pc-cue').length }));
  ok(after.tab === 'page' && after.open && !after.bar && !after.cue, '[열기] → 페이지 설정 탭·목차 칸 열림·안내 줄·주황 테두리 사라짐', JSON.stringify(after));
  // 접힌 칸(같은 탭) 안내도 주황: 그래프 고르고 그래프 칸 접기
  const ch = await p.evaluate(() => { const pr = Revival.getProject(); for (const pg of pr.pages) { const o = pg.objects.find(x => x.kind === 'chart'); if (o) return { id: o.id, pid: pg.id }; } return null; });
  if (ch) {
    await p.evaluate(r => Revival.go(r.pid), ch); await p.waitForTimeout(600);
    await p.locator(`#stageHost [data-object-id="${ch.id}"]`).click({ force: true }); await p.waitForTimeout(600);
    await p.locator('[data-inspector-tab="object"]').click(); await p.waitForTimeout(500);
    await p.evaluate(() => { const d = document.querySelector('#inspector details[data-accordion="chart"]'); if (d && d.open) d.querySelector('summary').click(); }); await p.waitForTimeout(3600);
    c = await info();
    ok(c && c.cueTab === 'SUMMARY' && /249, 115, 22/.test(c.cueShadow) && isOrange(parse(c.btn)) && /펼치기/.test(c.btnText), '접힌 그래프 칸: 제목 줄 주황 테두리 + [펼치기] 주황', c && JSON.stringify([c.cueTab, c.btnText, c.btn]));
  } else ok(false, '그래프 있는 페이지 없음');
  await p.screenshot({ path: path.join(path.dirname(file), 't_v53_cue.png'), clip: { x: 1100, y: 0, width: 400, height: 400 } }).catch(() => {});
  ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs));
  await b.close();
  console.log(`== ${pass}/${pass + fail} 통과`); process.exit(fail ? 1 : 0);
})().catch(e => { console.log('FAIL 예외 ' + e.message); console.log(`== ${pass}/${pass + fail + 1} 통과`); process.exit(1); });
