"""PageCraft v12.71.0 — 편집 도구와 양식 검색 · 그래프 데이터 선택 · 문서 점검
기준: v12.70.0 Lite.
 1) 번호·흐름도·표·글상자  2) 편집 도구  3) 자료 선택·양식 찾기
Usage: python3 -I patch/patch_v12710.py <PageCraft_v12.70.0_Lite.html> <out.html>"""
import sys
src, out = sys.argv[1], sys.argv[2]
html = open(src, encoding='utf-8').read()
def R(old, new, n=1):
    global html
    c = html.count(old); assert c == n, f'expected {n} got {c}: {old[:80]!r}'
    html = html.replace(old, new)
def cut(a, b):
    """a로 시작해 b로 끝나는 유일한 구간을 잘라 돌려줌(제거)"""
    global html
    assert html.count(a) == 1, ('start', a[:60]); i = html.index(a)
    j = html.index(b, i) + len(b); seg = html[i:j]; html = html[:i] + html[j:]; return seg, i
assert "BUILD_VERSION='PageCraft v12.70.0 · 사용법 메뉴·앱 안 설명서·글상자 단추·빈 페이지 시작 안내·임시저장 바로 복구·새 문서 양식'" in html, 'needs v12.70.0'
assert 'pc-v12710' not in html, 'already patched'

# ── 1) 변경 ──────────────────────────────────────────────
from pathlib import Path
def part(name):
    return (Path(__file__).parent/'v12710'/name).read_text(encoding='utf-8')
def before(anchor,content):
    R(anchor,content+'\n'+anchor)
def after(anchor,content):
    R(anchor,anchor+'\n'+content)
# 흐름도가 남아 있을 때만 선택 복원. 삭제한 단계의 id를 잡고 있지 않게 한다.
R('st.project=previous;st.selected.clear();saveLocal();', '''const held=flowTarget()?.id,node=st.flowNode;
 st.project=previous;st.selected.clear();
 const flow=held&&current().objects.find(o=>o.id===held&&o.kind==='flow'&&!o.hidden&&!o.unplaced);
 if(flow){st.selected.add(held);st.flowNode=node&&flow.flow.nodes.some(n=>n.id===node.nodeId)?node:null;}
 saveLocal();''')
# 새 양식의 오른쪽 아래 원본 번호만 표시. 기존 저장 문서는 그냥 두며 수동 입력하면 자동 번호에서 제외.
before('function mutate(fn,{render=true,history=true}={}){',r'''/*pc-v12710*/
function pcMarkFoot(p){
 for(const o of p.objects){
  if(o.kind!=='text'||o.x<900||o.y<730||o.textHtml)continue;
  if(o.role==='template-text'&&/^\d{2}$/.test(o.text))o.pcNumber='single';
  if(o.role==='renewal-item'&&/^\d{2} \/ 10$/.test(o.text))o.pcNumber='total';
 }
}
function pcRefreshNumbers(){
 const pages=st.project.pages,digit=n=>String(n).padStart(2,'0');
 pages.forEach((p,i)=>{for(const o of p.objects)if(o.pcNumber&&o.kind==='text'){
  if(!['template-text','renewal-item'].includes(o.role)){delete o.pcNumber;continue;}
  o.text=digit(i+1)+(o.pcNumber==='total'?' / '+digit(pages.length):'');
 }});
}''')
R('applyRecommendedFonts(page);made.push(page);','applyRecommendedFonts(page);pcMarkFoot(page);made.push(page);')
R('st.project.pages[st.project.pages.findIndex(p=>p.id===old.id)]=page;',"""if(st.templateChangeMode==='reset')pcMarkFoot(page);
   st.project.pages[st.project.pages.findIndex(p=>p.id===old.id)]=page;""")
