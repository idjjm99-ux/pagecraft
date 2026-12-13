// v12.69.0 시험(노드 Playwright): node tests/t_v69.js <PageCraft_v12.69.0_Lite.html>
// 사용법 안내: 굵게 실제 적용·회전 손잡이 아래·실제 예시 양식·마우스 동선 단축·엑셀 설명 자리·영상 재생 애니메이션
const { chromium } = require('playwright'); const path = require('path');
let pass = 0, fail = 0;
const ok = (c, m, x = '') => { c ? pass++ : fail++; console.log((c ? 'PASS ' : 'FAIL ') + m + ' ' + (x || '')); };
const file = path.resolve(process.argv[2]);
const pcVer = async (p, file) => { const bv = await p.evaluate(() => Revival.buildVersion()), v = (path.basename(file).match(/v(\d+\.\d+\.\d+)/) || [])[1] || (bv.match(/v(\d+\.\d+\.\d+)/) || [])[1], sig = await p.locator('#rv-app-signature').textContent(); return { v, bv, sig, okV: bv.startsWith('PageCraft v' + v), okSig: sig.includes('v' + v) }; };
async function guidePage(vp, opt = {}) {
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: vp, ...opt }); const p = await ctx.newPage(); p.errs = []; p.on('pageerror', e => p.errs.push(e.message));
  await p.goto('file://' + file); await p.waitForTimeout(3000); return { b, p };
}
const until = async (p, fn, arg, ms = 9000) => { const t = Date.now(); while (Date.now() - t < ms) { if (await p.evaluate(fn, arg).catch(() => false)) return true; await p.waitForTimeout(80); } return false; };
// n단계로(0부터): 질문 카드 [사용법 볼게요] → Enter n번
const goStep = async (p, n) => { await p.click('.rv-guide [data-guide=start]'); for (let i = 0; i < n; i++) { await p.keyboard.press('Enter'); await p.waitForTimeout(60); } };
// 마우스 자리(그림 칸 좌표) · 요소 가운데(엔진 to()와 같은 셈: 가로 가운데·세로 60%)
const CUR = () => { const a = document.querySelector('.rv-guide-card .pc-ga'), c = a?.querySelector('.pga-cur'); const m = /translate\(([-\d.]+)px, ([-\d.]+)px\)/.exec(c?.style.transform || ''); return m ? [+m[1], +m[2]] : null; };
const KEYS = ['addPage', 'text', 'find', 'shape', 'bg', 'theme', 'swap', 'lock', 'table', 'media', 'trans', 'undo', 'save', 'present'];

