// v12.64.0 시험(노드 Playwright): node tests/t_v64.js <PageCraft_v12.64.0_Lite.html>
// 끌어 여러 개 고르기·Ctrl+X/A/G·앞뒤 순서 키·그림 자동 줄이기·그룹 해제 단추 바로잡기
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
let pass = 0, fail = 0;
const ok = (c, m, x = '') => { c ? pass++ : fail++; console.log((c ? 'PASS ' : 'FAIL ') + m + ' ' + (x || '')); };
const file = path.resolve(process.argv[2]);
async function open(f, vp = { width: 1500, height: 950 }) {
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: vp, acceptDownloads: true });
  await ctx.grantPermissions(['clipboard-read', 'clipboard-write']);
  const p = await ctx.newPage(); p.errs = []; p.dlg = []; p.on('pageerror', e => p.errs.push(e.message)); p.on('dialog', d => { p.dlg.push(d.message()); d.accept(); });
  await p.goto('file://' + f); await p.waitForTimeout(1500);
  if (await p.locator('#presentation').isVisible()) { await p.locator('#presentation button', { hasText: '편집' }).first().click(); await p.waitForTimeout(1200); }
  await p.addStyleTag({ content: '.rv-guide{display:none!important;pointer-events:none!important}' });
  await p.keyboard.press('Escape'); await p.waitForTimeout(300);
  return { b, ctx, p };
}
// 버전: 파일 이름의 버전(없으면 앱 자신)과 BUILD_VERSION·서명이 같은지
const pcVer = async (p, file) => { const bv = await p.evaluate(() => Revival.buildVersion()), v = (path.basename(file).match(/v(\d+\.\d+\.\d+)/) || [])[1] || (bv.match(/v(\d+\.\d+\.\d+)/) || [])[1], sig = await p.locator('#rv-app-signature').textContent(); return { v, bv, sig, okV: bv.startsWith('PageCraft v' + v), okSig: sig.includes('v' + v) }; };
const sel = p => p.evaluate(() => Revival.getSelected());
const objs = p => p.evaluate(() => Revival.getCurrentPage().objects);
const toast = p => p.evaluate(() => (document.querySelector('#pcToast .pc-toast-tx')?.textContent || '').trim());
const rectOf = (p, id) => p.evaluate(id => { const r = document.querySelector(`#stageHost .rv-object[data-object-id="${id}"]`).getBoundingClientRect(); return { l: r.left, t: r.top, r: r.right, b: r.bottom }; }, id);
// 지금 페이지를 빈 페이지 + 글상자 n개(자리 지정)로
async function blank(p, boxes) {
  await p.evaluate(boxes => { const P = Revival.getProject(), pg = P.pages.find(x => x.id === P.currentPageId), base = pg.objects.find(o => o.kind === 'text');
    pg.objects = boxes.map((b, i) => ({ ...JSON.parse(JSON.stringify(base)), id: 'obj-t64-' + i, role: 'user', locked: !!b.locked, groupId: b.g || null, parentId: null, hidden: false, unplaced: false, x: b.x, y: b.y, w: b.w || 120, h: b.h || 60, z: 100 + i, text: 'B' + i, textHtml: 'B' + i }));
    Revival.importProject(P); }, boxes);
  await p.waitForTimeout(500); await p.evaluate(() => Revival.selectOne(null)); await p.waitForTimeout(150);
}
async function drag(p, x0, y0, x1, y1, opt = {}) {
  if (opt.shift) await p.keyboard.down('Shift');
  await p.mouse.move(x0, y0); await p.mouse.down(); await p.mouse.move((x0 + x1) / 2, (y0 + y1) / 2, { steps: 4 }); await p.mouse.move(x1, y1, { steps: 4 });
  const mid = await p.evaluate(() => ({ box: !!document.querySelector('#pcMarquee'), cls: document.documentElement.classList.contains('pc-marqueeing'), lit: [...document.querySelectorAll('#stageHost .rv-object.rv-selected')].map(e => e.dataset.objectId) }));
  if (opt.esc) await p.keyboard.press('Escape');
  await p.mouse.up(); if (opt.shift) await p.keyboard.up('Shift'); await p.waitForTimeout(250); return mid;
}
const gray = p => p.evaluate(() => { const r = document.querySelector('#stageViewport').getBoundingClientRect(); return [r.left + 12, r.top + 12]; });
const clickGray = async p => { const [x, y] = await gray(p); await p.mouse.click(x, y); await p.waitForTimeout(150); };
(async () => {
  const { b, p } = await open(file);
  { const r = await pcVer(p, file); ok(r.okV, '버전 = 파일 이름 v' + r.v, r.bv); ok(r.okSig, '서명 버전', r.sig); }
  { const src = fs.readFileSync(file, 'utf8'); ok(src.includes('.pc-marquee{') && src.split('.pc-marquee{').length === 2, 'CSS: 끌어 고르기 사각형 규칙 하나(pc-ui-css 안)');
    const css = src.match(/<style id="pc-ui-css">([\s\S]*?)<\/style>/)[1]; ok(css.includes('.pc-marquee{') && (css.match(/!important/g) || []).length <= 963, 'pc-ui-css 안 · !important 늘지 않음', String((css.match(/!important/g) || []).length)); }
  const km = await p.evaluate(() => Revival.keymap().map(k => k.keys).join(' | '));
  ok(/Ctrl\+X/.test(km) && /Ctrl\+A/.test(km) && /Ctrl\+G/.test(km) && /Ctrl\+Shift\+G/.test(km) && /Ctrl\+\]/.test(km) && /Ctrl\+\[/.test(km) && /빈 곳 끌기/.test(km), '단축키 표(PC_KEYMAP)에 새 키 7줄');

  // ── 1) 빈 곳 끌어 고르기 ──
  await blank(p, [{ x: 120, y: 120 }, { x: 320, y: 140 }, { x: 600, y: 420 }, { x: 820, y: 300, w: 200 }]);
  const ids = (await objs(p)).map(o => o.id); const R = []; for (const id of ids) R.push(await rectOf(p, id));
  { const box = [Math.min(R[0].l, R[1].l) - 15, Math.min(R[0].t, R[1].t) - 15, Math.max(R[0].r, R[1].r) + 15, Math.max(R[0].b, R[1].b) + 15];
    const mid = await drag(p, ...box); const s = await sel(p);
    ok(mid.box && mid.cls, '끄는 동안 사각형·글자 선택 막음 표시');
    ok(mid.lit.length === 2 && mid.lit.includes(ids[0]) && mid.lit.includes(ids[1]), '끄는 동안 잡힐 개체 미리 표시', JSON.stringify(mid.lit));
    ok(s.length === 2 && s.includes(ids[0]) && s.includes(ids[1]), '사각형 안 2개 선택', JSON.stringify(s));
    ok(!(await p.evaluate(() => !!document.querySelector('#pcMarquee') || document.documentElement.classList.contains('pc-marqueeing'))), '놓으면 사각형·표시 사라짐');
    ok(/2개 선택/.test(await toast(p)), '안내: n개 선택', await toast(p)); }
  { const r = R[2]; await drag(p, r.l - 15, r.t - 15, r.r + 15, r.b + 15, { shift: true }); const s = await sel(p);
    ok(s.length === 3 && s.includes(ids[2]), 'Shift+끌기: 지금 선택에 더함', JSON.stringify(s)); }
  { await p.evaluate(() => Revival.selectOne(null)); const r = R[3]; await drag(p, r.l - 15, r.t - 15, (r.l + r.r) / 2, r.b + 15); const s = await sel(p);
    ok(s.length === 0, '반만 걸친 개체는 안 고름', JSON.stringify(s)); }
  { await p.evaluate(id => Revival.selectOne(id), ids[0]); await p.waitForTimeout(150); const r = R[2];
    const mid = await drag(p, r.l - 15, r.t - 15, r.r + 15, r.b + 15, { shift: true, esc: true }); const s = await sel(p);
    ok(mid.lit.length === 2 && s.length === 1 && s[0] === ids[0], 'Esc: 끌기 취소 → 원래 선택', JSON.stringify(s)); }
  { await p.evaluate(id => Revival.selectOne(id), ids[0]); await p.waitForTimeout(150); const r = R[2]; await p.mouse.click(r.l - 40, r.t - 40); await p.waitForTimeout(250);
    ok((await sel(p)).length === 0 && !(await p.evaluate(() => !!document.querySelector('#pcMarquee'))), '빈 곳 그냥 누르기: 선택 해제(예전 그대로)'); }
  { const before = (await objs(p)).find(o => o.id === ids[3]); const r = R[3];
    await p.mouse.move((r.l + r.r) / 2, (r.t + r.b) / 2); await p.mouse.down(); await p.mouse.move((r.l + r.r) / 2 + 40, (r.t + r.b) / 2 + 30, { steps: 6 }); await p.mouse.up(); await p.waitForTimeout(300);
    const after = (await objs(p)).find(o => o.id === ids[3]); const s = await sel(p);
    ok(after.x > before.x + 10 && after.y > before.y + 10 && s.length === 1 && s[0] === ids[3], '개체 끌기는 그대로 옮기기(끌어 고르기 안 됨)', `${before.x},${before.y}→${after.x},${after.y}`);
    await p.keyboard.press('Control+z'); await p.waitForTimeout(250); }
  { // 놓은 자리가 개체 위여도 그 개체가 따로 골라지지 않음
    await p.evaluate(() => Revival.selectOne(null)); const r = R[1]; await drag(p, r.r + 30, r.b + 30, (r.l + r.r) / 2, (r.t + r.b) / 2); const s = await sel(p);
    ok(s.length === 0, '놓은 자리 개체가 click으로 대신 골라지지 않음', JSON.stringify(s)); }

  // ── 2) Ctrl+A ──
  await blank(p, [{ x: 120, y: 120 }, { x: 320, y: 140 }, { x: 600, y: 420, locked: true }]);
  { const all = (await objs(p)).map(o => o.id); await clickGray(p);
    await p.keyboard.press('Control+a'); await p.waitForTimeout(250); let s = await sel(p);
    ok(s.length === 2 && !s.includes(all[2]), 'Ctrl+A: 잠긴 개체 빼고 모두', JSON.stringify(s) + ' ' + await toast(p));
    ok(/잠긴 개체 1개 뺌/.test(await toast(p)), 'Ctrl+A 안내: 잠긴 개체 뺌 · 한 번 더', await toast(p));
    await p.keyboard.press('Control+a'); await p.waitForTimeout(250); s = await sel(p);
    ok(s.length === 3, 'Ctrl+A 한 번 더: 잠긴 것까지 모두', JSON.stringify(s)); }
  { await p.evaluate(() => Revival.selectOne(null)); await p.click('#pcFindInput'); await p.keyboard.type('abc'); await p.keyboard.press('Control+a'); await p.waitForTimeout(150);
    const r = await p.evaluate(() => ({ sel: Revival.getSelected().length, s: document.activeElement.selectionEnd - document.activeElement.selectionStart }));
    ok(r.sel === 0 && r.s === 3, 'Ctrl+A 입력 칸 안: 글자 전체 선택(개체 안 고름)', JSON.stringify(r));
    await p.keyboard.press('Delete'); await p.keyboard.press('Escape'); await clickGray(p); }

  // ── 3) Ctrl+X ──
  { const before = (await objs(p)).length, id = (await objs(p))[0].id; await p.evaluate(id => Revival.selectOne(id), id); await p.waitForTimeout(150);
    await p.keyboard.press('Control+x'); await p.waitForTimeout(300); const mid = (await objs(p)).length;
    const clip = await p.evaluate(() => navigator.clipboard.readText()).catch(() => '');
    ok(mid === before - 1 && /잘라냄/.test(await toast(p)), 'Ctrl+X: 개체 지움 + 안내', `${before}→${mid} ${await toast(p)}`);
    ok(/^\[페이지공방 개체 1개 복사 [0-9a-z]+\]$/.test(clip), 'Ctrl+X: 클립보드에 앱 복사 표시', clip);
    await p.mouse.move(700, 600); await p.keyboard.press('Control+v'); await p.waitForTimeout(600);
    ok((await objs(p)).length === before, 'Ctrl+X → Ctrl+V: 다시 붙음', String((await objs(p)).length));
    await p.keyboard.press('Control+z'); await p.waitForTimeout(250); await p.keyboard.press('Control+z'); await p.waitForTimeout(250);
    ok((await objs(p)).some(o => o.id === id), 'Ctrl+Z 두 번: 잘라낸 개체 제자리 복구'); }
  { await p.evaluate(() => Revival.makeObject('text')); await p.waitForTimeout(300); await p.keyboard.press('Control+a'); await p.keyboard.type('cut me'); const n = (await objs(p)).length;
    await p.keyboard.press('Control+a'); await p.keyboard.press('Control+x'); await p.waitForTimeout(250);
    const r = await p.evaluate(() => ({ ed: !!Revival.getState().editing, t: document.activeElement.textContent }));
    ok(r.ed && (await objs(p)).length === n && r.t.trim() === '', '글 편집 중 Ctrl+A·Ctrl+X: 글자만(개체 그대로, 편집 유지)', JSON.stringify(r));
    await p.keyboard.press('Escape'); await p.waitForTimeout(250); }

  // ── 4) Ctrl+G · 그룹 해제 단추 ──
  await blank(p, [{ x: 120, y: 120 }, { x: 320, y: 140 }, { x: 600, y: 420 }]);
  { const ids = (await objs(p)).map(o => o.id); await p.evaluate(id => Revival.selectOne(id), ids[0]); await p.waitForTimeout(250);
    const off = await p.evaluate(() => document.querySelector('#inspector [data-action=ungroupObjects]')?.disabled);
    ok(off === true, "'그룹 해제' 단추: 묶인 것 없으면 꺼짐", String(off));
    const dl = p.dlg.length; await p.keyboard.press('Control+g'); await p.waitForTimeout(200);
    ok(p.dlg.length === dl && /2개 이상/.test(await toast(p)) && !(await objs(p))[0].groupId, 'Ctrl+G 1개: 막는 창 없이 안내만', await toast(p));
    await p.keyboard.press('Control+a'); await p.waitForTimeout(200); await p.keyboard.press('Control+g'); await p.waitForTimeout(300);
    let o = await objs(p); ok(o.every(x => x.groupId && x.groupId === o[0].groupId), 'Ctrl+G: 3개 묶음');
    await p.evaluate(id => Revival.selectOne(id), ids[1]); await p.waitForTimeout(250);
    ok((await sel(p)).length === 3 && await p.evaluate(() => document.querySelector('#inspector [data-action=ungroupObjects]')?.disabled === false), "묶인 개체 고르면 그룹 전체 + '그룹 해제' 켜짐");
    // 단추가 켜진 상태(3개 묶음 선택)에서 풍선말
    const tips = [];
    for (const a of ['groupObjects', 'ungroupObjects', 'front', 'back']) { const el = p.locator(`#inspector [data-action=${a}]`).first(); await el.scrollIntoViewIfNeeded(); await el.hover({ force: true }); await p.waitForTimeout(900);
      tips.push(await p.evaluate(() => document.querySelector('.pc-tip.is-in')?.textContent.trim() || '')); await p.mouse.move(5, 5); await p.waitForTimeout(200); }
    ok(/Ctrl\+G/.test(tips[0]) && /Ctrl\+Shift\+G/.test(tips[1]) && /Ctrl\+\]/.test(tips[2]) && /Ctrl\+\[/.test(tips[3]), '묶기·풀기·앞으로·뒤로 풍선말에 단축키(단축키 표에서)', JSON.stringify(tips));
    { const r0 = await rectOf(p, ids[0]), r2 = await rectOf(p, ids[2]); await p.evaluate(() => Revival.selectOne(null));
      await drag(p, r0.l - 15, r0.t - 15, r0.r + 15, r0.b + 15); ok((await sel(p)).length === 0, '끌어 고르기: 그룹 일부만 들어가면 안 고름');
      await drag(p, r0.l - 15, r0.t - 15, r2.r + 15, r2.b + 15); ok((await sel(p)).length === 3, '끌어 고르기: 그룹 전부 들어가면 고름'); }
    await p.keyboard.press('Control+Shift+g'); await p.waitForTimeout(300); o = await objs(p);
    ok(o.every(x => !x.groupId), 'Ctrl+Shift+G: 그룹 해제'); }

  // ── 5) Ctrl+] / Ctrl+[ ──
  { const order = async () => (await objs(p)).slice().sort((a, b) => a.z - b.z).map(o => o.id); const ids = await order();
    await p.evaluate(id => Revival.selectOne(id), ids[0]); await p.waitForTimeout(150);
    await p.keyboard.press('Control+BracketRight'); await p.waitForTimeout(250); let o = await order();
    ok(o.indexOf(ids[0]) === 1, 'Ctrl+]: 한 칸 앞으로', JSON.stringify(o.map(x => ids.indexOf(x))));
    await p.keyboard.press('Control+Shift+BracketRight'); await p.waitForTimeout(250); o = await order();
    ok(o.at(-1) === ids[0], 'Ctrl+Shift+]: 맨 앞');
    await p.keyboard.press('Control+BracketLeft'); await p.waitForTimeout(250); o = await order();
    ok(o.indexOf(ids[0]) === o.length - 2, 'Ctrl+[: 한 칸 뒤로');
    await p.keyboard.press('Control+Shift+BracketLeft'); await p.waitForTimeout(250); o = await order();
    ok(o[0] === ids[0], 'Ctrl+Shift+[: 맨 뒤'); }

  // ── 6) 양식 페이지(잠긴 양식 글 있는 쪽, 1번 쪽은 위에서 덮어씀): 잠긴 것은 안 잠긴 게 없을 때만 ──
  { await p.evaluate(() => { const P = Revival.getProject(); const pg = P.pages.slice(1).find(x => x.objects.some(o => o.locked && o.kind === 'text' && !o.hidden && !o.unplaced)); Revival.go(pg.id); }); await p.waitForTimeout(400);
    await p.evaluate(() => Revival.makeObject('text')); await p.waitForTimeout(300); await p.keyboard.type('mine'); await p.keyboard.press('Escape'); await p.waitForTimeout(300); await p.evaluate(() => Revival.selectOne(null));
    const pg = await objs(p), mine = pg.at(-1), st = await p.evaluate(() => { const r = document.querySelector('#stageHost .rv-stage').getBoundingClientRect(); return { l: r.left, t: r.top, r: r.right, b: r.bottom }; });
    await drag(p, st.l - 20, st.t - 20, st.r + 20, st.b + 20); let s = await sel(p); const byId = new Map(pg.map(o => [o.id, o]));
    ok(s.includes(mine.id) && s.every(id => !byId.get(id).locked) && /잠긴 개체 \d+개 뺌/.test(await toast(p)), '양식 페이지 전체 끌기: 안 잠긴 것만, 잠긴 양식 글은 뺌', s.length + '개 ' + await toast(p));
    const lk = pg.find(o => o.locked && o.kind === 'text' && !o.hidden && !o.unplaced), r = await rectOf(p, lk.id); await p.evaluate(() => Revival.selectOne(null));
    await drag(p, r.l - 6, r.t - 6, r.r + 6, r.b + 6); s = await sel(p);
    ok(s.includes(lk.id), '잠긴 양식 글만 감싸면 그것을 고름(색 바꾸기 등)', JSON.stringify(s.map(id => byId.get(id)?.kind + (byId.get(id)?.locked ? 'L' : '')))); }

  // ── 7) 그림 자동 줄이기 (1번 쪽 = 위에서 비운 쪽, 목차 쪽 첫 안내가 안내를 덮지 않게) ──
  await p.evaluate(() => Revival.go(Revival.getProject().pages[0].id)); await p.waitForTimeout(400); await blank(p, []);
  const mk = (w, h, type, alpha, q) => p.evaluate(async ([w, h, type, alpha, q]) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d');
    const im = g.createImageData(w, h); let s = 7; for (let i = 0; i < im.data.length; i += 4) { s = (s * 1103515245 + 12345) & 0x7fffffff; const v = (i / 4 % w) * 255 / w; im.data[i] = v; im.data[i + 1] = (s >> 8) & 255; im.data[i + 2] = 255 - v; im.data[i + 3] = alpha && (i / 4) % 7 === 0 ? 120 : 255; }
    g.putImageData(im, 0, 0); const bl = await new Promise(r => c.toBlob(r, type, q)); const u8 = new Uint8Array(await bl.arrayBuffer()); let bin = ''; for (let i = 0; i < u8.length; i += 32768) bin += String.fromCharCode(...u8.subarray(i, i + 32768)); return btoa(bin); }, [w, h, type, alpha, q]);
  const put = async (name, mime, b64) => { await p.evaluate(() => Revival.selectOne(null)); await p.setInputFiles('#mediaInput', { name, mimeType: mime, buffer: Buffer.from(b64, 'base64') }); await p.waitForTimeout(2500);
    return p.evaluate(() => { const o = Revival.getCurrentPage().objects.filter(o => o.kind === 'image').at(-1); const src = window.__MALFOY_MEDIA?.[o?.media?.assetRef] || ''; return new Promise(r => { const im = new Image(); im.onload = () => r({ name: o.media.name, type: src.slice(5, src.indexOf(';')), w: im.naturalWidth, h: im.naturalHeight, kb: Math.round(src.length * 3 / 4 / 1024) }); im.onerror = () => r({ err: 1, name: o?.media?.name }); im.src = src; }); }); };
  { const big = await mk(4000, 3000, 'image/jpeg', false, .95); const r = await put('사진.jpg', 'image/jpeg', big); const t = await toast(p);
    ok(r.type === 'image/jpeg' && r.w === 2560 && r.h === 1920 && r.kb < big.length * 3 / 4 / 1024, '큰 JPEG 4000×3000 → 2560×1920 JPEG, 더 작게', JSON.stringify(r) + ' 원본 ' + Math.round(big.length * 3 / 4 / 1024) + 'KB');
    ok(/큰 그림 줄임 .+ → .+ \(4000×3000 → 2560×1920\)/.test(t), '안내: 줄인 크기·용량', t); }
  { const png = await mk(3000, 2000, 'image/png', true); const r = await put('투명.png', 'image/png', png);
    ok(r.type === 'image/png' && r.w === 2560 && r.h === 1707 && /\.png$/.test(r.name), '투명 PNG 3000×2000 → 2560 PNG 그대로(투명 유지)', JSON.stringify(r)); }
  { const small = await mk(400, 300, 'image/png', false); const r = await put('작은.png', 'image/png', small);
    const same = await p.evaluate(b64 => { const o = Revival.getCurrentPage().objects.filter(o => o.kind === 'image').at(-1); return window.__MALFOY_MEDIA[o.media.assetRef] === 'data:image/png;base64,' + b64; }, small);
    ok(same && r.w === 400 && r.name === '작은.png', '작은 PNG: 손대지 않음(바이트 같음)', JSON.stringify(r)); }
  { // 24비트 BMP 300×200 → PNG
    const W = 300, H = 200, row = Math.ceil(W * 3 / 4) * 4, size = 54 + row * H, bmp = Buffer.alloc(size); bmp.write('BM', 0); bmp.writeUInt32LE(size, 2); bmp.writeUInt32LE(54, 10); bmp.writeUInt32LE(40, 14); bmp.writeInt32LE(W, 18); bmp.writeInt32LE(H, 22); bmp.writeUInt16LE(1, 26); bmp.writeUInt16LE(24, 28); bmp.writeUInt32LE(row * H, 34);
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = 54 + y * row + x * 3; bmp[i] = x % 256; bmp[i + 1] = y % 256; bmp[i + 2] = 128; }
    const r = await put('그림.bmp', 'image/bmp', bmp.toString('base64'));
    ok(r.type === 'image/png' && r.w === 300 && /\.png$/.test(r.name) && r.kb < size / 1024, 'BMP → PNG(크기 그대로, 용량 줄임)', JSON.stringify(r)); }
  { const big = await mk(3200, 1800, 'image/png', false); const before = (await objs(p)).filter(o => o.kind === 'image').length; await p.evaluate(() => Revival.selectOne(null)); await p.waitForTimeout(150);
    await p.evaluate(b64 => { const u8 = Uint8Array.from(atob(b64), c => c.charCodeAt(0)); const f = new File([u8], 'image.png', { type: 'image/png' }); const dt = new DataTransfer(); dt.items.add(f);
      document.body.dispatchEvent(new ClipboardEvent('paste', { clipboardData: dt, bubbles: true, cancelable: true })); }, big); await p.waitForTimeout(3000);
    const o = (await objs(p)).filter(o => o.kind === 'image'); const t = await toast(p);
    const r = await p.evaluate(() => { const o = Revival.getCurrentPage().objects.filter(o => o.kind === 'image').at(-1); const s = window.__MALFOY_MEDIA[o.media.assetRef]; return new Promise(r => { const im = new Image(); im.onload = () => r(im.naturalWidth); im.src = s; }); });
    ok(o.length === before + 1 && r === 2560 && /붙여넣었습니다 · .*큰 그림 줄임/.test(t), 'Ctrl+V 캡처 그림도 줄임 + 안내 한 줄', r + ' ' + t); }

  ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs));
  await b.close();
  console.log(`== ${pass}/${pass + fail} 통과`); process.exit(fail ? 1 : 0);
})().catch(e => { console.log('FAIL 예외 ' + e.message); console.log(`== ${pass}/${pass + fail + 1} 통과`); process.exit(1); });