R("try{fn();const excess=window.RNavigationCore.excess", "try{fn();pcRefreshNumbers();const excess=window.RNavigationCore.excess")
before('target.text=text;target.textHtml=html;', 'if(target.pcNumber&&text.trim()!==target.text)delete target.pcNumber;')
# 표가 자동으로 커졌을 때만 수동으로 정한 최소 높이와 자동 결과를 저장
R(""" const want=base.map((p,i)=>{const a=p/100*o.h;return nat[i]>a+1.5?nat[i]:a;}),H=want.reduce((s,x)=>s+x,0);
 return H>o.h+1?{h:Math.ceil(H),rows:want.map(x=>x/H*100)}:null;""",""" const saved=o.table.autoRows, floors=saved?.min;
 const valid=Array.isArray(floors)&&floors.length===base.length&&floors.every((v,i)=>Number.isFinite(v)&&v>0&&v<=base[i]*o.h/100+0.01&&Math.abs(base[i]-saved.rows?.[i])<0.001)&&saved.h===o.h;
 const min=valid?floors:base.map(v=>v*o.h/100);
 const want=min.map((v,i)=>nat[i]>v+1.5?nat[i]:v),sum=want.reduce((s,x)=>s+x,0);
 const h=Math.ceil(sum-0.00001),rows=want.map(x=>x/sum*100);
 if(!valid&&sum<=o.h+1||h===o.h&&rows.every((x,i)=>Math.abs(x-base[i])<.001))return null;
 return {h,rows,min:want.some((v,i)=>v>min[i]+1)?min:null};""")
R('o.h=f.h;o.table.rowHeights=f.rows;saveLocal();renderAll();pcTableGrowNote(obj(id),oldH);',"""o.h=f.h;o.table.rowHeights=f.rows;
 if(f.min)o.table.autoRows={h:f.h,rows:f.rows.slice(),min:f.min};else delete o.table.autoRows;
 saveLocal();renderAll();if(f.h>oldH)pcTableGrowNote(obj(id),oldH);""")
after('c.table.rowHeights=normalizeSizes(c.table.rowHeights,rows);',"""  const auto=c.table.autoRows;
  if(auto&&(auto.h!==c.h||!Array.isArray(auto.rows)||auto.rows.length!==rows||!auto.rows.every((v,i)=>Number.isFinite(v)&&Math.abs(v-c.table.rowHeights[i])<.001)))delete c.table.autoRows;""")
# 인쇄 크기를 설정할 때 기존 인라인 배경과 테마 변수를 보존
R("stage.style.cssText='width:1120px;height:792px;translate:none;';", "Object.assign(stage.style,{width:'1120px',height:'792px',translate:'none'});")
# 미디어가 비어 있을 때 양식 안내 영역 유지
R("clone.querySelectorAll('.rv-media-placeholder,.rv-video-cover-label,video,audio')","clone.querySelectorAll('.rv-video-cover-label,video,audio')")
R("!t.parentElement?.closest('svg,style'))texts.push(t)", "!t.parentElement?.closest('svg,style,.rv-media-placeholder'))texts.push(t)")
R("o.kind==='audio'){decor=false;const src=", "o.kind==='audio'){decor=!!el.querySelector('.rv-media-placeholder');const src=")

# 원형/도넛 수치색(흰색)을 범례 글자에 그대로 쓰면 흰 종이에서 보이지 않음
R("...base,chartColors:colors,showLegend:true,legendPos:'r'", "...base,legendColor:hexOf(texts.find(t=>labels.some(l=>l&&t.textContent.includes(l)))?.getAttribute('fill'),'233D57'),chartColors:colors,showLegend:true,legendPos:'r'")
# 서식은 개체 클립보드와 분리한다.
before('#quickBar.rv-multi-quickbar{border-color:',part('tools.css'))
before('function cloneObject(){',part('tools.js'))
before("doc.querySelector('#templateDialog')?.removeAttribute('open');","doc.querySelectorAll('.pc-tools').forEach(x=>x.remove());")
before("button('equalSize','크기 같게'", """...(pcTextSet().length?[button('pcStyle','서식','선택한 글상자와 도형의 서식 일괄 변경')]:[]),""")
before("controls.push('<button data-action=\"link\">⛓ 연결</button>');","""if(['text','shape'].includes(o.kind))controls.push('<button data-action="pcStyle" title="서식 복사 · 붙여넣기 · 글자 맞춤">서식</button>');""")
before("case 'undo':undo();break;case 'redo':", """case 'pcStyle':pcStylePanel();break;""")
before("if(e.ctrlKey||e.metaKey){const k=e.key.toLowerCase();if(k==='c'){if(copySelectedObjects())", """if((e.ctrlKey||e.metaKey)&&e.altKey&&!e.shiftKey&&!e.getModifierState?.('AltGraph')&&['KeyC','KeyV'].includes(e.code)&&!document.querySelector('dialog[open]')){
 e.preventDefault();if(!e.repeat)(e.code==='KeyC'?pcBrushCopy:pcBrushApply)();return;
 }""")