(async () => {
  // ── 0) 버전 ──
  { const { b, p } = await guidePage({ width: 1500, height: 950 });
    const r = await pcVer(p, file); ok(r.okV, '버전 = 파일 이름 v' + r.v, r.bv); ok(r.okSig, '서명 버전', r.sig);
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await b.close(); }

  // ── 1) 굵게: 예시 글자가 실제로 굵어짐(내장 글꼴 400 → 700, 글자 폭도 바뀜) ──
  { const { b, p } = await guidePage({ width: 1500, height: 950 }); await goStep(p, 1);
    await p.waitForTimeout(150);
    const s0 = await p.evaluate(() => { const t = document.querySelector('.pc-ga .pga-tx');
      return { sel: t.classList.contains('sel'), w: getComputedStyle(t).fontWeight, bold: t.classList.contains('bold') }; });
    ok(s0.sel && !s0.bold && s0.w === '400', '글씨: 처음부터 글상자 고른 상태 · 기본 굵기 400', JSON.stringify(s0));
    ok(await until(p, () => document.querySelector('.pc-ga .pga-tx')?.classList.contains('bold')), '글씨: [굵게] 누르면 굵게 표시');
    await p.waitForTimeout(400);
    const s1 = await p.evaluate(() => getComputedStyle(document.querySelector('.pc-ga .pga-tx')).fontWeight);
    ok(s1 === '700', '글씨: 굵게 = 700', s1);
    // 같은 글꼴 묶음으로 글자를 그려 잉크 양 비교: 옛 600·900은 같은 굵은 글꼴(차이 0), 새 400·700은 실제로 다름
    const ink = await p.evaluate(() => { const ff = getComputedStyle(document.querySelector('.pc-ga .pga-tx')).fontFamily, cv = document.createElement('canvas'); cv.width = 220; cv.height = 40; const x = cv.getContext('2d');
      const n = w => { x.clearRect(0, 0, 220, 40); x.font = `${w} 24px ${ff}`; x.fillStyle = '#000'; x.fillText('안녕하세요', 4, 30); let s = 0; const d = x.getImageData(0, 0, 220, 40).data; for (let i = 3; i < d.length; i += 4) s += d[i]; return s; };
      return { w400: n(400), w600: n(600), w700: n(700), w900: n(900) }; });
    ok(ink.w600 === ink.w900, '글씨: 원인 확인 — 옛 600·900은 똑같이 그려짐', JSON.stringify(ink));
    ok(ink.w700 > ink.w400 * 1.15, '글씨: 새 400·700은 굵기 차이 뚜렷(잉크 15% 이상)', (ink.w700 / ink.w400).toFixed(2) + '배');
    const ff = await p.evaluate(() => document.fonts.check('700 15px Pretendard') && document.fonts.check('400 15px Pretendard'));
    ok(ff, '글씨: 내장 글꼴 Pretendard 400·700 둘 다 있음');
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await b.close(); }

  // ── 2) 회전 손잡이: 실제 앱처럼 아래 + 이음줄, 설명도 '아래', 돌린 도형이 장 안 ──
  { const { b, p } = await guidePage({ width: 1500, height: 950 }); await goStep(p, 3);
    ok(/아래 동그란 손잡이/.test(await p.locator('.rv-guide-card p').first().textContent()) && !/위 동그란/.test(await p.locator('.rv-guide-card').textContent()), '도형: 설명 = 아래 동그란 손잡이');
    ok(await until(p, () => document.querySelector('.pc-ga .pga-sh')?.classList.contains('on')), '도형: 도형 나타남');
    const g = await p.evaluate(() => { const sh = document.querySelector('.pc-ga .pga-sh').getBoundingClientRect(), hd = document.querySelector('.pc-ga .pga-hd.hd2').getBoundingClientRect(), af = getComputedStyle(document.querySelector('.pc-ga .pga-hd.hd2'), '::after');
      return { below: hd.top > sh.bottom, cx: Math.abs((hd.left + hd.right) / 2 - (sh.left + sh.right) / 2), stem: af.content !== 'none' && parseFloat(af.height) >= 8 }; });
    ok(g.below && g.cx < 2 && g.stem, '도형: 회전 손잡이 = 도형 아래 가운데 + 이음줄(실제 pc-rot-below 모양)', JSON.stringify(g));
    ok(await until(p, () => document.querySelector('.pc-ga .pga-sh')?.classList.contains('rot') && /left: 84px/.test(document.querySelector('.pc-ga .pga-sh').getAttribute('style'))), '도형: 옮기고·키우고·돌림');
    await p.waitForTimeout(800);
    const e = await p.evaluate(() => { const sl = document.querySelector('.pc-ga .pga-sh').closest('.pga-sl').getBoundingClientRect(), sh = document.querySelector('.pc-ga .pga-sh').getBoundingClientRect(), hd = document.querySelector('.pc-ga .pga-hd.hd2').getBoundingClientRect(), c = document.querySelector('.pc-ga .pga-cur').getBoundingClientRect(), a = document.querySelector('.pc-ga');
      const k = a.offsetWidth / a.getBoundingClientRect().width; return { inSlide: sh.top >= sl.top + 1 && sh.bottom <= sl.bottom && sh.right <= sl.right && hd.bottom <= sl.bottom, gap: Math.round(Math.hypot((hd.left + hd.right) / 2 - (c.left + 3), (hd.top + hd.bottom) / 2 - (c.top + 2)) * k) }; });
    ok(e.inSlide, '도형: 돌린 도형·손잡이 모두 장 안(안 잘림)', JSON.stringify(e));
    ok(e.gap <= 6, '도형: 돌린 뒤 마우스 끝 = 손잡이 자리(손잡이를 끌어 돌림)', e.gap + 'px');
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await b.close(); }

  // ── 3) 양식: 가상 상자 대신 아래 실제 예시 양식 · 분류 이름 ──
  { const { b, p } = await guidePage({ width: 1500, height: 950 }); await goStep(p, 0);
    await p.waitForTimeout(250);
    const t = await p.evaluate(() => { const a = document.querySelector('.rv-guide-card .pc-ga'), T = [...document.querySelectorAll('.rv-guide-card .pc-guide-tpl-art>.rv-stage')].map(s => s.textContent);
      const art = s => a.querySelector(s + ' > .pga-art > .rv-stage')?.textContent ?? null, cur = document.querySelector('.page-row.active .thumb-stage')?.textContent;
      const tile = a.querySelector('.t1'), st = a.querySelector('.t1 .pga-art>.rv-stage').getBoundingClientRect();
      return { n: T.length, t: [art('.t1') === T[0], art('.t2') === T[1], art('.t3') === T[2]], nw: art('.pga-new') === T[1], mv: art('.pga-mv') === T[1], cp: art('.pga-cp') === cur && art('.pga-main') === cur && !!cur,
        fit: Math.abs(st.width - tile.clientWidth) < 2, noId: !a.querySelector('[id],[data-action],[data-object-id],[contenteditable]'),
        notAbs: [...a.querySelectorAll('.pga-view [style*="left:"]')].filter(e => getComputedStyle(e).position !== 'absolute').length,
        cats: [...document.querySelectorAll('.rv-guide-card .pc-guide-tpl-cat')].map(e => e.textContent), more: document.querySelector('.rv-guide-card .pc-guide-tpl-more')?.textContent || '' }; });
    ok(t.n === 6 && t.t.every(Boolean), '양식: 고르기 창 3칸 = 카드 아래 예시 1~3번째와 같은 그림', JSON.stringify(t.t));
    ok(t.nw && t.mv, '양식: 고른 2번째 양식이 새 장·큰 화면에 그대로');
    ok(t.cp, '양식: 지금 장 = 페이지 목록 실제 썸네일');
    ok(t.fit, '양식: 그림 크기 = 칸 크기(축소 비율 맞음)');
    ok(t.noId && t.notAbs === 0, '양식: 복제 그림에 아이디·data-action 없음 · 장면 요소 제자리(t_v58·t_v59 규칙)', JSON.stringify({ noId: t.noId, notAbs: t.notAbs }));
    ok(t.cats.length === 6 && t.cats.every(c => c && !/종$/.test(c)) && t.cats.join() === '시작,목차,설명,비교,흐름,정리', '양식: 아래 예시마다 분류 이름(용도별 대표 한 장)', t.cats.join());
    ok(/그 밖의 분류: .*미디어.*그래프/.test(t.more) && /외 \d+종/.test(t.more), '양식: 끝 줄 = 그 밖의 분류 · 외 N종', t.more);
    ok(await until(p, () => document.querySelector('.pc-ga .pga-pop')?.classList.contains('on')), '양식: [페이지 추가] → 고르기 창');
    ok(await until(p, () => document.querySelector('.pc-ga .pga-mv')?.classList.contains('on') && document.querySelector('.pc-ga .pga-new')?.classList.contains('on')), '양식: 고른 양식으로 새 장 추가됨');
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await b.close(); }

  // ── 4) 마우스 동선: 첫 목표 옆에서 전환 없이 시작 · 거리 비례 시간 · 글씨 장면 군더더기 길 없음 ──
  { const { b, p } = await guidePage({ width: 1500, height: 950 }); await p.click('.rv-guide [data-guide=start]');
    const S = [];
    for (let i = 0; i < 14; i++) { await p.waitForTimeout(90);
      S.push(await p.evaluate(CUR0 => { const CUR = eval(CUR0), a = document.querySelector('.rv-guide-card .pc-ga'), c = a.querySelector('.pga-cur'), k = a.offsetWidth / a.getBoundingClientRect().width;
        const first = { addPage: '.pga-r1,.k1', text: '.pga-r0,.q-b', find: '.pga-r0,.pga-in', shape: '.pga-r0,.k1', bg: '.pga-r0 input,.pga-sw', theme: '.pga-r0,.pga-sel', swap: '.pga-r0 [data-tab=page],.t2', lock: '.pga-lk', table: '.pga-r1,.k1', media: '.pga-r0,.k1', trans: '.pga-r0 [data-tab=page],.t2', undo: '.pga-r0,.k1', save: '.pga-r0,.k1', present: '.pga-r0,.k1' }[a.dataset.ga];
        const e = a.querySelector(first), bx = a.getBoundingClientRect(), r = e.getBoundingClientRect(), x = (r.left - bx.left + r.width / 2) * k, y = (r.top - bx.top + r.height * .6) * k, m = CUR();
        return { k: a.dataset.ga, d: Math.round(Math.hypot(m[0] - x, m[1] - y)), anim: c.getAnimations().length }; }, CUR.toString()));
      await p.keyboard.press('Enter'); }
    ok(S.every(s => s.d <= 28), '14장면: 마우스가 첫 목표 바로 옆(28px 안)에서 시작', S.map(s => s.k + ':' + s.d).join(' '));
    ok(S.every(s => s.anim === 0), '14장면: 시작할 때 마우스 날아오기 없음(전환 안 돎)', S.filter(s => s.anim).map(s => s.k).join());
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await b.close(); }
  { const { b, p } = await guidePage({ width: 1500, height: 950 }); await goStep(p, 1);
    const D = new Set(), P = []; const t0 = Date.now();
    while (Date.now() - t0 < 4200) { const r = await p.evaluate(CUR0 => { const CUR = eval(CUR0), a = document.querySelector('.pc-ga'), tx = a.querySelector('.pga-tx').getBoundingClientRect(), c = a.querySelector('.pga-cur').getBoundingClientRect();
        return { d: a.querySelector('.pga-cur').style.transitionDuration, inTx: c.left + 3 > tx.left && c.left + 3 < tx.right && c.top + 2 > tx.top && c.top + 2 < tx.bottom }; }, CUR.toString());
      if (r.d) D.add(r.d); P.push(r.inTx); await p.waitForTimeout(70); }
    const ms = [...D].map(parseFloat);
    ok(ms.length >= 2 && ms.every(v => v >= 200 && v <= 520), '글씨: 이동 시간 = 거리 비례(0.2~0.52초, 고정 0.6초 아님)', [...D].join(','));
    ok(!P.some(Boolean), '글씨: 마우스가 글상자로 갔다 돌아오는 길 없음');
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await b.close(); }

  // ── 5) 표·그래프: 엑셀 설명 자리 안내 + [▶ 붙여넣기 방법 보기] ──
  for (const vp of [{ width: 1500, height: 950 }, { width: 1093, height: 491 }]) {
    const tag = vp.width + '×' + vp.height;
    const { b, p } = await guidePage(vp); const proj0 = await p.evaluate(() => JSON.stringify(Revival.getProject()));
    await goStep(p, 8); await p.waitForTimeout(300);
    const txt = await p.locator('.rv-guide-card .pc-guide-txt p').textContent();
    ok(/간편편집바/.test(txt) && /📋\s붙여넣기\s방법/.test(txt), tag + ': 설명 = 엑셀 붙여넣기 방법 자리(그래프 간편편집바 📋 붙여넣기 방법)', txt.slice(0, 90));
    ok((await p.locator('.rv-guide .pc-guide-try').textContent()).trim() === '▶ 붙여넣기 방법 보기', tag + ': [▶ 붙여넣기 방법 보기] 단추');
    await p.click('.rv-guide [data-guide=try]');
    ok(await until(p, () => { const ph = document.querySelector('#pcPasteHelp'); return ph && !ph.hidden; }, null, 2000), tag + ': 누르면 붙여넣기 방법 창 열림');
    await p.waitForTimeout(250);
    const g = await p.evaluate(() => { const ph = document.querySelector('#pcPasteHelp'), r = ph.getBoundingClientRect(), c = document.querySelector('.rv-guide-card').getBoundingClientRect(), hit = document.elementFromPoint(r.left + 40, r.top + 40);
      return { top: ph.contains(hit), inView: r.top >= 0 && r.bottom <= innerHeight + 1 && r.left >= 0 && r.right <= innerWidth, above: r.bottom <= c.top - 5, step: document.querySelector('.rv-guide-num')?.textContent, title: ph.querySelector('.pc-ph-head b')?.textContent }; });
    ok(g.top && g.inView, tag + ': 창이 안내 위·화면 안', JSON.stringify(g));
    if (vp.height >= 800) ok(g.above, tag + ': 넓은 화면에선 안내 카드 위쪽에(카드 글 안 가림)', JSON.stringify(g));
    ok(/^9/.test(g.step || ''), tag + ': 안내는 그대로 9단계', g.step);
    await p.keyboard.press('Enter'); await p.waitForTimeout(300);
    ok(await p.evaluate(() => { const ph = document.querySelector('#pcPasteHelp'); return ph.hidden && !ph.classList.contains('pc-ph-top'); }), tag + ': 다음 단계 → 창 닫히고 표시 지움');
    await p.click('.rv-guide [data-guide=skip]'); await p.waitForTimeout(300);
    ok(await p.evaluate(() => JSON.stringify(Revival.getProject())) === proj0, tag + ': 문서 그대로');
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await b.close(); }

  // ── 6) 영상: 칸 안에서 짧은 애니메이션 재생 ──
  { const { b, p } = await guidePage({ width: 1500, height: 950 }); await goStep(p, 9);
    ok(await until(p, () => document.querySelector('.pc-ga .pga-vid')?.classList.contains('on')), '영상: 영상 칸 들어감');
    const pre = await p.evaluate(() => ({ op: +getComputedStyle(document.querySelector('.pc-ga .pga-mov')).opacity, n: document.querySelectorAll('.pc-ga .pga-mov > div').length }));
    ok(pre.n >= 5 && pre.op > 0 && pre.op < .6, '영상: 멈춤 화면 = 흐린 첫 장면 + ▶', JSON.stringify(pre));
    ok(await until(p, () => document.querySelector('.pc-ga .pga-vid')?.classList.contains('play')), '영상: [▶ 영상 확인] → 재생');
    await p.waitForTimeout(500);
    const pos = () => p.evaluate(() => ['.pga-sun', '.pga-bx', '.pga-hill.h2', '.pga-ball'].map(s => { const r = document.querySelector('.pc-ga ' + s).getBoundingClientRect(); return Math.round(r.left) + ',' + Math.round(r.top); }));
    const a0 = await pos(); await p.waitForTimeout(450); const a1 = await pos();
    const an = await p.evaluate(() => ['.pga-sun', '.pga-ball', '.pga-hill'].map(s => getComputedStyle(document.querySelector('.pc-ga ' + s)).animationName));
    ok(a0[0] !== a1[0] && a0[1] !== a1[1] && a0[2] !== a1[2], '영상: 해·공·언덕이 실제로 움직임', a0.join(' ') + ' → ' + a1.join(' '));
    ok(an.join() === 'pga-sun,pga-bn,pga-hl', '영상: 애니메이션 이름', an.join());
    ok(await p.evaluate(() => +getComputedStyle(document.querySelector('.pc-ga .pga-mov')).opacity === 1), '영상: 재생 중 화면 또렷');
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await b.close(); }

  // ── 7) 동작 줄이기: 영상 애니메이션 없음 · 글씨 굵게 끝 장면 ──
  { const { b, p } = await guidePage({ width: 1500, height: 950 }, { reducedMotion: 'reduce' }); await goStep(p, 1); await p.waitForTimeout(200);
    ok(await p.evaluate(() => getComputedStyle(document.querySelector('.pc-ga .pga-tx')).fontWeight === '700'), '동작 줄이기: 글씨 끝 장면 굵게');
    for (let i = 0; i < 8; i++) { await p.keyboard.press('Enter'); await p.waitForTimeout(60); }
    await p.waitForTimeout(200);
    const r = await p.evaluate(() => ({ k: document.querySelector('.pc-ga').dataset.ga, play: !!document.querySelector('.pc-ga .pga-vid.play'), an: ['.pga-sun', '.pga-ball', '.pga-bx'].map(s => getComputedStyle(document.querySelector('.pc-ga ' + s)).animationName).join() }));
    ok(r.k === 'media' && r.play && r.an === 'none,none,none', '동작 줄이기: 영상 끝 장면, 움직임 없음', JSON.stringify(r));
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await b.close(); }

  // ── 8) 낮은 화면: 1단계 카드(분류 표 포함) 화면 안 ──
  for (const vp of [{ width: 1093, height: 491 }, { width: 1280, height: 597 }, { width: 1024, height: 768 }]) {
    const { b, p } = await guidePage(vp); await goStep(p, 0); await p.waitForTimeout(300);
    const r = await p.evaluate(() => { const c = document.querySelector('.rv-guide-card').getBoundingClientRect(), m = document.querySelector('.rv-guide-card .pc-guide-tpl-more'), mr = m?.getBoundingClientRect();
      return { inView: c.top >= 0 && c.bottom <= innerHeight, one: m ? mr.height < 22 : true, cat: document.querySelectorAll('.rv-guide-card .pc-guide-tpl-cat').length }; });
    ok(r.inView && r.one, `${vp.width}×${vp.height}: 1단계 카드 화면 안 · 끝 줄 한 줄`, JSON.stringify(r));
    ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs)); await b.close(); }

  console.log(`== ${pass}/${pass + fail} 통과`); process.exit(fail ? 1 : 0);
})().catch(e => { console.log('FAIL 예외 ' + e.message); console.log(`== ${pass}/${pass + fail + 1} 통과`); process.exit(1); });
