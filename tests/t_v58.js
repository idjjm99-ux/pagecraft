// v12.58.0 시험(노드 Playwright): node tests/t_v58.js <PageCraft_v12.58.0_Lite.html>
// 사용법 그림 위 줄 = 실제 단추 복사(모양 그대로), 제목 옆 위치 지도. 움직임·되풀이·동작 줄이기·낮은 화면은 t_v57이 계속 검사
const { chromium } = require('playwright'); const path = require('path');
let pass = 0, fail = 0;
const ok = (c, m, x = '') => { c ? pass++ : fail++; console.log((c ? 'PASS ' : 'FAIL ') + m + ' ' + (x || '')); };
const file = path.resolve(process.argv[2]);
const pcVer = async (p, file) => { const bv = await p.evaluate(() => Revival.buildVersion()), v = (path.basename(file).match(/v(\d+\.\d+\.\d+)/) || [])[1] || (bv.match(/v(\d+\.\d+\.\d+)/) || [])[1], sig = await p.locator('#rv-app-signature').textContent(); return { v, bv, sig, okV: bv.startsWith('PageCraft v' + v), okSig: sig.includes('v' + v) }; };
async function guidePage(vp, opt = {}) {
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: vp, ...opt }); const p = await ctx.newPage(); p.errs = []; p.on('pageerror', e => p.errs.push(e.message));
  await p.goto('file://' + file); await p.waitForTimeout(3000); return { b, p };
}
const until = async (p, fn, arg, ms = 9000) => { const t = Date.now(); while (Date.now() - t < ms) { if (await p.evaluate(fn, arg).catch(() => false)) return true; await p.waitForTimeout(120); } return false; };
const KEYS = ['addPage', 'text', 'find', 'shape', 'bg', 'theme', 'swap', 'lock', 'table', 'media', 'trans', 'undo', 'save', 'present'];
const geo = p => p.evaluate(() => { const c = document.querySelector('.rv-guide-card').getBoundingClientRect(), s = document.querySelector('.rv-guide-spot'), r = s.getBoundingClientRect(), a = document.querySelector('.rv-guide-card .pc-ga');
  return { t: document.querySelector('.rv-guide-card h3')?.textContent, ga: a?.dataset.ga || '', w: Math.round(c.width), inView: c.top >= 0 && c.bottom <= innerHeight && c.left >= 0 && c.right <= innerWidth,
    cover: !s.classList.contains('pc-nospot') && r.right > c.left && r.left < c.right && r.bottom > c.top && r.top < c.bottom }; });