before("{keys:'Ctrl+D',when:'개체 선택'", """{keys:'Ctrl+Alt+C / Ctrl+Alt+V',when:'글상자·도형 선택',does:'서식 복사 / 적용',where:'pcKeyEditor'}, """)
R("does:'복제',where:'pcKeyEditor',act:'copyObject'","does:'복제 · 옮긴 거리만큼 반복',where:'pcKeyEditor',act:'copyObject'")
# 복제 이동 거리와 그룹 보존
R("""const members=anchor.groupId?selected().filter(o=>o.groupId===anchor.groupId):[];
 const originals=members.length>1?members:[anchor];""","""const originals=selected();
 const last=pcDuplicate,first=originals[0];
 const repeat=last&&last.page===current().id&&last.ids.length===originals.length&&originals.every((o,i)=>o.id===last.ids[i]);
 let dx=repeat?first.x-last.x:22,dy=repeat?first.y-last.y:22;
 dx=M.clamp(dx,-Math.min(...originals.map(o=>o.x)),M.W-Math.max(...originals.map(o=>o.x+o.w)));
 dy=M.clamp(dy,-Math.min(...originals.map(o=>o.y)),M.H-Math.max(...originals.map(o=>o.y+o.h)));
 if(!dx&&!dy&&repeat)return status('반복할 공간이 없습니다. 복제본을 다른 위치로 옮기세요.');""")
R("const newGroup=originals.length>1?M.uid('group'):null;", "const newGroups=new Map(originals.filter(o=>o.groupId).map(o=>[o.groupId,M.uid('group')]));")
R("copy.x=M.clamp(o.x+22,0,M.W-o.w);copy.y=M.clamp(o.y+22,0,M.H-o.h);","copy.x=o.x+dx;copy.y=o.y+dy;")
R("copy.groupId=newGroup;copy.parentId=ids.get(o.parentId)||null;","copy.groupId=newGroups.get(o.groupId)||null;copy.parentId=ids.get(o.parentId)||null;")
R('mutate(()=>{current().objects.push(...copies);st.selected=new Set(copies.map(c=>c.id))});','''if(mutate(()=>{current().objects.push(...copies);st.selected=new Set(copies.map(c=>c.id))}))
  pcDuplicate={page:current().id,ids:copies.map(o=>o.id),x:first.x,y:first.y};''')
before("let best=null;\n  for(const c of cands){const d=c.pos-own[c.src];","cands.push(...pcGap(box,others,ax));")
R("if(best.kind!=='page'){","if(best.kind==='gap')targets=best.targets;else if(best.kind!=='page'){")
R("res[ax+'Info']={kind:best.kind,src:best.src,targets};","res[ax+'Info']={kind:best.kind,src:best.src,targets,gap:best.gap};")
after("for(const [ax,pos,info] of parts){","  if(info.kind==='gap'){pcGapLines(wrap,box,ax,info,z);continue;}")

