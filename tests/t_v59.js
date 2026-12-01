// v12.59.0 시험(노드 Playwright): node tests/t_v59.js <PageCraft_v12.59.0_Lite.html>
// 사용법 그림: 장면 안 글자(패널 행·목록 행)가 박스 안, 위 줄 실제 단추 모양은 v12.58 그대로
const { chromium } = require('playwright'); const path = require('path');
let pass = 0, fail = 0;
const ok = (c, m, x = '') => { c ? pass++ : fail++; console.log((c ? 'PASS ' : 'FAIL ') + m + ' ' + (x || '')); };
const file = path.resolve(process.argv[2]);
const pcVer = async (p, file) => { const bv = await p.evaluate(() => Revival.buildVersion()), v = (path.basename(file).match(/v(\d+\.\d+\.\d+)/) || [])[1] || (bv.match(/v(\d+\.\d+\.\d+)/) || [])[1], sig = await p.locator('#rv-app-signature').textContent(); return { v, bv, sig, okV: bv.startsWith('PageCraft v' + v), okSig: sig.includes('v' + v) }; };
async function guidePage(vp) {
  const b = await chromium.launch(); const p = await (await b.newContext({ viewport: vp })).newPage(); p.errs = []; p.on('pageerror', e => p.errs.push(e.message));
  await p.goto('file://' + file); await p.waitForTimeout(3000); return { b, p };
}
// 장면 요소(left/top 지정) 전부 absolute, 글자 행은 감싼 박스 안
const scan = p => p.evaluate(() => { const a = document.querySelector('.rv-guide-card .pc-ga'), k = a.dataset.ga;
  const notAbs = [...a.querySelectorAll('.pga-view [style*="left:"]')].filter(e => getComputedStyle(e).position !== 'absolute').map(e => e.className);
  const out = [...a.querySelectorAll('.pga-view .pga-rw, .pga-view .pga-row')].filter(e => { const s = e.getBoundingClientRect(), q = e.parentElement.getBoundingClientRect();
    return s.left < q.left - .5 || s.right > q.right + .5 || s.top < q.top - .5 || s.bottom > q.bottom + .5; }).map(e => e.textContent.trim().slice(0, 10));
  const st = [...a.querySelectorAll('.pga-strip .pga-rw')].map(e => getComputedStyle(e).position);
  const row = a.querySelector('.pga-strip > .pga-row'), gap = row ? getComputedStyle(row).gap : '';
  return { k, notAbs, out, stripOk: st.length > 0 && st.every(x => x === 'relative') && gap === '3px' }; });

(async () => {
  { const { b, p } = await guidePage({ width: 1500, height: 950 });
    { const r = await pcVer(p, file); ok(r.okV, '버전 = 파일 이름 v' + r.v, r.bv); ok(r.okSig, '서명 버전', r.sig); }
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await b.close(); }
  for (const vp of [{ width: 1500, height: 950 }, { width: 1093, height: 491 }]) {
    const { b, p } = await guidePage(vp); await p.click('.rv-guide [data-guide=start]'); const R = []; let tbl = null;
    for (let i = 0; i < 14; i++) { await p.waitForTimeout(450); const r = await scan(p); R.push(r);
      if (r.k === 'table') { await p.waitForTimeout(5200); tbl = await scan(p); } // 끝 장면(칸 4)까지 돌린 뒤
      await p.keyboard.press('Enter'); }
    const bad = f => R.filter(f).map(x => x.k + ' ' + JSON.stringify(x)).join(' | '), tag = vp.width + '×' + vp.height;
    ok(R.every(x => !x.notAbs.length), tag + ': 14장면 그림 요소 모두 제자리(absolute)', bad(x => x.notAbs.length));
    ok(R.every(x => !x.out.length), tag + ': 패널·목록 글자 박스 안', bad(x => x.out.length));
    ok(tbl && !tbl.out.length && !tbl.notAbs.length, tag + ': 표·그래프 끝 장면 "칸 4 ＋" 박스 안', JSON.stringify(tbl));
    ok(R.every(x => x.stripOk), tag + ': 위 줄 실제 단추 모양 그대로(relative·간격 3px = v12.58)', bad(x => !x.stripOk));
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await b.close(); }
  console.log(`== ${pass}/${pass + fail} 통과`); process.exit(fail ? 1 : 0);
})().catch(e => { console.log('FAIL 예외 ' + e.message); console.log(`== ${pass}/${pass + fail + 1} 통과`); process.exit(1); });