(async () => {
  { const { b, p } = await guidePage({ width: 1500, height: 950 });
    { const r = await pcVer(p, file); ok(r.okV, '버전 = 파일 이름 v' + r.v, r.bv); ok(r.okSig, '서명 버전', r.sig); }
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await b.close(); }
  // ── 1) 실제 단추 복사 · 위치 지도 (1500×950) ──
  { const { b, p } = await guidePage({ width: 1500, height: 950 });
    await p.click('.rv-guide [data-guide=start]'); const R = [];
    const REAL = { addPage: ['양식 변경', '페이지 추가'], shape: ['도형'], table: ['그래프', '표'], media: ['미디어', '영상 확인'], undo: ['실행 취소', '다시 실행'], save: ['저장'], present: ['발표'], swap: ['페이지 설정'], trans: ['페이지 설정'], bg: ['페이지 배경'], lock: ['배치 잠금'] };
    for (let i = 0; i < 14; i++) { await p.waitForTimeout(450);
      R.push(await p.evaluate(REAL => { const a = document.querySelector('.rv-guide-card .pc-ga'), k = a.dataset.ga, st = a.querySelector('.pga-strip'), m = document.querySelector('.rv-guide-card .pc-guide-map');
        const txt = st ? st.textContent.replace(/\s+/g, ' ') : '', want = REAL[k] || [];
        const hit = m?.querySelector('.pc-map-hit')?.getBoundingClientRect(), dot = m?.querySelector('b')?.getBoundingClientRect(), mr = m?.getBoundingClientRect(), sp = document.querySelector('.rv-guide-spot').getBoundingClientRect();
        const cx = dot && (dot.left + dot.width / 2 - mr.left - 1) / 72 * innerWidth, cy = dot && (dot.top + dot.height / 2 - mr.top - 1) / 72 * innerWidth;
        return { k, strip: !!st, n: st ? st.querySelectorAll('.pga-rw').length : 0, names: want.every(w => txt.includes(w)), txt: txt.slice(0, 40),
          noId: !a.querySelector('[id],[data-action],[class*=tool-btn]'), fbGone: !st || !a.querySelector('.pga-fb'), crop: !!a.querySelector('.pga-crop') === (!!st && !!a.querySelector('.pga-bar')),
          fit: !st || st.getBoundingClientRect().width <= a.getBoundingClientRect().width + 1,
          map: !!hit && !!dot && Math.abs(cx - (sp.left + sp.right) / 2) < 30 && Math.abs(cy - (sp.top + sp.bottom) / 2) < 30 }; }, REAL));
      await p.keyboard.press('Enter'); }
    const bad = f => R.filter(f).map(x => x.k + ' ' + JSON.stringify(x)).join(' | ');
    ok(R.every(x => x.strip && x.n >= 1), '14단계 모두 위 줄에 실제 단추 복사', bad(x => !x.strip));
    ok(R.every(x => x.names), '복사한 단추 이름 = 실제 이름(페이지 추가·도형·표·미디어·실행 취소·저장·발표·페이지 설정 등)', bad(x => !x.names));
    ok(R.every(x => x.noId), '복사본엔 아이디·data-action·원래 class 없음(찾기·단축키·이벤트와 안 섞임)', bad(x => !x.noId));
    ok(R.every(x => x.fbGone && x.crop), '실제 단추가 있으면 가짜 도구줄·대체 그림 뺌', bad(x => !x.fbGone || !x.crop));
    ok(R.every(x => x.fit), '실제 단추 줄이 그림 폭 안(넓으면 줄여 넣음)', bad(x => !x.fit));
    ok(R.every(x => x.map), '위치 지도: 주황 점이 실제로 짚은 자리(±30px)', bad(x => !x.map));
    ok(await p.evaluate(() => document.querySelectorAll('[data-action=present]').length === 1 && document.querySelectorAll('#pcFindInput').length === 1), '실제 단추는 하나씩 그대로');
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await b.close(); }

  // ── 2) 낮은 화면(1093×491): 실제 단추가 작아도(도구줄 한 줄 모양) 복사·지도 그대로, 카드 화면 안 ──
  { const { b, p } = await guidePage({ width: 1093, height: 491 }); await p.click('.rv-guide [data-guide=start]'); const bad = [];
    for (let i = 0; i < 14; i++) { await p.waitForTimeout(450);
      const g = await p.evaluate(() => { const c = document.querySelector('.rv-guide-card').getBoundingClientRect(), a = document.querySelector('.rv-guide-card .pc-ga');
        return { k: a.dataset.ga, strip: !!a.querySelector('.pga-strip .pga-rw'), map: !!document.querySelector('.rv-guide-card .pc-guide-map b'), inView: c.top >= 0 && c.bottom <= innerHeight }; });
      if (!g.strip || !g.map || !g.inView) bad.push(JSON.stringify(g)); await p.keyboard.press('Enter'); }
    ok(!bad.length, '1093×491: 14단계 실제 단추·위치 지도·카드 화면 안', bad.join(' '));
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await b.close(); }
  console.log(`== ${pass}/${pass + fail} 통과`); process.exit(fail ? 1 : 0);
})().catch(e => { console.log('FAIL 예외 ' + e.message); console.log(`== ${pass}/${pass + fail + 1} 통과`); process.exit(1); });