R("case 'text':o.text=String(value);o.textHtml=null;break;", "case 'text':delete o.pcNumber;o.text=String(value);o.textHtml=null;if(!o.style.pcFit)o.style.pcFit='on';break;")
before('target.text=text;target.textHtml=html;',"""if(target.text!==text&&!target.style.pcFit)target.style.pcFit='on';""")
R("for(const e of scope.querySelectorAll('.rv-object.rv-text')){", "for(const e of scope.querySelectorAll('.rv-object.rv-text,.rv-object.rv-shape')){")
before("if(!o||o.role!=='template-text'||o.style.fontManual||o.textHtml)continue;","""if(o?.style.pcFit){const el=e.querySelector('.rv-text-content');if(el)pcFitEdited(el,o);continue;}""")
before('<button class="inspect-button" data-action="swapLayout">','<button class="inspect-button" data-action="pcReview">문서 점검</button>')
before("case 'pcStyle':pcStylePanel();break;","case 'pcReview':pcReview();break;")

before('.rv-chart-paste summary{',part('chart.css'))
start=html.index('function pcChartPaste(raw){')
R(html[start:html.index('// Ctrl+V on a selected table/chart:',start)],part('chart.js')+part('xlsx.js'))
before("case 'pcReview':pcReview();break;","case 'pcColumns':pcPickColumns();break;case 'pcExcel':pcLoadSheet();break;")
before("if(['text','shape','chart','image','video'].includes(o.kind))controls.push", """if(o.kind==='chart'||o.kind==='table')controls.push('<button data-action="pcColumns" title="기준 항목 및 수치 열 선택">'+(o.kind==='chart'?'열 선택':'그래프로')+'</button>');
 if(o.kind==='chart')controls.push('<button data-action="pcExcel" title="엑셀 통합 문서에서 시트와 범위 선택">엑셀</button>');""")
R("html+=accordion('chart','그래프 전용 편집',dropdown(", """html+=accordion('chart','그래프 전용 편집','<div class="inspect-actions"><button class="inspect-button" data-action="pcColumns">열 선택</button><button class="inspect-button" data-action="pcExcel">엑셀 파일</button></div>'+dropdown(""")
before("const img=pcClipImage(dt);","""const book=dt?.files?.[0];if(book&&/\\.xlsx$/i.test(book.name)&&!st.editing){e.preventDefault();e.stopImmediatePropagation();const to=pcGridPasteTarget();pcExcel(book,to?.kind==='chart'?to:null);return;}""")
before("c.chart=d;","""if(d.pcSource){
   const q=d.pcSource,grid=q.rows;
   if(!Array.isArray(grid)||!grid.length||grid.length>32||!Array.isArray(grid[0])||grid[0].length>64||grid[0].length<2||grid.some(row=>!Array.isArray(row)||row.length!==grid[0].length||row.some(v=>typeof v!=='string'||v.length>1000))||!Number.isInteger(q.x)||q.x<0||q.x>=grid[0].length||!Array.isArray(q.ys)||q.ys.length>6||!q.ys.every(n=>Number.isInteger(n)&&n>=0&&n<grid[0].length))delete d.pcSource;
  }""")

before('<button class="close-x" data-action="closeTemplates"', '''<div class="pc-library"><input type="search" id="pcTplSearch" aria-label="양식 검색" placeholder="양식 검색" autocomplete="off"><select id="pcTplScope" aria-label="양식 필터"><option value="all">전체</option><option value="stars">즐겨찾기</option><option value="recent">최근 사용</option></select><button type="button" id="pcStar" title="마지막으로 선택한 양식을 즐겨찾기에 등록하거나 해제" disabled>☆ 즐겨찾기</button></div>''')
before('#templateDialog .template-name{color:',part('library.css'))
before("st.pendingTemplates=[];st.category='전체';st.templatePreviewThemeId=current().themeId;", "$('#pcTplSearch').value='';$('#pcTplScope').value='all';")
after("btn.dataset.template=String(t.id);","btn.dataset.keywords=[t.id,t.name,t.category,t.description||''].join(' ').toLowerCase();")
before("requestAnimationFrame(()=>scaleTemplatePreviews(light?",'pcLibraryFilter();')
R("if(!okay)return;\n $('#templateDialog').close();","if(!okay)return;\n pcRemember(ids);$('#templateDialog').close();")
before("initProject();install();const editorPrint=",part('library.js'))
before("for(const e of scope.querySelectorAll('.rv-object.rv-text,.rv-object.rv-shape')){","const byId=new Map(docPage.objects.map(o=>[o.id,o]));")
R("const o=docPage.objects.find(x=>x.id===e.dataset.objectId);","const o=byId.get(e.dataset.objectId);")

