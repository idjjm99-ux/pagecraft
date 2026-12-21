// 편집 전용 상태는 문서와 분리한다.
let pcBrush=null,pcDuplicate=null;
function pcDialog(title,content,action,commit){
 const d=document.createElement('dialog');d.className='pc-tools';d.setAttribute('aria-label',title);
 d.innerHTML=`<form><header><h2>${V.esc(title)}</h2><button type="button" aria-label="닫기" class="pc-tools-close">×</button></header><section>${content}</section><footer><button type="button" class="pc-tools-close">취소</button><button type="submit">${V.esc(action)}</button></footer></form>`;
 d.querySelectorAll('.pc-tools-close').forEach(x=>x.onclick=()=>d.close());
 d.onclose=()=>d.remove();d.onkeydown=e=>e.stopPropagation();
 d.onsubmit=e=>{e.preventDefault();if(commit(d)!==false)d.close();};
 document.body.append(d);d.showModal();return d;
}
const pcStyleKeys=['textColor','fontFamily','fontSize','fontWeight','lineHeight','italic','underline','textAlign','userTextColorOverride','fontManual','textGradient','fill','stroke','borderWidth','radius','gradient','bgTransparency'];
function pcTextSet(){return selected().filter(o=>o.kind==='text'||o.kind==='shape');}
function pcBrushCopy(){
 const a=pcTextSet();if(a.length!==1)return status('글상자나 도형 하나를 선택하세요.');
 pcBrush=M.clone(a[0].style);
 status('서식 복사 완료 · 대상을 고르고 Ctrl+Alt+V');
}
function pcSetStyle(items,values){
 if(!items.length)return status('글상자나 도형을 선택하세요.');
 const keys=Object.keys(values);
 if(!keys.length)return;
 mutate(()=>{
  for(const o of items){
   for(const key of keys){
    if(values[key]===undefined)delete o.style[key];else o.style[key]=M.clone(values[key]);
   }
   // 직접 고른 속성만 통일하고 그 밖의 부분 서식과 줄 바꿈은 보존한다.
   if(o.textHtml){
    const tmp=document.createElement('div');tmp.innerHTML=cleanRichHTML(o.textHtml);
    for(const el of tmp.querySelectorAll('*')){
     if(keys.includes('textColor'))el.style.removeProperty('color');
     for(const k of ['fontSize','fontFamily','lineHeight','fontWeight'])if(keys.includes(k))el.style[k]='';
     if(keys.includes('fontWeight')&&el.matches('b,strong')||keys.includes('italic')&&el.matches('i,em')||keys.includes('underline')&&el.matches('u'))el.replaceWith(...el.childNodes);
    }
    o.textHtml=cleanRichHTML(tmp.innerHTML);
   }
  }
 });
 status(items.length+'개 서식 적용 · Ctrl+Z');
}
function pcBrushApply(){
 if(!pcBrush)return status('먼저 글상자나 도형의 서식을 복사하세요.');
 pcSetStyle(pcTextSet(),Object.fromEntries(pcStyleKeys.map(k=>[k,pcBrush[k]])));
}
function pcStylePanel(){
 if(st.editing)finishEditing(true);
 const items=pcTextSet(),n=items.length;if(!n)return;
 const a=items[0].style;
 const colors=[['textColor','글씨색','#182C44'],['fill','배경색','#FFFFFF'],['stroke','테두리색','#527395']];
 const d=pcDialog(n>1?'서식 일괄 변경 · '+n+'개':'서식 편집',
 `<div class="pc-actions"><button type="button" id="pcBrushCopy" ${n!==1?'disabled':''}>서식 복사</button><button type="button" id="pcBrushApply" ${!pcBrush?'disabled':''}>서식 붙여넣기</button></div>
 <p>변경한 항목만 적용합니다.</p>
 <label>글꼴<select name="fontFamily"><option value="">유지</option>${FONTS.map(f=>`<option value="${V.esc(f)}">${V.esc(fontLabel(f))}</option>`).join('')}</select></label>
 <label>글자 크기<input type="number" placeholder="유지" name="fontSize" min="10" max="128"></label>
 <label>굵기<select name="fontWeight"><option value="">유지</option><option value="400">보통</option><option value="700">굵게</option></select></label>
 ${colors.map(([k,name,v])=>`<label><span><input type="checkbox" name="set${k}"> ${name}</span><input type="color" aria-label="${name}" name="${k}" value="${M.isHex(a[k]||'')?a[k]:v}"></label>`).join('')}
 <label>글자 맞춤<select name="fit"><option value="">유지</option><option value="on">넘치면 축소</option><option value="off">지정 크기 유지</option></select></label>`,
 '적용',dlg=>{
  const data=new FormData(dlg.querySelector('form')),v={};
  for(const k of ['fontFamily','fontSize','fontWeight'])if(data.get(k))v[k]=k==='fontFamily'?data.get(k):Number(data.get(k));
  if(v.fontFamily)v.fontManual=true;
  for(const [k] of colors)if(data.has('set'+k))v[k]=data.get(k);
  if(v.textColor){v.userTextColorOverride=true;v.textGradient=null;}
  if(v.fill){v.gradient=null;v.bgTransparency=0;}
  if(data.get('fit'))v.pcFit=data.get('fit');
  pcSetStyle(items,v);
 });
 d.querySelector('#pcBrushCopy').onclick=()=>{d.close();pcBrushCopy();};
 d.querySelector('#pcBrushApply').onclick=()=>{d.close();pcBrushApply();};
 for(const el of d.querySelectorAll('[type=color]'))el.oninput=()=>el.form.elements['set'+el.name].checked=true;
}
// 같은 행·열에서 바로 이웃한 두 개체 사이 또는 바깥쪽의 동일 간격 후보만 구한다.
function pcGap(box,others,ax){
 const size=ax==='x'?'w':'h',lo=o=>o[ax],hi=o=>o[ax]+o[size];
 const near=others.filter(o=>pcgBeside(box,o,ax)&&!o.parentId&&o.role!=='template-decor');
 const [a,b]=near.filter(o=>hi(o)<=lo(box)).sort((x,y)=>hi(y)-hi(x));
 const [c,d]=near.filter(o=>lo(o)>=hi(box)).sort((x,y)=>lo(x)-lo(y));
 const out=[];
 function add(pos,gap,targets){if(gap>=3)out.push({pos,gap,targets,kind:'gap',src:'start',rank:1});}
 if(a&&c){const gap=(lo(c)-hi(a)-box[size])/2;add(hi(a)+gap,gap,[a,c]);}
 if(b)add(hi(a)+lo(a)-hi(b),lo(a)-hi(b),[b,a]);
 if(d)add(lo(c)-box[size]-(lo(d)-hi(c)),lo(d)-hi(c),[c,d]);
 return out;
}
function pcGapLines(wrap,box,ax,info,z){
 const vert=ax==='y',size=vert?'h':'w',other=vert?'x':'y',side=vert?'w':'h';
 const items=[box,...info.targets].sort((a,b)=>a[ax]-b[ax]);
 for(let i=0;i<2;i++){
  const start=items[i][ax]+items[i][size],length=items[i+1][ax]-start;
  const line=document.createElement('span');line.className='pc-gap'+(vert?' vertical':'');
  const mid=box[other]+box[side]/2;
  Object.assign(line.style,vert?{left:mid+'px',top:start+'px',height:length+'px'}:{top:mid+'px',left:start+'px',width:length+'px'});
  const badge=document.createElement('b');badge.textContent=Math.round(info.gap);badge.style.transform='scale('+z+')';
  line.append(badge);wrap.append(line);
 }
}
// 실제 렌더링한 글자 영역으로 판단한다. 원본 글꼴 크기와 부분 서식은 건드리지 않는다.
function pcFitEdited(t,o){
 if(!t.clientWidth||t.isContentEditable)return;
 const original=o.style.fontSize||28;
 const parts=[...t.querySelectorAll('[style]')].filter(n=>n.style.fontSize);
 const sizes=parts.map(el=>Number(el.dataset.pcSourceSize)||parseFloat(el.style.fontSize));
 const scale=n=>{
  t.style.fontSize=n+'px';
  parts.forEach((el,i)=>{el.dataset.pcSourceSize=sizes[i];el.style.fontSize=Math.max(9,sizes[i]*n/original)+'px';});
 };
 const bad=()=>t.scrollHeight>t.clientHeight+1||t.scrollWidth>t.clientWidth+1;
 scale(original);
 if(bad()&&o.style.pcFit==='on'){
  let lo=9,hi=original;
  while(hi-lo>1){const mid=Math.floor((lo+hi)/2);scale(mid);if(bad())hi=mid;else lo=mid;}
  scale(lo);
 }
 t.classList.toggle('pc-too-long',bad());
}
function pcReview(){
 if(st.editing)finishEditing(true);
 const rows=[];
 const note=(p,i,o,why)=>rows.push({page:p.id,id:o.id,i,why,text:String(o.text||M.TYPE_LABEL[o.kind]).slice(0,35)});
 const wrap=document.createElement('section');wrap.className='pc-check-host';document.body.append(wrap);
 try{st.project.pages.forEach((p,i)=>{
  const el=V.renderPage(p,CATALOG,PALETTES,'thumb');wrap.replaceChildren(el);fitSampleText(el,p);
  const tpl=CATALOG.find(t=>t.id===p.templateId);
  const examples=new Set(tpl?M.createPage(tpl,PALETTES.find(x=>x.id===p.themeId)||PALETTES[0],i).objects.filter(o=>o.kind==='text'||o.kind==='shape').map(o=>o.text):[]);
  const els=new Map([...el.querySelectorAll('.rv-object')].map(x=>[x.dataset.objectId,x]));
  for(const o of p.objects){
   if(o.unplaced){note(p,i,o,'미배치');continue;}
   if(o.hidden)continue;
   const t=els.get(o.id)?.querySelector('.rv-text-content');
   if(t&&(t.scrollHeight>t.clientHeight+1||t.scrollWidth>t.clientWidth+1))note(p,i,o,'글자 잘림');
   const a=(o.rotation||0)*Math.PI/180,w=(Math.abs(o.w*Math.cos(a))+Math.abs(o.h*Math.sin(a)))/2,h=(Math.abs(o.h*Math.cos(a))+Math.abs(o.w*Math.sin(a)))/2;
   if(o.x+o.w/2-w<-.5||o.y+o.h/2-h<-.5||o.x+o.w/2+w>M.W+.5||o.y+o.h/2+h>M.H+.5)note(p,i,o,'영역 이탈');
   if(t&&o.text?.length>3&&examples.has(o.text)&&!o.pcNumber)note(p,i,o,'예시와 동일');
  }
 });}finally{wrap.remove();}
 const d=pcDialog('문서 점검 · '+rows.length+'건',rows.length?'<p>항목을 누르면 해당 위치로 이동합니다. 예시와 같은 문구는 필요할 때만 수정하세요.</p>'+rows.map((r,i)=>`<button class="pc-result" data-result="${i}" type="button"><b>${r.i+1}쪽 · ${r.why}</b> ${V.esc(r.text)}</button>`).join(''):'<p>글자 잘림, 영역 이탈, 미배치 및 양식과 같은 예시 문구가 발견되지 않았습니다.</p>','닫기',()=>true);
 d.querySelector('footer .pc-tools-close').remove();
 for(const b of d.querySelectorAll('[data-result]'))b.onclick=()=>{const r=rows[b.dataset.result];d.close();go(r.page);if(obj(r.id)?.unplaced)showUnplacedPanel();else selectOne(r.id);};
}
