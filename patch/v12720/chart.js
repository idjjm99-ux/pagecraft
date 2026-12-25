// 통합 문서는 메모리에서만 열고, 선택한 표 범위만 그래프에 보관한다.
// 검증할 때 문서 전체가 복제되므로, 직전에 적용한 데이터와 같은지 확인한 뒤 메모리에서만 다시 쓴다.
const pcSessionSources=new Map(),pcUnstored=Symbol('pcUnstored');
const pcKinds={bar:'세로 막대',hbar:'가로 막대',line:'꺾은선',stack:'누적 막대',hstack:'가로 누적',combo:'막대 + 선',pie:'원형',donut:'도넛',gantt:'일정'};
const pcSum=v=>/^(총합계?|합계|소계|총계|total|subtotal)$/i.test(String(v).replace(/\s/g,''));
function pcMatrix(rows){
 if(!Array.isArray(rows)||!rows.length||rows.length>1000||rows.some(r=>!Array.isArray(r)||r.length>64))throw Error('한 번에 1,000행 × 64열 이내로 범위를 좁혀 주세요.');
 const width=Math.max(...rows.map(r=>r.length));
 if(width<2)throw Error('항목 열과 수치 열이 필요합니다.');
 return rows.map(r=>Array.from({length:width},(_,i)=>String(r[i]??'').trim()));
}
function pcAnalyze(rows,head){
 const header=head??rows[0].slice(1).every(v=>!v||!pcNum(v).ok);
 const data=rows.slice(+header).filter(r=>r.some(Boolean));
 const cols=rows[0].map((v,i)=>{
  const name=header&&v?v:'열 '+(i+1);
  const nums=data.map(r=>pcNum(r[i]));
  const date=/^(연도|년도|날짜|일자|기간|연월|월|분기|년월|시간|year|date)$/i.test(name)||data.length>0&&data.every(r=>/^(?:\d{4}[-./]\d{1,2}(?:[-./]\d{1,2})?|\d{1,4}(년|월|일|분기))$/.test(r[i]));
  const numeric=nums.some(q=>q.ok)&&data.every((r,j)=>!r[i]||nums[j].ok||pcSum(r[i]));
  return {i,name,date,numeric,unit:nums.find(q=>q.unit)?.unit||name.match(/\(([^()]*)\)$/)?.[1]||(/율$|률$|%/.test(name)?'%':'')};
 });
 const x=(cols.find(c=>c.date)||cols.find(c=>!c.numeric)||cols[0]).i;
 const ys=cols.filter(c=>c.numeric&&c.i!==x).map(c=>c.i);
 const mixed=new Set(ys.map(i=>cols[i].unit)).size>1;
 const kind=mixed&&ys.length===2?'combo':cols[x].date?'line':ys.length===1&&/구성비|점유율|비중/.test(cols[ys[0]].name)&&data.length<=6?'pie':'bar';
 return {rows,header,data,cols,x,ys,kind,mixed};
}
function pcProjectData(info,base,x,ys,type,omit,keep=false){
 const {cols,rows,header}=info;
 const data=info.data.filter(r=>!(omit&&pcSum(r[x])));
 if(!data.length||data.length>20)throw Error('그래프는 1~20행을 표시합니다. 행 범위를 조정하세요.');
 if(!ys.length||ys.length>6)throw Error('비교할 숫자 열을 1~6개 선택하세요.');
 if(ys.includes(x))throw Error('기준 열을 비교 열에서 빼세요.');
 if(['pie','donut'].includes(type)&&ys.length!==1)throw Error('원형과 도넛은 비교 열 하나를 선택하세요.');
 if(type==='gantt'&&ys.length!==2||type==='combo'&&ys.length<2)throw Error('시작·기간 또는 막대·선으로 쓸 열을 선택하세요.');
 const labels=data.map((r,i)=>{if(!r[x])throw Error((i+1)+'번째 항목 이름이 비어 있습니다.');return r[x].slice(0,50);});
 const colors=['#337CB3','#16A7A0','#E58A3E','#9364CA','#D85A83','#608648'];
 const d=M.clone(base),units=[];
 d.labels=labels;
 d.series=ys.map((idx,j)=>{
  const vals=data.map((r,i)=>{
   const a=pcNum(r[idx]);
   if(!a.ok||Math.abs(a.v)>1e9)throw Error(labels[i]+' · '+cols[idx].name+'의 값을 확인하세요. 빈칸이나 문자는 수치로 쓸 수 없습니다.');
   return a;
  });
  const us=[...new Set(vals.map(a=>a.unit).filter(Boolean))];if(us.length>1)throw Error(cols[idx].name+' 열의 단위를 통일하세요.');
  if(us.length&&vals.some(a=>!a.unit&&a.v!==0))throw Error(cols[idx].name+' 열의 단위를 통일하세요.');
  units.push(us[0]||cols[idx].unit);
  return {id:'series-'+(j+1),name:(header?cols[idx].name:base.series?.[j]?.name||'계열 '+(j+1)).slice(0,40),values:vals.map(a=>a.v),color:base.series?.[j]?.color||colors[j]};
 });
 if(['pie','donut'].includes(type)&&d.series[0].values.some(v=>v<0))throw Error('음수는 막대 또는 꺾은선으로 표시하세요.');
 d.values=d.series[0].values.slice();d.type=type;d.showLegend=d.series.length>1;
 d.numSuffix=units[0]||(!d.pcSource?base.numSuffix:'')||'';
 if(type==='combo')d.numSuffix2=units[1]||'';
 if(header){d.xLabel=cols[x].name;d.yLabel=d.series[0].name;if(type==='combo')d.y2Label=d.series[1].name;}
 const all=keep||ys.length+1===cols.length;
 const stored=all?rows:rows.map(r=>[r[x],...ys.map(i=>r[i])]);
 if(stored.length>32||stored[0].length>64||stored.some(r=>r.some(v=>v.length>1000))||JSON.stringify(stored).length>80000)throw Error('저장할 범위를 32행 이내로 줄이세요. 긴 설명 열은 제외해 주세요.');
 d.pcSource={rows:stored,x:all?x:0,ys:all?ys:ys.map((i,j)=>j+1),type,header,omit,keep};
 if(!all&&JSON.stringify(rows).length<=80000)d[pcUnstored]={rows,x,ys,type,header,omit,keep};
 return d;
}
function pcApplyChart(o,d){
 let id=o?.id;
 const extra=d[pcUnstored];delete d[pcUnstored];
 if(o?.kind==='chart'){
  if(obj(o.id)!==o)return false;
  if(!mutate(()=>{o.chart=d;}))return false;
 }else{
  const neo=M.blankObject('chart',o?.x??130,o?.y??170,Math.min(850,M.W-(o?.x??130)),Math.min(405,M.H-(o?.y??170)));
  neo.chart=d;
  if(o?.kind==='table'){
   Object.assign(neo,{id:o.id,x:o.x,y:o.y,w:o.w,h:o.h,z:o.z,locked:o.locked,groupId:o.groupId,linkTo:o.linkTo});
   if(!mutate(()=>{const g=current().objects;g[g.indexOf(o)]=neo;}))return false;
  }else if(!pcPasteAdd(neo,'그래프 추가'))return false;
  id=neo.id;
 }
 pcSessionSources.delete(id);
 if(extra){
  pcSessionSources.set(id,{signature:JSON.stringify(d.pcSource),extra});
  if(pcSessionSources.size>8)pcSessionSources.delete(pcSessionSources.keys().next().value);
 }
 status(d.labels.length+'개 항목 · '+d.series.length+'개 계열을 반영했습니다 · 열 선택에서 변경 · Ctrl+Z');return true;
}
function pcChartPaste(raw){
 const target=pcGridPasteTarget();if(target?.kind!=='chart')return false;
 return pcAutoData(pcTSV(raw).filter(r=>r.some(v=>v.trim())),target);
}
function pcAutoData(raw,o){
 let rows;
 try{rows=pcMatrix(raw);}catch(e){status(e.message);return false;}
 const a=pcAnalyze(rows);
 const type=o?.chart?.type||a.kind;
 const uncertain=a.cols.filter(c=>!c.numeric||c.date).length>1||a.cols.every(c=>c.numeric&&!c.date)&&a.cols.length>2||a.mixed&&type!=='combo'||a.data.some(r=>pcSum(r[a.x]))||a.x!==0;
 if(!uncertain)try{return pcApplyChart(o,pcProjectData(a,o?.chart||{},a.x,a.ys,type,true));}catch(e){/* 범위 선택창에서 오류 표시 */}
 pcDataDialog(rows,o);return false;
}
function pcDataDialog(rows,o,saved,workbook){
 const kind=o?.chart?.type,starting=saved||{};
 let proposal,info,token=0,initial=true;
 const d=pcDialog('그래프 데이터 선택',`
 <div class="pc-source">${workbook?'<label>시트<select id="pcSheet"></select></label>':''}
 <label>첫 행 <input id="pcFirst" type="number" min="1"></label><label>끝 행 <input id="pcLast" type="number" min="1"></label>
 <label><input id="pcHeaders" type="checkbox"> 첫 행은 제목</label><label><input id="pcTotals" type="checkbox" checked> 합계 제외</label></div>
 <small class="pc-range-note"></small><div class="pc-mini"></div><div class="pc-picks">
 <div><label>기준 항목<select id="pcX"></select></label><strong>비교할 열</strong><div id="pcY"></div>
 <label>그래프<select id="pcType"></select></label></div><div><div id="pcPreview"></div><p id="pcDataMessage" role="status"></p></div></div>
 <label class="pc-keep"><span><input id="pcKeep" type="checkbox"> 선택하지 않은 열도 문서에 저장</span></label>
 <small>기본으로 선택한 열의 원본만 저장합니다.<br>다시 적용하면 그래프에서 직접 고친 값이 바뀝니다.</small>`,'그래프 적용',()=>proposal?pcApplyChart(o,proposal):false);
 d.classList.add('pc-data-window');
 const get=s=>d.querySelector(s),x=get('#pcX'),y=get('#pcY'),type=get('#pcType'),head=get('#pcHeaders'),omit=get('#pcTotals'),first=get('#pcFirst'),last=get('#pcLast'),msg=get('#pcDataMessage'),submit=get('[type=submit]'),preview=get('#pcPreview');
 for(const [v,k] of Object.entries(pcKinds))type.add(new Option(k,v));
 const keep=get('#pcKeep');keep.checked=!!starting.keep;keep.onchange=draw;
 const fail=s=>{proposal=null;submit.disabled=true;preview.replaceChildren();msg.textContent=s;msg.className='pc-warn';};
 function draw(){
  if(!info)return;
  for(const b of y.querySelectorAll('input')){b.disabled=+b.value===+x.value;if(b.disabled)b.checked=false;}
  const ys=[...y.querySelectorAll(':checked')].map(b=>+b.value);
  try{
   proposal=pcProjectData(info,o?.chart||{},+x.value,ys,type.value,omit.checked,keep.checked);
   preview.innerHTML=V.plotChart(proposal,false,{width:540,height:300});
   const mixed=new Set(ys.map(i=>info.cols[i].unit)).size>1;
   msg.textContent=proposal.labels.length+'개 항목 · '+ys.length+'개 계열'+(mixed&&type.value!=='combo'?' · 단위가 다릅니다. 막대 + 선 권장':'');
   msg.className=mixed?'pc-warn':'';submit.disabled=false;
  }catch(e){fail(e.message);}
 }
 function populate(auto=false){
  info=null;const f=+first.value,l=+last.value;
  if(!Number.isInteger(f)||!Number.isInteger(l)||f<1||f>l||l>rows.length)return fail('행 범위를 확인하세요.');
  if(l-f>=32)return fail('한 번에 최대 32행까지 선택하세요.');
  const range=rows.slice(f-1,l);
  info=pcAnalyze(range,auto?(initial?starting.header:undefined):head.checked);
  head.checked=info.header;
  const start=initial?starting:{};initial=false;
  x.replaceChildren();y.replaceChildren();
  for(const c of info.cols){
   x.add(new Option(c.name,c.i));
   if(!c.numeric)continue;
   const line=document.createElement('label'),b=document.createElement('input');
   b.type='checkbox';b.value=c.i;b.checked=(start.ys||info.ys).includes(c.i);line.append(b,' '+c.name);y.append(line);
  }
  x.value=start.x??info.x;type.value=kind||info.kind;omit.checked=start.omit??true;
  const tbl=document.createElement('table'),labels=document.createElement('tr');
  for(const label of ['행',...info.cols.map(c=>c.name)]){const th=document.createElement('th');th.textContent=label;labels.append(th);}
  tbl.append(labels);
  const offset=Math.max(0,Math.min(f-1,rows.length-40));
  rows.slice(offset,offset+40).forEach((r,n)=>{const j=n+offset,tr=tbl.insertRow();if(j>=f-1&&j<l)tr.className='pc-picked';
   for(const v of [j+1,...r])tr.insertCell().textContent=String(v).slice(0,90);
   tr.onclick=e=>{if(e.shiftKey){last.value=Math.max(j+1,+first.value);first.value=Math.min(+first.value,j+1);}else{first.value=j+1;last.value=Math.min(j+21,rows.length);}populate(true);};
  });
  get('.pc-mini').replaceChildren(tbl);get('.pc-mini').scrollTop=0;
  get('.pc-range-note').textContent=rows.length>40?'총 '+rows.length+'행 중 '+(offset+1)+'~'+Math.min(rows.length,offset+40)+'행 표시 · 첫 행과 끝 행을 입력해 범위를 바꾸세요.':'';
  draw();
 }
 function load(r){
  rows=pcMatrix(r);first.max=last.max=rows.length;
  const at=Math.max(0,rows.findIndex(r=>r.filter(Boolean).length>=2));first.value=at+1;last.value=Math.min(rows.length,at+20+Number(pcAnalyze(rows.slice(at)).header));
  if(saved){first.value=1;last.value=rows.length;}
  populate(true);
 }
 first.onchange=()=>{const f=+first.value;if(f>+last.value||+last.value-f>=32)last.value=Math.min(rows.length,f+19);populate(true);};
 last.onchange=()=>populate(true);head.onchange=()=>populate();omit.onchange=x.onchange=y.onchange=type.onchange=draw;
 if(workbook){
  const list=get('#pcSheet');workbook.names.forEach((s,i)=>list.add(new Option(s,i)));
  list.onchange=async()=>{
   const key=++token;info=null;keep.checked=false;x.replaceChildren();y.replaceChildren();get('.pc-range-note').textContent='';fail('시트를 읽는 중…');get('.pc-mini').replaceChildren();
   first.disabled=last.disabled=head.disabled=true;
   try{const r=await workbook.read(+list.value);if(token===key&&d.open){load(r);first.disabled=last.disabled=head.disabled=false;}}catch(e){if(token===key)fail(e.message);}
  };list.onchange();
 }else load(rows);
}
function pcPickColumns(){
 const o=obj();if(!o)return;
 if(o.kind==='table')return pcAutoData(o.table.cells,o);
 const d=o.chart;if(!d)return;
 const cache=pcSessionSources.get(o.id);
 const src=cache&&cache.signature===JSON.stringify(d.pcSource)?cache.extra:d.pcSource;
 const rows=src?.rows||[[d.xLabel||'항목',...d.series.map(s=>s.name)],...d.labels.map((l,i)=>[l,...d.series.map(s=>s.values[i])])];
 pcDataDialog(rows,o,src);
}