R('Used only for offline PowerPoint export','Used for offline workbook import and PowerPoint export')
R('첫 열은 항목 이름, 오른쪽 열은 숫자입니다(계열 최대 6개).','기준 열과 숫자 열(최대 6개)을 [열 선택]에서 바꿉니다.',2)
R('첫 줄이 글자면 계열 이름이 됩니다.','첫 줄은 제목으로 쓸 수 있습니다.',2)

# 작은 화면은 기존 더보기로 보낸다. 넓은 화면에서는 바로 쓴다.
before("for(const sel of QB_MORE_SELECTORS[multi?'multi':'single'])","""if(innerWidth<=1200)for(const item of payload.querySelectorAll('[data-action=pcStyle]')){item.classList.add('rv-qb-extra');n++;}""")
R('양식 변경 61종 목차 타임라인 순환','양식 변경 검색 즐겨찾기 최근 사용 문서 점검 61종 목차 타임라인 순환')
after('<li>양식은 표지·목차·그래프·표·타임라인·순환 단계 등 61종입니다.</li>',"""   <li>이름·설명으로 양식을 검색하세요.<br>양식을 고르고 <b>[☆ 즐겨찾기]</b>를 누르면 이 브라우저에 저장됩니다.<br>위 목록에서 즐겨찾기와 최근 사용한 양식을 다시 찾을 수 있습니다.</li>
   <li>새 양식의 자동 쪽 번호는 순서에 맞춰 바뀝니다.<br>직접 번호를 고치면 입력한 글자가 유지됩니다.</li>
   <li>페이지 설정에서 <b>[문서 점검]</b>을 누르세요.<br>글자 잘림·영역 이탈·미배치·예시와 같은 문구를 찾고, 결과를 누르면 해당 위치로 이동합니다.</li>""")
R('글상자 편집 굵게 밑줄 맞춤 정렬 기호 특수문자','글상자 편집 서식 복사 일괄 변경 자동 축소 반복 복제 간격 굵게 밑줄 맞춤 정렬 기호 특수문자')
before('<li>글자 일부만 선택해 굵게·밑줄',"""<li>글상자나 도형을 고른 뒤 <kbd>Ctrl+Alt+C</kbd>로 서식을 복사하세요.<br>대상을 하나 이상 고른 뒤 <kbd>Ctrl+Alt+V</kbd>로 적용하세요.</li>
   <li>간편바의 <b>[서식]</b>으로 크기·글꼴·색을 한꺼번에 바꿉니다.<br>좁은 화면은 [더보기]에서 찾으세요.<br>글을 고쳐 상자에 넘치면 글자 크기를 줄여 보여 줍니다.<br>[글자 맞춤]에서 지정 크기를 유지할 수 있습니다.</li>
   <li><kbd>Ctrl+D</kbd>로 복제한 뒤 원하는 위치로 옮기세요.<br>다시 <kbd>Ctrl+D</kbd>를 누르면 같은 거리로 복제합니다.<br>같은 줄에서 이웃 개체와 간격이 맞으면 간격이 표시됩니다.</li>""")
