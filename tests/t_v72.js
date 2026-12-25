// v12.72.0 시험(노드 Playwright): node tests/t_v72.js <PageCraft_v12.72.0_Lite.html>
// work/v12.71 브랜치의 t_v71.js를 옮김(두 갈래 v12.71.0 합침)
// 편집 도구와 양식 검색 · 그래프 데이터 선택 · 문서 점검
const { chromium } = require('playwright'); const path = require('path');
let pass = 0, fail = 0;
const ok = (c, m, x = '') => { c ? pass++ : fail++; console.log((c ? 'PASS ' : 'FAIL ') + m + ' ' + (x || '')); };
const file = path.resolve(process.argv[2]);
async function open(f, vp = { width: 1500, height: 950 }) {
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: vp, acceptDownloads: true });
  await ctx.grantPermissions(['clipboard-read', 'clipboard-write']);
  const p = await ctx.newPage(); p.errs = []; p.on('pageerror', e => p.errs.push(e.stack)); p.on('dialog', d => d.accept());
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
  p.setDefaultTimeout(20000);
  const cur=()=>p.evaluate(()=>Revival.getCurrentPage());
  const one=async id=>{await p.evaluate(id=>{document.activeElement?.blur();Revival.selectOne(id);},id);};
  const add=async k=>{await p.evaluate(k=>Revival.makeObject(k),k);await p.keyboard.press('Escape');const o=(await cur()).objects.at(-1);await one(o.id);return o;};
  const paste=s=>p.evaluate(text=>{const dt=new DataTransfer();dt.setData('text/plain',text);document.body.dispatchEvent(new ClipboardEvent('paste',{clipboardData:dt,bubbles:true,cancelable:true}));},s);
  const quick=a=>p.locator('#quickBar [data-action='+a+']').first();
  const apply=()=>p.click('.pc-tools[open] [type=submit]');
  await p.click('[data-action=new]');await p.waitForSelector('#templateDialog[open] .template-option');
  const cards=p.locator('#templateGrid [data-template]:visible');
  ok(await cards.count()===61,'양식 61종');
  await p.fill('#pcTplSearch','그래프');
  const n=await cards.count();ok(n>0&&n<61,'그래프 검색',n);
  await p.click('#templateGrid [data-template="111"]');await p.click('#pcStar');
  await p.fill('#pcTplSearch','');await p.selectOption('#pcTplScope','stars');
  ok(await cards.count()===1,'즐겨찾기 필터');
  await p.click('#confirmTemplate');await p.waitForSelector('#templateDialog',{state:'hidden'});
  await p.locator('[data-action=addPage]:visible').first().click();await p.selectOption('#pcTplScope','recent');
  ok(await cards.count()===1,'최근 사용한 양식');
  await p.click('[data-action=closeTemplates]');
  const part=await cur();ok(part.objects.some(o=>o.pcNumber&&o.text==="01"),"첫 페이지 양식 자동 번호");
  const foot=part.objects.find(o=>o.pcNumber);
  await one(foot.id);await p.keyboard.press('F2');await p.keyboard.press('Escape');
  await p.evaluate(()=>Revival.clonePage());
  ok((await cur()).objects.some(o=>o.pcNumber&&o.text==='02')&&await p.evaluate(()=>[...document.querySelectorAll('#stageHost .rv-text-content')].some(x=>x.textContent==='02')),'편집만 한 번호는 페이지 복제 후에도 갱신');
  await p.evaluate(()=>Revival.deleteCurrentPage());
  await p.evaluate(id=>Revival.go(id),part.id);
  const c=await add('chart');
  const chart=async()=> (await cur()).objects.find(o=>o.id===c.id).chart;
  ok(await quick('pcColumns').isVisible()&&await quick('pcExcel').isVisible(),'열 선택·엑셀 단추');
  await paste('월\t접수\n1월\t1,042건\n2월\t976건');
  let v=await chart();
  ok(v.values.join()==='1042,976'&&v.type===c.chart.type&&v.numSuffix==='건','간단한 표 바로 적용·종류 유지');
  await paste('법원\t월\t접수\t처리\n가\t1월\t100\t92\n나\t2월\t150\t132\n합계\t합계\t250\t224');
  ok(await p.inputValue('#pcX')==='1'&&await p.isChecked('#pcHeaders'),'여러 항목에서 기준 열·제목 추천');
  await p.selectOption('#pcX','0');await p.uncheck('#pcY input[value="2"]');
  ok(await p.locator('#pcPreview svg').count()===1,'그래프 미리보기',await p.textContent('#pcDataMessage'));
  await apply();v=await chart();
  ok(v.labels.join()==='가,나'&&v.series.length===1&&v.values.join()==='92,132','열 변경·합계 제외');
  ok(v.pcSource.rows[0].join()==='법원,처리','선택하지 않은 열 저장 제외');
  await quick('pcColumns').click();ok(await p.inputValue('#pcX')==='0'&&await p.locator('#pcY :checked').count()===1,'선택한 열 기억');
  await p.selectOption('#pcX','1');await apply();
  ok((await chart()).labels.join()==='1월,2월','원본에서 기준 열 변경');
  await p.keyboard.press('Control+z');ok((await chart()).labels.join()==='가,나','열 적용 취소');
  await one(c.id);
  const raw=await p.evaluate(async()=>{
   const z=new JSZip();
   z.file('xl/workbook.xml','<workbook xmlns:r="r"><sheets><sheet name="안내" r:id="a"/><sheet name="집계" r:id="b"/></sheets></workbook>');
   z.file('xl/_rels/workbook.xml.rels','<Relationships><Relationship Id="a" Target="worksheets/sheet1.xml"/><Relationship Id="b" Target="/xl/worksheets/sheet2.xml"/></Relationships>');
   z.file('xl/worksheets/sheet1.xml','<worksheet><sheetData/></worksheet>');
   z.file('xl/worksheets/sheet2.xml','<worksheet><sheetData><row><c r="A2" t="inlineStr"><is><t>법원</t></is></c><c r="B2" t="inlineStr"><is><t>건수</t></is></c></row><row><c r="A3" t="inlineStr"><is><t>가</t></is></c><c r="B3"><v>105</v></c></row></sheetData></worksheet>');
   return z.generateAsync({type:'base64'});
  });
  const [fc]=await Promise.all([p.waitForEvent('filechooser'),quick('pcExcel').click()]);
  await fc.setFiles({name:'월별.xlsx',mimeType:'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',buffer:Buffer.from(raw,'base64')});
  await p.selectOption('#pcSheet','1');await p.waitForSelector('#pcPreview svg');
  ok(await p.inputValue('#pcFirst')==='2'&&await p.locator('#pcSheet option').count()===2,'워크시트 전환 및 시작 행');
  await apply();ok((await chart()).values[0]===105,'두 번째 시트 반영');
  const table=await add('table');
  await paste('유형\t건수\n민사\t120\n형사\t86');
  await quick('pcColumns').click();
  if(await p.locator('.pc-tools[open]').count()){await p.fill('#pcLast','3');await p.press('#pcLast','Tab');await apply();}
  ok((await cur()).objects.find(o=>o.id===table.id)?.kind==='chart','표에서 그래프로 변환');
  await p.keyboard.press('Control+z');ok((await cur()).objects.find(o=>o.id===table.id)?.kind==='table','원래 표로 복원');
  const cell='#stageHost [data-object-id="'+table.id+'"] [data-table-row="1"][data-table-col="1"]';
  await one(table.id);
  const tab=async()=>(await cur()).objects.find(o=>o.id===table.id);
  const t0=await tab();
  await p.dblclick(cell);await p.keyboard.press('End');
  for(let i=0;i<6;i++){await p.keyboard.press('Enter');await p.keyboard.type('abc');}
  await p.keyboard.press('Escape');await p.waitForTimeout(300);
  const t1=await tab();
  ok(t1.h>t0.h&&!!t1.table.autoRows,'표 자동 높이·최솟값 저장',[t0.h,t1.h]);
  await p.dblclick(cell);await p.keyboard.press('Control+a');await p.keyboard.type('4');await p.keyboard.press('Escape');await p.waitForTimeout(300);
  const t2=await tab();
  ok(t2.h===t0.h&&!t2.table.autoRows,'글을 지우면 다시 최소 높이',[t0.h,t2.h]);
  await p.keyboard.press('Control+z');ok((await tab()).h===t1.h,'되돌리면 늘어난 표 복구');
  const a=await add('text'),b2=await add('shape');
  await one(a.id);await quick('pcStyle').click();
  await p.fill('.pc-tools [name=fontSize]','37');await p.selectOption('.pc-tools [name=fit]','on');await apply();
  const get=async id=>(await cur()).objects.find(o=>o.id===id);
  ok((await get(a.id)).style.fontSize===37&&(await get(a.id)).style.pcFit==='on','서식 크기·넘치면 축소');
  await one(a.id);await p.keyboard.press('Control+Alt+c');await one(b2.id);await p.keyboard.press('Control+Alt+v');
  ok((await get(b2.id)).style.fontSize===37,'서식 복사·붙여넣기');
  const pos=async()=>(await cur()).objects.at(-1);
  await one(b2.id);await p.keyboard.press('Control+d');await p.keyboard.press('ArrowRight');const prev=await pos();
  await p.keyboard.press('Control+d');const next=await pos();
  ok(next.id!==prev.id&&next.x-prev.x===prev.x-b2.x&&prev.x-b2.x>22,'반복 복제 이동량 반영',[b2.x,prev.x,next.x]);
  const long='검토할 내용이 길어집니다. '.repeat(35);
  await p.evaluate(({id,long})=>{const d=Revival.getProject(),o=d.pages[0].objects.find(o=>o.id===id);o.text=long;o.textHtml=null;o.w=215;o.h=48;o.style.pcFit='on';Revival.importProject(d);},{id:a.id,long});
  const px=await p.evaluate(id=>parseFloat(getComputedStyle(document.querySelector('#stageHost [data-object-id="'+id+'"] .rv-text-content')).fontSize),a.id);
  ok(px<37&&(await get(a.id)).style.fontSize===37,'화면 글자만 줄이고 원래 크기 보관',px);
  ok((await chart()).pcSource.rows[1][1]==='105','문서 불러온 뒤 자료 보존');
  await one(null);
  await p.evaluate(()=>document.querySelector('[data-action="pcReview"]').click());
  await p.waitForSelector('.pc-tools[open]');
  ok(await p.locator('.pc-result').count()>0,'문서 점검 결과');
  await p.locator('.pc-result').first().click();
  ok(await p.evaluate(()=>!!Revival.getSelected().length),'문제 위치로 이동');
  // 빈 페이지 위 고정된 세 개체로 실제 마우스 간격 안내와 다중 서식을 점검한다.
  await p.evaluate(id=>{
    const d=Revival.getProject(),q=d.pages[0],o=q.objects.find(o=>o.id===id);
    q.objects=[100,300,620].map((x,i)=>({...o,x,y:330,w:100,h:70,id:'test-shape-'+i,groupId:null,parentId:null,locked:false,z:10+i}));
    Revival.importProject(d);Revival.selectOne(null);
    const snap=document.querySelector('#rvSnapEnabled');if(!Revival.getSnapEnabled()&&snap)snap.click();
  },b2.id);
  await p.waitForTimeout(350);
  const box=await p.locator('#stageHost [data-object-id="test-shape-2"]').boundingBox();
  const center=box.x+box.width*.5,y=box.y+box.height*.5;
  await p.mouse.move(center,y);await p.mouse.down();await p.mouse.move(center-box.width*1.19,y,{steps:6});
  ok(await p.locator('#stageHost .pc-gap b').count()===2,'동일 간격 안내선 두 곳');
  await p.mouse.up();
  ok((await get('test-shape-2')).x===500,'같은 간격 맞춤',(await get('test-shape-2')).x);
  await one('test-shape-2');await p.keyboard.press('Control+a');await quick('pcStyle').click();
  await p.fill('.pc-tools [name=fontSize]','25');await apply();
  ok((await cur()).objects.every(o=>o.style.fontSize===25),'다중 서식 한 번에 변경');
  await p.keyboard.press('Control+z');ok((await cur()).objects.every(o=>o.style.fontSize===37),'일괄 변경 한 번에 취소');
  const flow=await add('flow');
  await p.keyboard.press('ArrowRight');await p.keyboard.press('Control+z');
  ok((await get(flow.id))?.x===flow.x&&await p.evaluate(id=>Revival.getSelected()[0]===id,flow.id),'흐름도 실행 취소 뒤 선택 유지');
  ok(!p.errs.length, '오류 없음', JSON.stringify(p.errs));
  await b.close();
  console.log(`== ${pass}/${pass + fail} 통과`); process.exit(fail ? 1 : 0);
})().catch(e => { console.log('FAIL 예외 ' + e.stack); console.log(`== ${pass}/${pass + fail + 1} 통과`); process.exit(1); });
