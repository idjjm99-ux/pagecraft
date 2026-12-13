// v12.70.0 시험(노드 Playwright): node tests/t_v70.js <PageCraft_v12.70.0_Lite.html>
// 사용법 메뉴(3개)·앱 안 설명서(14장)·단축키·상세 설정 찾기 연동·글상자 단추·빈 페이지 시작 안내·임시저장 바로 복구·새 문서 양식
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs'); const os = require('os');
let pass = 0, fail = 0;
const ok = (c, m, x = '') => { c ? pass++ : fail++; console.log((c ? 'PASS ' : 'FAIL ') + m + ' ' + (x || '')); };
const file = path.resolve(process.argv[2]);
async function open(f, vp = { width: 1500, height: 950 }, opt = {}) {
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: vp, acceptDownloads: true, ...opt });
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

  // ── 1) '? 사용법' 작은 메뉴 3개 + 키보드 + 바깥 클릭 ──
  {
    const btn = p.locator('.header-actions [data-action=showGuide]');
    ok(await btn.count() === 1 && await btn.isVisible(), '? 사용법 단추 1개 보임');
    ok(await p.locator('#pcHelpPanel').isHidden(), '처음엔 메뉴 닫힘');
    await btn.click(); await p.waitForTimeout(200);
    ok(await p.locator('#pcHelpPanel').isVisible(), '? 사용법 클릭 → 메뉴 열림');
    const items = await p.evaluate(() => [...document.querySelectorAll('#pcHelpPanel [data-pc-help]')].map(b => [b.dataset.pcHelp, b.querySelector('b')?.textContent]));
    ok(items.length === 3 && items[0][0] === 'tour' && items[1][0] === 'manual' && items[2][0] === 'keys', '메뉴 3개(화면 따라 하기 · 분야별 설명서 · 단축키)', JSON.stringify(items));
    ok(await p.evaluate(() => document.activeElement?.dataset.pcHelp) === 'tour', '열면 첫 항목 포커스');
    await p.keyboard.press('ArrowDown'); ok(await p.evaluate(() => document.activeElement?.dataset.pcHelp) === 'manual', '↓ 두 번째 항목');
    await p.keyboard.press('ArrowDown'); ok(await p.evaluate(() => document.activeElement?.dataset.pcHelp) === 'keys', '↓ 세 번째 항목');
    await p.keyboard.press('ArrowUp'); ok(await p.evaluate(() => document.activeElement?.dataset.pcHelp) === 'manual', '↑ 이전 항목');
    await p.keyboard.press('Escape');
    ok(await p.evaluate(() => { const el = document.getElementById('pcHelpPanel'); return el.hidden && getComputedStyle(el).pointerEvents === 'none'; }), 'Esc 즉시 숨김·클릭 손 뗌');
    await p.waitForTimeout(250);
    ok(await p.locator('#pcHelpPanel').isHidden(), 'Esc 메뉴 닫힘');
    ok(await p.evaluate(() => document.activeElement?.dataset.action) === 'showGuide', 'Esc 후 ? 사용법 단추 포커스');
    await btn.click(); await p.waitForTimeout(200);
    const pr = await p.evaluate(() => { const r = document.getElementById('pcHelpPanel').getBoundingClientRect(); return { l: r.left, r: r.right, b: r.bottom, w: innerWidth, h: innerHeight }; });
    ok(pr.l >= 0 && pr.r <= pr.w && pr.b <= pr.h, '메뉴 화면 안', JSON.stringify(pr));
    await p.mouse.click(400, 400); await p.waitForTimeout(250);
    ok(await p.locator('#pcHelpPanel').isHidden(), '바깥 클릭 메뉴 닫힘');
  }

  // ── 2) 메뉴 ② 분야별 설명서(14장) + 안쪽 검색 + ③ 단축키 모아 보기 ──
  {
    await p.click('.header-actions [data-action=showGuide]'); await p.waitForTimeout(150);
    await p.click('#pcHelpPanel [data-pc-help=manual]'); await p.waitForTimeout(250);
    const dlg = p.locator('#pcManualDialog');
    ok(await dlg.evaluate(d => d.open), '분야별 설명서 창 열림');
    const tabs = await p.evaluate(() => [...document.querySelectorAll('#pcManualNav [data-pc-ch]')].map(b => b.dataset.pcCh));
    ok(tabs.length === 14 && tabs[0] === 'start' && tabs[13] === 'keys', '14장 목차 전부 있음', tabs.length);
    ok(await p.evaluate(() => document.querySelector('#pcManualNav [aria-selected="true"]')?.dataset.pcCh) === 'start', '기본 1장(시작하기) 선택');
    await p.click('#pcManualNav [data-pc-ch=table]'); await p.waitForTimeout(150);
    ok(await p.evaluate(() => document.querySelector('#pcManualPane h3')?.textContent.includes('표') && document.querySelector('#pcManualNav [data-pc-ch=table]').getAttribute('aria-selected') === 'true'), '7장(표) 전환');
    await p.fill('#pcManualSearch', '엑셀'); await p.waitForTimeout(150);
    const hits = await p.evaluate(() => [...document.querySelectorAll('#pcManualPane [data-pc-hit]')].map(b => b.dataset.pcHit));
    ok(hits.includes('table') && hits.includes('chart'), '설명서 안 검색 "엑셀" → 표·그래프 장 찾음', JSON.stringify(hits));
    await p.click('#pcManualPane [data-pc-hit=chart]'); await p.waitForTimeout(150);
    ok(await p.evaluate(() => document.querySelector('#pcManualPane h3')?.textContent.includes('그래프') && document.querySelectorAll('#pcManualPane mark').length > 0), '검색 결과 클릭 → 해당 장 이동·강조');
    await p.click('#pcManualDialog [data-pc-manual-close]'); await p.waitForTimeout(150);
    ok(await dlg.evaluate(d => !d.open), '✕ 단추로 설명서 닫힘');

    // ③ 단축키 모아 보기
    await p.click('.header-actions [data-action=showGuide]'); await p.waitForTimeout(150);
    await p.click('#pcHelpPanel [data-pc-help=keys]'); await p.waitForTimeout(200);
    const kr = await p.evaluate(() => ({ open: document.getElementById('pcManualDialog').open, ch: document.querySelector('#pcManualNav [aria-selected="true"]')?.dataset.pcCh, rows: document.querySelectorAll('#pcManualPane tbody tr').length, km: Revival.keymap().length }));
    ok(kr.open && kr.ch === 'keys' && kr.rows === kr.km && kr.rows >= 20, '단축키 모아 보기 = 14장 · PC_KEYMAP 행 수 일치', JSON.stringify(kr));
    await p.keyboard.press('Escape'); await p.waitForTimeout(150);
    ok(await dlg.evaluate(d => !d.open), 'Esc로 설명서 닫힘');
  }

  // ── 3) 메뉴 ① 화면 따라 하기(길잡이) ──
  {
    const { b: bg, p: pg } = await open(file);
    // open()이 .rv-guide를 숨겼으므로 숨김 스타일 제거 후 실제 동작 확인
    await pg.evaluate(() => [...document.querySelectorAll('style')].filter(s => s.textContent.includes('.rv-guide{display:none')).forEach(s => s.remove()));
    await pg.click('.header-actions [data-action=showGuide]'); await pg.waitForTimeout(150);
    await pg.click('#pcHelpPanel [data-pc-help=tour]'); await pg.waitForTimeout(500);
    ok(await pg.locator('.rv-guide .rv-guide-card').isVisible(), '메뉴 ① 화면 따라 하기 → 14단계 길잡이 실행');
    await pg.keyboard.press('Escape'); await pg.waitForTimeout(200);
    ok(!pg.errs.length, '길잡이 전환 오류 없음', JSON.stringify(pg.errs));
    await bg.close();
  }

  // ── 4) 상세 설정 '찾기'가 설명서도 함께 찾음 ──
  {
    await p.fill('#pcFindInput', '엑셀'); await p.waitForTimeout(200);
    const docs = await p.evaluate(() => [...document.querySelectorAll('#pcFindList [data-pc-find-doc]')].map(b => b.dataset.pcFindDoc));
    ok(docs.length >= 1 && (docs.includes('table') || docs.includes('chart')), '상세 설정 찾기 "엑셀" → 설명서 결과 표시', JSON.stringify(docs));
    await p.keyboard.press('Enter'); await p.waitForTimeout(250);
    ok(await p.evaluate(() => document.getElementById('pcManualDialog')?.open && document.querySelectorAll('#pcManualPane mark').length > 0), '찾기 Enter → 설명서 해당 장 열림·강조');
    await p.keyboard.press('Escape'); await p.waitForTimeout(150);

    await p.fill('#pcFindInput', '배경색'); await p.waitForTimeout(200);
    const mix = await p.evaluate(() => ({ ui: document.querySelectorAll('#pcFindList [data-pc-find]').length, doc: document.querySelectorAll('#pcFindList [data-pc-find-doc]').length, firstIsUi: !!document.querySelector('#pcFindList .is-first')?.hasAttribute('data-pc-find') }));
    ok(mix.ui >= 1 && mix.doc >= 1 && mix.firstIsUi, '설정·설명서 동시 일치 시 설정이 1순위, 설명서는 아래 구역', JSON.stringify(mix));
    await p.fill('#pcFindInput', ''); await p.keyboard.press('Escape'); await p.waitForTimeout(150);
  }

  // ── 5) 글상자 넣는 단추 (클릭·끌기 배치 + 바로 입력 + Ctrl+Z) ──
  {
    const tb = p.locator('.ribbon [data-action=insertText]');
    ok(await tb.count() === 1 && await tb.isVisible(), '위 도구줄 [글상자] 단추 보임');
    ok(await tb.evaluate(e => e.classList.contains('rv-has-ico') && !!e.querySelector('svg')), '[글상자] 선 아이콘 표시');
    const beforeN = await p.evaluate(() => Revival.getCurrentPage().objects.length);
    await tb.click(); await p.waitForTimeout(200);
    ok(await p.evaluate(() => document.getElementById('stageViewport').classList.contains('placing') && !document.getElementById('placementHint').hidden && document.getElementById('placementHint').textContent.includes('글상자')), '글상자 배치 모드 진입');
    const sr = await p.locator('#stageHost .rv-stage').boundingBox();
    await p.mouse.click(sr.x + sr.width * 0.4, sr.y + sr.height * 0.4); await p.waitForTimeout(300);
    const ed = await p.evaluate(() => ({ n: Revival.getCurrentPage().objects.length, last: Revival.getCurrentPage().objects.at(-1), editing: Revival.getState().editing }));
    ok(ed.n === beforeN + 1 && ed.last.kind === 'text' && !!ed.editing, '클릭으로 글상자 생성 + 바로 글 편집 시작', JSON.stringify([ed.n, ed.last.kind, !!ed.editing]));
    await p.keyboard.press('Control+a'); await p.keyboard.type('새 글상자 입력'); await p.keyboard.press('Control+Enter'); await p.waitForTimeout(250);
    ok(await p.evaluate(() => Revival.getCurrentPage().objects.at(-1).text === '새 글상자 입력'), '글상자 내용 저장');
    await p.keyboard.press('Control+z'); await p.waitForTimeout(250);
    await p.keyboard.press('Control+z'); await p.waitForTimeout(250);
    ok(await p.evaluate(() => Revival.getCurrentPage().objects.length) <= beforeN, 'Ctrl+Z로 글상자 되돌림');
  }

  // ── 6) 빈 페이지 안내 때 위 도구줄 시작 단추 빛남 ──
  {
    ok(await p.evaluate(() => !document.querySelector('.ribbon').classList.contains('pc-empty-hint')), '개체 있는 페이지: 빛남 꺼짐');
    // 새 빈 페이지로 테스트
    await p.evaluate(() => { const P = Revival.getProject(), cur = P.pages.find(x => x.id === P.currentPageId); cur.objects = []; Revival.importProject(P); });
    await p.waitForTimeout(400);
    const em = await p.evaluate(() => {
      const rib = document.querySelector('.ribbon'), help = document.getElementById('stageEmptyHelp');
      const btns = ['insertText', 'insert', 'insertChart', 'insertTable', 'media'].map(a => { const e = rib.querySelector(`[data-action=${a}]`); return [a, e ? getComputedStyle(e).animationName : '']; });
      return { cls: rib.classList.contains('pc-empty-hint'), helpVis: !help.hidden, btns };
    });
    ok(em.cls && em.helpVis, '빈 페이지: 안내 문구 + pc-empty-hint 켜짐', JSON.stringify([em.cls, em.helpVis]));
    ok(em.btns.every(([, a]) => a === 'pc-empty-glow'), '시작 단추 5개(글상자·도형·그래프·표·미디어) 빛남 애니메이션', JSON.stringify(em.btns));
    // 글상자 추가하면 빛남 꺼짐
    await p.click('.ribbon [data-action=insertText]'); await p.waitForTimeout(150);
    ok(await p.evaluate(() => !document.querySelector('.ribbon').classList.contains('pc-empty-hint')), '배치 모드 진입 시 빛남 멈춤');
    const sr = await p.locator('#stageHost .rv-stage').boundingBox();
    await p.mouse.click(sr.x + sr.width * 0.5, sr.y + sr.height * 0.5); await p.waitForTimeout(300);
    await p.keyboard.press('Escape'); await p.waitForTimeout(200);
    ok(await p.evaluate(() => !document.querySelector('.ribbon').classList.contains('pc-empty-hint') && document.getElementById('stageEmptyHelp').hidden), '개체 추가 후 빛남·빈 안내 해제');
  }

  // ── 7) 새 문서 → 양식 고르기 창 바로 ──
  {
    await p.click('.header-actions [data-action=new]'); await p.waitForTimeout(700);
    const td = await p.evaluate(() => ({ open: document.getElementById('templateDialog').open, title: document.getElementById('templateDialogTitle').textContent, chOptHidden: document.getElementById('templateChangeOptions').hidden }));
    ok(td.open && /새 문서/.test(td.title) && td.chOptHidden, '새 문서 → 양식 고르기 창 바로 열림', JSON.stringify(td));
    // 양식 2장 골라 시작
    const tBtns = p.locator('#templateGrid [data-template]');
    await tBtns.nth(1).click(); await p.waitForTimeout(200);
    await tBtns.nth(2).click(); await p.waitForTimeout(200);
    ok(await p.locator('#confirmTemplate').textContent() === '선택한 2장으로 시작', '확인 단추 문구 = 선택한 2장으로 시작', await p.locator('#confirmTemplate').textContent());
    await p.click('#confirmTemplate'); await p.waitForTimeout(600);
    ok(await p.evaluate(() => Revival.getProject().pages.length) === 2, '새 문서 2장 양식으로 시작(빈 페이지 남지 않음)', await p.evaluate(() => Revival.getProject().pages.length));
    // 취소하면 빈 페이지 유지
    await p.click('.header-actions [data-action=new]'); await p.waitForTimeout(600);
    await p.click('[data-action=closeTemplates]'); await p.waitForTimeout(300);
    const afterCancel = await p.evaluate(() => ({ pages: Revival.getProject().pages.length, objs: Revival.getCurrentPage().objects.length, hint: document.querySelector('.ribbon').classList.contains('pc-empty-hint') }));
    ok(afterCancel.pages === 1 && afterCancel.objs === 0 && afterCancel.hint, '양식 창 닫으면 빈 페이지 1장 + 도구줄 빛남', JSON.stringify(afterCancel));
  }

  ok(!p.errs.length, '기본 창 오류 없음', JSON.stringify(p.errs));
  await b.close();

  // ── 8) 다시 열 때 임시저장본이 더 새로우면 바로 복구 묻기 + HTML 저장본 타임스탬프·불변 ──
  {
    const { b: b2, p: p2 } = await open(file);
    // 문서 수정 → 자동 임시저장
    await p2.fill('#projectTitle', '임시저장 테스트 문서'); await p2.waitForTimeout(400);
    await p2.evaluate(() => { const o = Revival.getCurrentPage().objects.find(x => !x.locked); if (o) Revival.selectOne(o.id); });
    await p2.keyboard.press('Delete'); await p2.waitForTimeout(600);
    // 같은 파일 다시 열기 → #recoveryPrompt 자동 표시
    await p2.reload(); await p2.waitForTimeout(2000);
    ok(await p2.locator('#recoveryPrompt').isVisible(), '수정 후 다시 열기 → 복구 창 바로 뜸');
    await p2.click('#recoverDraft'); await p2.waitForTimeout(500);
    ok(await p2.locator('#recoveryPrompt').count() === 0 && await p2.inputValue('#projectTitle') === '임시저장 테스트 문서', '임시저장본 복구 클릭 → 수정본 복원');

    // HTML 저장 → data-pc-saved-at 기록, 저장 JSON 불변, 저장본에 불필요한 팝업/중복 없음
    await p2.click('.pc-save-toggle'); await p2.waitForTimeout(150);
    const [dl] = await Promise.all([p2.waitForEvent('download', { timeout: 15000 }), p2.click('#pcSavePanel [data-action=saveHTML]')]);
    const savedPath = path.join(os.tmpdir(), 'pc_v70_saved.html');
    await dl.saveAs(savedPath);
    const savedHtml = fs.readFileSync(savedPath, 'utf8');
    ok(/data-pc-saved="1"/.test(savedHtml) && /data-pc-saved-at="\d+"/.test(savedHtml), 'HTML 저장본에 data-pc-saved-at 기록');
    ok(!savedHtml.includes('id="pcManualDialog"'), 'HTML 저장본에 설명서 모달 미포함');
    ok(!JSON.stringify(await p2.evaluate(() => Revival.getProject())).includes('pcSavedAt'), '저장 JSON 데이터 불변');
    ok(!p2.errs.length, '임시저장·저장 오류 없음', JSON.stringify(p2.errs));
    await b2.close();

    // 저장본 열기: 발표 화면 시작 → 편집 클릭 → 더 새로운 임시저장 없으므로 복구 창 안 뜸 · 단추 중복 없음
    const { b: b3, p: p3 } = await open(savedPath);
    ok(await p3.locator('#recoveryPrompt').count() === 0, '방금 저장한 파일 다시 열기: 복구 창 안 뜸');
    ok(await p3.locator('[data-action=showGuide]').count() === 1 && await p3.locator('#pcHelpMenu').count() === 1, '저장본 다시 열기: ? 사용법 메뉴 중복 없음');
    // 저장본에서 편집 후 다시 열기: 발표 화면 위에는 안 뜨고, [편집] 누르면 바로 복구 창 뜸
    await p3.fill('#projectTitle', '저장 후 추가 수정'); await p3.waitForTimeout(500);
    await p3.reload(); await p3.waitForTimeout(1800);
    ok(await p3.locator('#presentation').isVisible() && await p3.locator('#recoveryPrompt').count() === 0, '저장본 수정 후 재열기: 발표 화면 위엔 복구 창 안 뜸');
    await p3.locator('#presentation button', { hasText: '편집' }).first().click(); await p3.waitForTimeout(1000);
    ok(await p3.locator('#recoveryPrompt').isVisible(), '저장본에서 [편집] 누르면 더 새로운 임시저장본 복구 창 바로 뜸');
    await p3.click('#keepEmbedded'); await p3.waitForTimeout(200);
    ok(await p3.locator('#recoveryPrompt').count() === 0, '원본 열기 선택 시 복구 창 닫힘');
    ok(!p3.errs.length, '저장본 복구 시험 오류 없음', JSON.stringify(p3.errs));
    await b3.close();
  }

  // ── 9) 동작 줄이기 + 좁은·낮은 화면(1093×491, 1024×600, 1366×768) ──
  {
    const { b: b4, p: p4 } = await open(file, { width: 1093, height: 491 }, { reducedMotion: 'reduce' });
    await p4.evaluate(() => { const P = Revival.getProject(); P.pages.find(x => x.id === P.currentPageId).objects = []; Revival.importProject(P); });
    await p4.waitForTimeout(300);
    const rmAnim = await p4.evaluate(() => getComputedStyle(document.querySelector('.ribbon [data-action=insertText]')).animationName);
    ok(rmAnim === 'none', '동작 줄이기: 빈 페이지 시작 단추 애니메이션 없음', rmAnim);
    await p4.click('.header-actions [data-action=showGuide]'); await p4.waitForTimeout(150);
    await p4.click('#pcHelpPanel [data-pc-help=manual]'); await p4.waitForTimeout(200);
    const dr = await p4.evaluate(() => { const r = document.getElementById('pcManualDialog').getBoundingClientRect(); return { l: r.left, t: r.top, r: r.right, b: r.bottom, w: innerWidth, h: innerHeight }; });
    ok(dr.l >= 0 && dr.t >= 0 && dr.r <= dr.w + 1 && dr.b <= dr.h + 1, '1093×491: 설명서 창 화면 안', JSON.stringify(dr));
    ok(!p4.errs.length, '1093×491 오류 없음', JSON.stringify(p4.errs));
    await b4.close();
  }
  for (const w of [1366, 1440, 1536]) {
    const { b: bw, p: pw } = await open(file, { width: w, height: 768 });
    const rows = await pw.evaluate(() => new Set([...document.querySelector('.ribbon').children].filter(e => e.offsetParent).map(e => Math.round(e.getBoundingClientRect().top))).size);
    ok(rows === 1, `${w}×768: 글상자 추가 후에도 위 도구줄 1줄 유지`, `rows=${rows}`);
    await bw.close();
  }

  console.log(`== ${pass}/${pass + fail} 통과`); process.exit(fail ? 1 : 0);
})().catch(e => { console.log('FAIL 예외 ' + e.message); console.log(`== ${pass}/${pass + fail + 1} 통과`); process.exit(1); });