R('칸 글이 늘면 다른 줄은 그대로 두고 표 높이만 자동으로 늘어납니다','칸의 글이 길어지면 그 줄이 늘어납니다.<br>글을 지우면 늘어난 줄이 원래 높이까지 줄어듭니다')
R("kw:'그래프 차트 수치 데이터 엑셀 붙여넣기", "kw:'그래프 차트 수치 데이터 엑셀 xlsx 파일 시트 제목 기준 열 선택 X축 Y축 붙여넣기")
R('하면 수치가 바로 들어갑니다.<br>간편바', '하면 간단한 표는 바로 반영하고, 기준이 여러 개면 열 선택 창을 엽니다.<br>간편바')
before('<li>업무 흐름도 칸은 <kbd>Enter</kbd>',"""<li>그래프의 <b>[엑셀]</b>로 .xlsx 파일을 열고 시트와 행 범위를 고르세요.<br>빈 화면에 파일을 끌어 놓으면 새 그래프를 만듭니다.</li>
   <li><b>[열 선택]</b>에서 첫 행의 제목 여부, 기준 항목과 비교할 숫자 열을 고르세요.<br>미리보기를 확인하고 <b>[그래프 적용]</b>을 누르세요.<br>빈 곳에 붙여넣은 표는 <b>[그래프로]</b>로 바꿀 수 있습니다.</li>
   <li>선택한 열의 원본이 문서에 들어갑니다.<br>다른 열도 저장하려면 체크하세요.<br>다시 적용하면 직접 편집한 그래프 값이 바뀝니다.</li>""")

after('function replaceProject(next,{save=true}={}){',' pcSessionSources.clear();')

# 첫 표시가 렌더링 대기 시간 때문에 한 프레임 더 흐린 상태로 남지 않도록 시작점을 지정한다.
before("if(!was||!bar.animate||matchMedia('(prefers-reduced-motion: reduce)').matches)return;", """if(!was&&bar.getAnimations&&document.timeline?.currentTime!=null&&!matchMedia('(prefers-reduced-motion: reduce)').matches){
  for(const a of bar.getAnimations())if(a.startTime==null&&['opacity','transform'].includes(a.transitionProperty))a.startTime=document.timeline.currentTime;
 }""")
# 원본 쪽 번호를 클릭 후 수정 없이 편집을 마쳐도 서식용 HTML에 지난 번호가 남지 않는다.
R('if(target.pcNumber&&text.trim()!==target.text)delete target.pcNumber;', 'if(target.pcNumber&&text!==target.text)delete target.pcNumber;')
R('target.text=text;target.textHtml=html;', 'target.text=text;target.textHtml=target.pcNumber&&html===text?null:html;')
R("o.text=digit(i+1)+(o.pcNumber==='total'?' / '+digit(pages.length):'');","""const next=digit(i+1)+(o.pcNumber==='total'?' / '+digit(pages.length):'');
  if(next!==o.text&&o.textHtml){
   const t=document.createElement('template');t.innerHTML=cleanRichHTML(o.textHtml);
   const it=document.createTreeWalker(t.content,NodeFilter.SHOW_TEXT);
   let first=true;
   for(let n=it.nextNode();n;n=it.nextNode()){n.data=first?next:'';first=false;}
   o.textHtml=first?null:t.innerHTML;
  }
  o.text=next;""")

# 파이 그래프 비율에는 원본 수량 단위를 쓰지 않는다. 혼합 그래프의 선과 오른쪽 축에는 같은 서식을 준다.
R("showPercent:showValue&&d.pieLabel==='percent',holeSize:", "showPercent:showValue&&d.pieLabel==='percent',dataLabelFormatCode:d.pieLabel==='percent'?'0%':fmt,holeSize:")
R("secondaryValAxis:true,secondaryCatAxis:true,lineSize:2.5", "secondaryValAxis:true,secondaryCatAxis:true,dataLabelFormatCode:f2,lineSize:2.5")

# ── 버전 문자열(BUILD_VERSION·하단 서명. <title>은 v12.46부터 문서 제목이라 안 건드림) ──
R("const BUILD_VERSION='PageCraft v12.70.0 · 사용법 메뉴·앱 안 설명서·글상자 단추·빈 페이지 시작 안내·임시저장 바로 복구·새 문서 양식';", "const BUILD_VERSION='PageCraft v12.71.0 · 편집 도구와 양식 검색 · 그래프 데이터 선택 · 문서 점검';")
R('Jungmin Jo · PageCraft v12.70.0</span>', 'Jungmin Jo · PageCraft v12.71.0</span>')
open(out, 'w', encoding='utf-8').write(html); print('patched', out, len(html))
