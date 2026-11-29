(function(root,factory){const api=factory();if(typeof module!=='undefined'&&module.exports)module.exports=api;if(root)root.RModel=api;})(typeof window!=='undefined'?window:undefined,function(){
'use strict';
const W=1120,H=790;
const PALETTES_FALLBACK=[{id:'studio-navy',name:'네이비 비즈니스',panel:'#f9fafc',fg:'#172c45',accent:'#426ba4'}];
const TYPE_LABEL={text:'텍스트',shape:'도형·내용',line:'선',image:'이미지',video:'영상',audio:'음악',table:'표',chart:'그래프',flow:'업무 흐름도'};
const flowCore=()=>(typeof window!=='undefined'?window:globalThis).RFlowCore;
// One shared limit for TOC / timeline / cycle entries per page (9+ breaks the designed shapes).
const ADAPTIVE_MAX=8;
const uid=(p='obj')=>p+'-'+(typeof crypto!=='undefined'&&crypto.randomUUID?crypto.randomUUID():Math.random().toString(36).slice(2)+Date.now().toString(36));
const clone=o=>JSON.parse(JSON.stringify(o));
const clamp=(n,a,b)=>Math.max(a,Math.min(b,n));
const number=(n,f)=>Number.isFinite(+n)?+n:f;
const isHex=s=>/^#[0-9a-fA-F]{6}$/.test(s||'');
const hex=(s,f='#233342')=>isHex(s)?s:f;
// Curated, short business/demo copy. Keep within original SVG text-length budget to avoid collisions.
const SAMPLE_THEMES=['서비스 혁신','운영 전략','고객 경험','제품 설계','성과 분석','실행 계획','브랜드 방향','시각적 전달'];
const SAMPLE_COPY={
  large:['다음의 기준','새로운 방향','경험을 바꾸다','더 나은 선택','성장을 설계하다','함께 만드는 변화','변화의 시작','내일을 준비하다'],
  medium:['프로젝트 오리온','핵심 실행 전략','고객 경험 설계','성과와 인사이트','실행 로드맵','업무 개선 과제','다음 단계 계획','현장 의견 정리','추진 일정표','기대 효과'],
  normal:['목표를 명확하게 정합니다.','정보를 간결하게 전달합니다.','핵심 성과를 확인합니다.','함께 완성하는 계획입니다.','현황을 한눈에 정리합니다.','개선할 점을 찾습니다.','결과를 함께 공유합니다.','일정을 함께 점검합니다.','다음 행동을 정합니다.','자료로 근거를 보입니다.','변화를 숫자로 봅니다.','역할을 나눠 맡습니다.','의견을 모아 다듬습니다.'],
  short:['기획','실행','성과','전략','분석','개선','목표','점검','공유','계획'],
  tiny:['2027 STRATEGY','프로젝트 오리온','DESIGN SYSTEM','핵심 가치','전략 · 실행']
};
const SAMPLE_USED=new Set(); // v12.37: no repeated sample phrase on one page (reset per createPage)
function replaceSample(value,size,index,pageIndex,templateId){
 const old=String(value||'').trim(), budget=Array.from(old).length;
 if(/^[QA]$/i.test(old))return old.toUpperCase();
 if(/^\d{1,3}$/.test(old))return old;
 // Numeric/short labels preserve the original information scale.
 if(budget<=2){if(budget===1)return String((index%9)+1);const L=SAMPLE_COPY.short,st0=(index+templateId)%L.length;let pick=L[st0];for(let i=0;i<L.length;i++){const c=L[(st0+i)%L.length];if(!SAMPLE_USED.has(c)){pick=c;break;}}SAMPLE_USED.add(pick);return pick.slice(0,budget);}
 let pool=size>=44?SAMPLE_COPY.large:size>=27?SAMPLE_COPY.medium:size>=17?SAMPLE_COPY.normal:SAMPLE_COPY.tiny;
 const ordered=pool.map((_,i)=>pool[(index+templateId+i)%pool.length]);
 let match=ordered.find(v=>Array.from(v).length<=budget&&!SAMPLE_USED.has(v))||[SAMPLE_COPY.normal,SAMPLE_COPY.medium,SAMPLE_COPY.short].flat().find(v=>Array.from(v).length<=budget&&Array.from(v).length*2>=Math.min(budget,12)&&!SAMPLE_USED.has(v))||[SAMPLE_COPY.medium,SAMPLE_COPY.short].flat().find(v=>Array.from(v).length<=budget&&!SAMPLE_USED.has(v))||ordered.find(v=>Array.from(v).length<=budget);if(match)SAMPLE_USED.add(match);
 if(!match){const small=SAMPLE_COPY.short[(index+templateId)%SAMPLE_COPY.short.length];match=Array.from(small).slice(0,budget).join('');}
 return match;
}
function textBox(t,index,pageIndex,palette,templateId){
 const a=t.attrs||{};let size=clamp(number(a['font-size'],22),11,120),x=number(a.x,60),y=number(a.y,80);let align=a['text-anchor']==='middle'?'center':a['text-anchor']==='end'?'right':'left';
 // Original SVG y is text baseline. In the new editor this becomes an explicit box.
 const newText=replaceSample(t.text,size,index,pageIndex,templateId);
 const oldLength=Array.from(newText||'').length;
 let width=clamp(Math.max(70,oldLength*size*(/[가-힣]/.test(newText)?0.9:0.59)+34),80,Math.min(860,W-24));
 if(size<=16)width=Math.max(width,140);
 // Q/A badges are narrow glyphs, not eighty-pixel edit boxes covering adjacent answers.
 if(templateId===31&&/^[QA]$/.test(newText))width=35;
 if(align==='center')x-=width/2;else if(align==='right')x-=width;
 x=clamp(x,8,Math.max(8,W-width-6));
 const height=clamp(size*1.48,25,Math.min(185,H-y+size));y=clamp(y-size*1.03,8,H-height-6);
 const defaultFill='auto'; // Dynamic contrast against the actual card / background. 
 return {id:uid('txt'),kind:'text',role:'template-text',x:Math.round(x),y:Math.round(y),w:Math.round(width),h:Math.round(height),locked:true,hidden:false,z:40+index,
  text:newText,style:{fill:'transparent',stroke:'transparent',textColor:defaultFill,fontFamily:'Pretendard',fontSize:size,fontWeight:number(a['font-weight'],400),italic:false,underline:false,textAlign:align,radius:0,gradient:null},linkTo:null};
}
// Canonical grid edges: a shared line has one stored color for both cells.
function normalizeTableBorders(table){
 const rows=table.cells?.length||0,cols=table.cells?.[0]?.length||0,result={};
 for(const [key,color] of Object.entries(table.borderEdges||{})){
  const m=/^([hv]):(\d+):(\d+)$/.exec(key);if(!m||!isHex(color))continue;
  const r=Number(m[2]),c=Number(m[3]);
  if(m[1]==='h'?r<=rows&&c<cols:r<rows&&c<=cols)result[key]=color;
 }
 return result;
}
function tableCellEdges(table,row,col){
 const m=(table.merges||[]).find(m=>row>=m.r&&row<m.r+m.rowspan&&col>=m.c&&col<m.c+m.colspan);
 const r=m?.r??row,c=m?.c??col,rs=m?.rowspan||1,cs=m?.colspan||1;
 return {top:Array.from({length:cs},(_,i)=>`h:${r}:${c+i}`),bottom:Array.from({length:cs},(_,i)=>`h:${r+rs}:${c+i}`),left:Array.from({length:rs},(_,i)=>`v:${r+i}:${c}`),right:Array.from({length:rs},(_,i)=>`v:${r+i}:${c+cs}`)};
}
function tableBorderColors(table,row,col){
 const edges=tableCellEdges(table,row,col),colors={};
 for(const [side,keys] of Object.entries(edges))colors[side]=keys.map(k=>table.borderEdges?.[k]).find(isHex)||'#AEC1D5';
 return colors;
}
function applyTableBorders(table,range,side,color){
 if(!isHex(color)||!['top','right','bottom','left','all','inside','outside'].includes(side))return false;
 const rows=table.cells?.length||0,cols=table.cells?.[0]?.length||0;if(!rows||!cols||!range)return false;
 let r0=clamp(range.r0,0,rows-1),r1=clamp(range.r1,0,rows-1),c0=clamp(range.c0,0,cols-1),c1=clamp(range.c1,0,cols-1);
 // A range touching a merged cell selects its whole visible footprint.
 let expanded=true;while(expanded){expanded=false;for(const m of table.merges||[]){
  if(m.r>r1||m.r+m.rowspan-1<r0||m.c>c1||m.c+m.colspan-1<c0)continue;
  const next=[Math.min(r0,m.r),Math.max(r1,m.r+m.rowspan-1),Math.min(c0,m.c),Math.max(c1,m.c+m.colspan-1)];
  if(next.some((v,i)=>v!==[r0,r1,c0,c1][i])){[r0,r1,c0,c1]=next;expanded=true;}
 }}
 const keys=new Set(),horizontal=r=>{for(let c=c0;c<=c1;c++)keys.add(`h:${r}:${c}`)},vertical=c=>{for(let r=r0;r<=r1;r++)keys.add(`v:${r}:${c}`)};
 if(['top','all','outside'].includes(side))horizontal(r0);
 if(['bottom','all','outside'].includes(side))horizontal(r1+1);
 if(['left','all','outside'].includes(side))vertical(c0);
 if(['right','all','outside'].includes(side))vertical(c1+1);
 if(['all','inside'].includes(side)){for(let r=r0+1;r<=r1;r++)horizontal(r);for(let c=c0+1;c<=c1;c++)vertical(c);}
 // CSS collapsed borders paint a merged side as one continuous line.
 // Extend a touched merged side so every adjacent cell shares that color.
 let grew=true;while(grew){grew=false;for(const m of table.merges||[])for(const line of Object.values(tableCellEdges(table,m.r,m.c))){
  if(line.some(k=>keys.has(k)))for(const k of line)if(!keys.has(k)){keys.add(k);grew=true;}
 }}
 table.borderEdges=normalizeTableBorders(table);for(const key of keys)table.borderEdges[key]=color;return keys.size>0;
}
function reindexTableBorders(table,action,index){
 const row=action.toLowerCase().includes('row'),insert=action.startsWith('tableAdd'),result={};
 for(const [key,color] of Object.entries(table.borderEdges||{})){
  const [axis,rText,cText]=key.split(':'),r=Number(rText),c=Number(cText),pos=row?r:c;
  const segment=row?axis==='v':axis==='h';
  if(!insert&&segment&&pos===index)continue;
  const next=insert?(pos>=index?pos+1:pos):(pos>index?pos-1:pos);
  const newKey=`${axis}:${row?next:r}:${row?c:next}`;
  if(!result[newKey])result[newKey]=color;
 }
 table.borderEdges=result;
}

function blankObject(kind,x,y,w,h){
 const base={id:uid('obj'),kind,role:'user',x,y,w,h,locked:false,hidden:false,z:1000,linkTo:null,text:'새로운 내용을 입력하세요',shapeType:'rect',lineDirection:'h',eraseStrokes:[],style:{fill:kind==='shape'?'#F1F6FB':'transparent',stroke:kind==='shape'?'#687F95':'transparent',textColor:'auto',fontFamily:'Pretendard',fontSize:28,fontWeight:500,italic:false,underline:false,textAlign:'left',radius:14,strokeWidth:2,gradient:null,bgTransparency:0}};
 if(kind==='image'||kind==='video'||kind==='audio')base.media={src:'',name:'',autoplay:false,muted:true,loop:false,fit:'cover',pip:false,poster:'',clipStart:0,clipEnd:0,volume:100,fadeIn:0,fadeOut:0};
 if(kind==='chart')base.chart={type:'bar',labels:['1월','2월','3월','4월'],values:[42,68,54,86],xLabel:'기간',yLabel:'값',accent:'#337CB3'};
 if(kind==='table')base.style.radius=0;
  if(kind==='flow'){base.text='';base.style.fontSize=20;base.style.fill='transparent';base.style.stroke='transparent';base.flow=flowCore()?flowCore().create('yesno'):null;}
 if(kind==='table')base.table={cells:[['구분','상태','담당'],['기획','완료','A팀'],['디자인','진행','B팀'],['검토','예정','C팀']],striped:true,headFill:'#DCEAF4',cellFill:'#FFFFFF',colWidths:[33.33,33.33,33.34],rowHeights:[25,25,25,25]};
 if(kind==='line'){base.text='';base.style.fill='transparent';base.style.stroke='#327CB4';base.style.strokeWidth=5;}

 return base;
}
function normalizeObj(o){
 const c=clone(o);c.x=clamp(number(c.x,40),0,W-10);c.y=clamp(number(c.y,40),0,H-10);const courtFine=/\bcourt\b/i.test(String(c.role||'')+' '+String(c.id||''));c.w=clamp(number(c.w,200),(courtFine||(c.kind==='shape'&&c.role==='manual-decoration'&&number(c.w,200)<20))?1:20,W-c.x);c.h=clamp(number(c.h,100),(courtFine||(c.kind==='shape'&&c.role==='manual-decoration'&&number(c.h,100)<20))?1:20,H-c.y);
 c.locked=!!c.locked;c.hidden=!!c.hidden;c.z=number(c.z,0);c.text=String(c.text??'').slice(0,20000);
 if(!TYPE_LABEL[c.kind])c.kind='shape';if(!c.id)c.id=uid('obj');c.shapeType=['rect','rounded','circle','pentagon','hexagon'].includes(c.shapeType)?c.shapeType:'rect';c.lineDirection=['h','v','d','anti'].includes(c.lineDirection)?c.lineDirection:'h';if('lineArrow' in c&&!['end','start','both'].includes(c.lineArrow))delete c.lineArrow;if('rotation' in c){let r=Number(c.rotation);r=Number.isFinite(r)?Math.round((((r%360)+540)%360-180)*10)/10:0;if(!r||!['text','shape','image','line'].includes(c.kind))delete c.rotation;else c.rotation=r;}
 c.style={fill:'transparent',stroke:'transparent',textColor:'auto',fontFamily:'Pretendard',fontSize:28,fontWeight:400,italic:false,underline:false,textAlign:'left',radius:c.kind==='table'?0:8,gradient:null,bgTransparency:0,...(c.style||{})};
 c.style.fontSize=clamp(number(c.style.fontSize,28),10,128);
 c.style.fontWeight=clamp(number(c.style.fontWeight,400),100,900);
 c.style.radius=clamp(number(c.style.radius,8),0,120);c.style.strokeWidth=clamp(number(c.style.strokeWidth,5),1,25);
 c.style.bgTransparency=clamp(number(c.style.bgTransparency,0),0,100);
 if(c.style.lineHeight==null||c.style.lineHeight==='')delete c.style.lineHeight;else c.style.lineHeight=clamp(number(c.style.lineHeight,1.3),.8,3);
 // v12.19: explicit border thickness (absent = legacy look). 0 hides the border.
 if(c.style.borderWidth==null||c.style.borderWidth==='')delete c.style.borderWidth;else c.style.borderWidth=clamp(number(c.style.borderWidth,1.5),0,20);
 c.style.fill=c.style.fill==='transparent'?'transparent':hex(c.style.fill,'#FFFFFF');
 c.style.stroke=c.style.stroke==='transparent'?'transparent':hex(c.style.stroke,'#687786');
 c.style.textColor=c.style.textColor==='auto'?'auto':hex(c.style.textColor,'#142638');
 if(c.style.gradient){let g=c.style.gradient;c.style.gradient={from:hex(g.from,'#426BA4'),to:hex(g.to,'#DCEAF3'),angle:clamp(number(g.angle,90),0,360)}}
 if(c.style.textGradient){const g=c.style.textGradient;c.style.textGradient={from:hex(g.from,'#264A8A'),to:hex(g.to,'#B13F73'),angle:clamp(number(g.angle,90),0,360)};}
 if(['image','video','audio'].includes(c.kind)){c.media={src:'',name:'',autoplay:false,muted:true,loop:false,fit:'cover',pip:false,poster:'',clipStart:0,clipEnd:0,volume:100,fadeIn:0,fadeOut:0,...c.media};const src=String(c.media.src||'');const allowed={image:/^data:image\/(?:png|jpeg|webp|gif);base64,[a-z0-9+/=\s]+$/i,video:/^data:video\/(?:mp4|webm);base64,[a-z0-9+/=\s]+$/i,audio:/^data:audio\/(?:mpeg|mp3|wav|ogg);base64,[a-z0-9+/=\s]+$/i};if(src&&!allowed[c.kind].test(src))c.media.src='';if(c.kind==='video'&&!/^data:image\/(?:png|jpeg|webp);base64,[a-z0-9+/=\s]+$/i.test(String(c.media.poster||'')))c.media.poster='';
  c.media.clipStart=clamp(number(c.media.clipStart,0),0,86400);c.media.clipEnd=clamp(number(c.media.clipEnd,0),0,86400);
  if(c.media.clipEnd>0&&c.media.clipEnd<=c.media.clipStart)c.media.clipEnd=0;
  c.media.volume=clamp(number(c.media.volume,100),0,100);
  c.media.fadeIn=clamp(number(c.media.fadeIn,0),0,10);
  c.media.fadeOut=clamp(number(c.media.fadeOut,0),0,10);
  c.media.muted=!!c.media.muted;c.media.autoplay=!!c.media.autoplay;c.media.loop=!!c.media.loop;
 }
 if(c.kind==='flow'&&flowCore())c.flow=flowCore().normalize(c.flow);
 if(c.kind==='chart'){
  let d=c.chart||{type:'bar',labels:['A','B','C'],values:[30,50,70],xLabel:'항목',yLabel:'값',accent:'#337CB3'};
  d.type=['bar','hbar','stack','hstack','combo','line','pie','donut','gantt'].includes(d.type)?d.type:'bar';
  d.labels=(Array.isArray(d.labels)?d.labels:['A','B','C']).slice(0,20).map((v,i)=>String(v??`항목 ${i+1}`).slice(0,50));if(!d.labels.length)d.labels=['항목 1'];
  const values=(Array.isArray(d.values)?d.values:[]);
  const primary=Array.isArray(d.series)&&d.series.length?d.series:[{id:'series-main',name:'계열 1',color:d.accent||'#337CB3',values}];
  d.series=primary.slice(0,6).map((series,i)=>({
    id:typeof series?.id==='string'&&/^[a-zA-Z0-9_-]{1,80}$/.test(series.id)?series.id:`series-${i+1}`,
    name:String(series?.name??`계열 ${i+1}`).slice(0,40),color:hex(series?.color,i===0?hex(d.accent,'#337CB3'):'#16A7A0'),
    values:d.labels.map((_,j)=>clamp(number(series?.values?.[j],0),-1e9,1e9))}));
  d.series.forEach((series,i)=>{series.id='series-'+(i+1);});
  d.values=d.series[0].values.slice();d.accent=d.series[0].color;
  d.xLabel=String(d.xLabel||'').slice(0,40);d.yLabel=String(d.yLabel||'').slice(0,40);
  d.showLegend=typeof d.showLegend==='boolean'?d.showLegend:d.series.length>1;
  d.showValues=d.showValues!==false;
 for(const k of ['numPrefix','numPrefix2'])d[k]=String(d[k]??'').slice(0,6);for(const k of ['numSuffix','numSuffix2'])d[k]=String(d[k]??'').slice(0,8);
 d.decimals=d.decimals==null||d.decimals===''||!Number.isInteger(Number(d.decimals))?null:clamp(Number(d.decimals),0,4);d.thousands=d.thousands!==false;
 for(const k of ['axisMin','axisMax'])d[k]=d[k]==null||d[k]===''||!Number.isFinite(Number(d[k]))?null:Number(d[k]);if(d.axisMin!=null&&d.axisMax!=null&&d.axisMax<=d.axisMin)d.axisMax=null;
 d.highlight=d.highlight==null||d.highlight===''||!Number.isInteger(Number(d.highlight))||Number(d.highlight)<0||Number(d.highlight)>=d.labels.length?-1:Number(d.highlight);d.highlightColor=hex(d.highlightColor,'#E4572E');
 d.labelPos=d.labelPos==='inside'?'inside':'end';d.pieLabel=d.pieLabel==='percent'?'percent':'value';d.legendValues=!!d.legendValues;d.y2Label=String(d.y2Label||'').slice(0,40);
 if(['combo','gantt'].includes(d.type)&&d.series.length<2)d.series.push({id:'series-2',name:d.type==='gantt'?'기간':'추이',color:'#E4572E',values:d.type==='gantt'?d.labels.map(()=>1):d.series[0].values.slice()});
  c.chart=d;
 }
 if(c.kind==='table'){
  c.table=c.table||{cells:[['항목','내용'],['A','설명']],striped:true,headFill:'#DCEAF4',cellFill:'#FFFFFF'};
  c.table.borderEdges=normalizeTableBorders(c.table);
  if(c.table.borderWidth==null||c.table.borderWidth==='')delete c.table.borderWidth;else c.table.borderWidth=clamp(number(c.table.borderWidth,1),0,8);
  const rows=c.table.cells?.length||2,cols=Math.max(1,c.table.cells?.[0]?.length||2);
  const normalizeSizes=(v,n)=>{let raw=Array.isArray(v)&&v.length===n&&v.every(x=>Number.isFinite(+x)&&+x>0)?v.map(Number):Array(n).fill(100/n);const sum=raw.reduce((a,b)=>a+b,0);return Math.abs(sum-100)<1e-6?raw:raw.map(x=>x/sum*100);};
  c.table.colWidths=normalizeSizes(c.table.colWidths,cols);c.table.rowHeights=normalizeSizes(c.table.rowHeights,rows);
  const cleanStyles={};for(const [key,v] of Object.entries(c.table.cellStyles||{})){
   const match=/^(\d+):(\d+)$/.exec(key);if(!match)continue;
   const r=Number(match[1]),col=Number(match[2]);if(r>=rows||col>=cols||!v||typeof v!=='object')continue;
   cleanStyles[key]={fill:v.fill==null?null:hex(v.fill,'#FFFFFF'),gradient:v.gradient&&typeof v.gradient==='object'?{from:hex(v.gradient.from,'#426BA4'),to:hex(v.gradient.to,'#DCEAF4'),angle:clamp(number(v.gradient.angle,90),0,360)}:null,textColor:v.textColor==null?null:hex(v.textColor,'#142638'),bold:!!v.bold,fontSize:v.fontSize==null?null:clamp(number(v.fontSize,18),10,52),fontFamily:['Noto Sans KR','NanumSquare','Malgun Gothic','NanumMyeongjo'].includes(v.fontFamily)?v.fontFamily:null};
  }c.table.cellStyles=cleanStyles;
  const used=new Set();c.table.merges=(Array.isArray(c.table.merges)?c.table.merges:[]).slice(0,40).flatMap(m=>{
   const r=Number(m?.r),col=Number(m?.c),rs=Number(m?.rowspan),cs=Number(m?.colspan);
   if(![r,col,rs,cs].every(Number.isInteger)||rs<1||cs<1||rs*cs<2||r<0||col<0||r+rs>rows||col+cs>cols)return [];
   const coords=[];for(let i=r;i<r+rs;i++)for(let j=col;j<col+cs;j++)coords.push(i+':'+j);
   if(coords.some(k=>used.has(k)))return [];
   coords.forEach(k=>used.add(k));return [{r,c:col,rowspan:rs,colspan:cs}];
  });
 }
 if(c.role==='template-frame'){
  c.frameFill=String(c.frameFill||'var(--soft)').slice(0,50);
  delete c.frameArtwork;c.frameIndex=clamp(number(c.frameIndex,0),0,100);
  c.style.fill=c.style.fill==='transparent'?'transparent':hex(c.style.fill,'#FFFFFF');
 }
 c.parentId=typeof c.parentId==='string'?c.parentId:null;
 // Erasing is non-destructive: retain normalized stroke paths; the renderer builds an alpha mask.
 // Limit untrusted file growth and clamp every coordinate to the owning object's rectangle.
 c.eraseStrokes=(Array.isArray(c.eraseStrokes)?c.eraseStrokes:[]).slice(0,180).map(stroke=>({
  size:clamp(number(stroke?.size,28),4,90),
  points:(Array.isArray(stroke?.points)?stroke.points:[]).slice(0,700).filter(pt=>Array.isArray(pt)&&pt.length===2&&Number.isFinite(Number(pt[0]))&&Number.isFinite(Number(pt[1]))).map(([x,y])=>[clamp(Number(x),0,1),clamp(Number(y),0,1)])
 })).filter(stroke=>stroke.points.length);
 c.linkTo=typeof c.linkTo==='string'?c.linkTo:null;
 return c;
}
const DECOR_ITEMS={
 5:[[1000,277,45,34,'→'],[1000,380,45,34,'→'],[1000,483,45,34,'→'],[1000,586,45,34,'→']],
 6:[[435,127,20,20,'dot'],[435,283,20,20,'dot'],[435,439,20,20,'dot'],[435,595,20,20,'dot']],
 13:[[535,429,57,48,'→']],19:[[61,260,40,40,'✓'],[61,360,40,40,'✓'],[61,460,40,40,'✓'],[61,560,40,40,'✓']],
 23:[[330,652,32,51,'›'],[665,652,32,51,'›'],[999,652,32,51,'›']]
}; // v12.43 장식 ▶(22·25) 없앰
function syncTocDecorLegacy(page){
 if(![5,6].includes(page.templateId)||!page.decorUpgraded)return;
 const n=page.toc?.count||4,items=page.objects.filter(o=>o.role==='toc-entry');
 const visuals=page.objects.filter(o=>o.role==='template-decor');
 // Existing arrows/dots, including user-deleted ones, retain their identities.
 for(let i=0;i<n;i++){
  let marker=visuals.find(o=>o.decorIndex===i);
  if(!marker&&i>=4){marker=blankObject(page.templateId===6?'shape':'text',1000,300,40,40);marker.role='template-decor';marker.decorIndex=i;marker.decorOriginal=page.templateId===6?'dot':'→';marker.text=page.templateId===6?'':'→';marker.locked=false;marker.z=38+i;marker.style.fill=page.templateId===6?'#356A99':'transparent';marker.shapeType=page.templateId===6?'circle':'rect';marker.style.textColor='auto';marker.style.textAlign='center';marker.style.fontSize=34;page.objects.push(marker);}
  if(marker&&items[i]){
   if(page.templateId===5){marker.x=1004;marker.y=items[i].y+Math.max(2,(items[i].h-34)/2);}
   else {marker.x=435;marker.y=items[i].y+Math.max(2,(items[i].h-20)/2);}
  }
 }
 page.objects=page.objects.filter(o=>o.role!=='template-decor'||o.decorIndex==null||o.decorIndex<n);
 if(page.templateId===5){
  const existing=page.objects.filter(o=>o.role==='toc-separator');
  const lines=[];for(let i=0;i<n;i++){
   const entry=items[i],o=existing[i]||blankObject('line',60,300,1000,20);
   o.role='toc-separator';o.locked=false;o.lineDirection='h';o.z=22+i;o.style.stroke='#C2CAD4';o.style.strokeWidth=1.5;
   o.x=60;o.y=Math.min(737,entry.y+entry.h+6);o.w=1000;o.h=20;lines.push(o);
  }
  page.objects=page.objects.filter(o=>o.role!=='toc-separator').concat(lines);
 }else if(!page.objects.some(o=>o.role==='toc-rail')){
  const rail=blankObject('line',435,113,20,550);rail.role='toc-rail';rail.locked=false;rail.lineDirection='v';rail.z=22;rail.style.stroke='#356A99';rail.style.strokeWidth=2;page.objects.push(rail);
 }
}
function promoteStaticDecor(page){
 const source=DECOR_ITEMS[page.templateId];if(!source||page.decorUpgraded)return;
 const decor=source.map(([x,y,w,h,glyph],i)=>{
  const item=blankObject(glyph==='dot'?'shape':'text',x,y,w,h);
  item.role='template-decor';item.decorOriginal=glyph;item.decorIndex=i;item.locked=false;item.z=38+i;
  item.text=glyph==='dot'?'':glyph;item.style.fill=glyph==='dot'?'#356A99':'transparent';
  item.shapeType=glyph==='dot'?'circle':'rect';item.style.textColor='auto';item.style.fontFamily='Malgun Gothic';item.style.fontSize=glyph==='▶'?46:34;
  item.style.fontWeight=700;item.style.textAlign='center';item.style.stroke='transparent';
  return item;
 });
 page.objects.push(...decor);page.decorUpgraded=true;syncTocDecor(page);
}
const TOC_LAYOUTS=new Set([4,5,6,7]);
function tocGeometry(templateId,index,count){
 const n=clamp(Math.round(number(count,4)),2,ADAPTIVE_MAX),i=index;
 if(templateId===4){const cols=n<=3?n:4,rows=Math.ceil(n/cols),gap=12,
  width=(1000-(cols-1)*gap)/cols,h=rows===1?270:rows===2?159:112;
  const onRow=Math.min(cols,n-Math.floor(i/cols)*cols),offset=(cols-onRow)*(width+gap)/2;return {x:Math.round(60+offset+(i%cols)*(width+gap)),y:Math.round(rows===1?365:rows===2?345+Math.floor(i/cols)*175:322+Math.floor(i/cols)*126),w:Math.floor(width),h};}
 if(templateId===5){const gap=n<=4?103:Math.floor(397/(n-1)),h=n<=4?82:52;
  return {x:67,y:Math.round(265+i*gap),w:970,h};}
 if(templateId===6){const gap=n<=4?156:Math.floor(520/(n-1)),h=n<=4?104:62;
  return {x:476,y:Math.round(113+i*gap),w:571,h};}
 const cols=n<=4?2:3,rows=Math.ceil(n/cols),width=(970-(cols-1)*20)/cols,h=rows<=2?153:119;
 const onRow=Math.min(cols,n-Math.floor(i/cols)*cols),offset=(cols-onRow)*(width+20)/2;return {x:Math.round(76+offset+(i%cols)*(width+20)),y:Math.round(225+Math.floor(i/cols)*(rows<=2?225:150)),w:Math.floor(width),h};
}
function tocLegacyGroup(page){
 const id=page.templateId,spots=page.objects.filter(o=>o.role==='template-text'),groups=Array.from({length:id===4?3:4},()=>[]);
 function locate(o){const cx=o.x+o.w/2,cy=o.y+o.h/2;
  if(id===4){if(cy<350||cy>670)return -1;return cx<395?0:cx<750?1:2;}
  if(id===5){if(cy<265||cy>670)return -1;return clamp(Math.round((cy-287)/103),0,3);}
  if(id===6){if(cx<440||cy<105||cy>705)return -1;return clamp(Math.round((cy-135)/156),0,3);}
  if(id===7){if(cy<205||cy>610)return -1;return (cy>=405?2:0)+(cx>550?1:0);}
  return -1;}
 for(const o of spots){const i=locate(o);if(i>=0)groups[i].push(o);}
 return groups;
}
function syncTocStepsLegacy(page,count){
 if(!TOC_LAYOUTS.has(Number(page.templateId)))return;
 const n=clamp(Math.round(number(count,page.templateId===4?3:4)),2,ADAPTIVE_MAX);
 let existing=page.objects.filter(o=>o.role==='toc-entry');
 if(!existing.length){
  const groups=tocLegacyGroup(page),consumed=new Set(groups.flat().map(o=>o.id));
  const originalLinks=groups.map(group=>group.map(o=>o.linkTo).find(Boolean)||null);
  const legacy=groups.map((group,i)=>{
   group.sort((a,b)=>a.y-b.y||a.x-b.x);
   const lines=group.map(o=>String(o.text||'').trim()).filter(Boolean);
    // v12.18.0: keep the same "number → title" order as newly added entries.
    const numberAt=lines.findIndex(l=>/^\d{1,2}$/.test(l));if(numberAt>0)lines.unshift(...lines.splice(numberAt,1));
   const header=(lines[0]||String(i+1).padStart(2,'0'));
   const text=lines.length?lines.join('\n'):String(i+1).padStart(2,'0')+'\n새 목차 항목';
   const first=group[0];const entry=blankObject('shape',80,300,300,120);
   entry.role='toc-entry';entry.locked=false;entry.text=text;entry.linkTo=originalLinks[i];
   entry.style.fill=idFill(page.templateId,i);
   entry.style.stroke=page.templateId===4?'#BFD3E6':'transparent';entry.style.radius=page.templateId===4?14:page.templateId===7?12:4;
   entry.style.textColor='auto';entry.style.fontWeight=600;entry.style.fontSize=page.templateId===5?26:page.templateId===6?24:page.templateId===7?24:22;
   entry.style.textAlign=page.templateId===4?'center':'left';entry.z=58+i;
   return entry;
  });
  page.objects=page.objects.filter(o=>!consumed.has(o.id)&&!( [4,7].includes(page.templateId)&&o.role==='template-frame'));
  existing=legacy;
 }
 const fallbacks=['개요','현황','문제점','개선 방안','추진 계획','사례','기대 효과','마무리','참고 자료'];
 const entries=[];
 for(let i=0;i<n;i++){
  const o=existing[i]||blankObject('shape',60,300,300,120);
  if(!existing[i]){o.role='toc-entry';o.text=String(i+1).padStart(2,'0')+'\n'+fallbacks[i];o.textHtml=null;o.style.fill=idFill(page.templateId,i);o.style.stroke=page.templateId===4?'#BFD3E6':'transparent';o.style.radius=page.templateId===4?14:10;o.style.textColor='auto';o.style.textAlign=page.templateId===4?'center':'left';o.style.fontWeight=650;o.locked=false;}
  const geom=tocGeometry(page.templateId,i,n);
  Object.assign(o,geom);o.z=58+i;o.role='toc-entry';o.style.fontSize=n>5?19:page.templateId===5?27:page.templateId===6?24:23;
  entries.push(o);
 }
 page.objects=page.objects.filter(o=>o.role!=='toc-entry').concat(entries);
 page.toc={count:n};if(page.decorUpgraded)syncTocDecor(page);
}
// Content-aware geometry shared by editor, thumbnails, presentation and export.
let layoutMeasureContext;
function measureText(value,size=22,family='Noto Sans KR',weight=600){
 if(!layoutMeasureContext&&typeof document!=='undefined')try{layoutMeasureContext=document.createElement('canvas').getContext('2d');}catch(_){}
 if(layoutMeasureContext){layoutMeasureContext.font=`${Math.round(weight/100)*100} ${size}px "${family}", "Noto Sans CJK KR", "Malgun Gothic", sans-serif`;return layoutMeasureContext.measureText(String(value)).width;}
 return [...String(value)].reduce((n,c)=>n+(/[\x00-\x7F]/.test(c)?.61:1),0)*size;
}
function layoutTextHeight(o,width,size,padding=8){
 const richSize=Math.max(0,...[...String(o.textHtml||'').matchAll(/font-size\s*:\s*(\d+)px/g)].map(m=>Number(m[1])));
 const font=Math.max(size,richSize),available=Math.max(12,width-24);let rows=0;
 for(const line of String(o.text||'').split('\n')){let part='',count=1;for(const c of line){if(part&&measureText(part+c,font,o.style?.fontFamily,o.style?.fontWeight)>available){count++;part=c;}else part+=c;}rows+=count;}
 return Math.ceil(Math.max(1,rows)*font*1.2+padding*2);
}
function adaptiveRole(page){return [5,6].includes(page.templateId)?'toc-entry':page.templateId===16?'timeline-step':page.templateId===17?'cycle-step':null;}
function adaptiveSignature(page){const role=adaptiveRole(page);return JSON.stringify(page.objects.filter(o=>o.role===role).map(o=>[o.id,o.x,o.y,o.w,o.h,o.style?.fontSize,o.locked]));}
function adaptiveCheck(page){
 const role=adaptiveRole(page);if(!role)return [];
 const items=page.objects.filter(o=>o.role===role&&!o.hidden),issues=[];
 for(const o of items){const circular=role==='cycle-step',pad=circular?Math.ceil(o.h*.17):(o.layoutPadding??8),width=circular?o.w*.70:o.w;
  if(layoutTextHeight(o,width,o.style?.fontSize||22,pad)>o.h+1)issues.push({id:o.id,type:'text',message:'글자가 상자 높이를 넘습니다.'});
  if(o.x<0||o.y<0||o.x+o.w>W||o.y+o.h>H-55)issues.push({id:o.id,type:'bounds',message:'페이지 본문 영역을 넘습니다.'});
 }
 for(let i=0;i<items.length;i++)for(let j=i+1;j<items.length;j++){const a=items[i],b=items[j];if(role==='cycle-step'?Math.hypot(a.x+a.w/2-b.x-b.w/2,a.y+a.h/2-b.y-b.h/2)<(a.w+b.w)/2+4:a.x<b.x+b.w+4&&a.x+a.w+4>b.x&&a.y<b.y+b.h+4&&a.y+a.h+4>b.y)issues.push({id:a.id,type:'overlap',message:'항목 사이 공간이 부족합니다.'});}
 return issues;
}
function distributeAdaptive(page,items,{x,y,w,h,columns=1,gap=8}){
 const rows=Math.ceil(items.length/columns),columnGap=page.templateId===6?42:page.templateId===16?64:36,cw=(w-(columns-1)*columnGap)/columns;
 let solution=null;
 for(let font=24;font>=20;font--){const padding=font===20?3:font===21?4:6,groups=[];let fits=true;
  for(let col=0;col<columns;col++){
   const group=items.slice(col*rows,(col+1)*rows);const heights=group.map(o=>layoutTextHeight(o,cw,o.layoutManualFont?o.style.fontSize:font,padding));
   const need=heights.reduce((a,b)=>a+b,0)+Math.max(0,group.length-1)*gap;if(need>h)fits=false;
   groups.push({group,heights,need});
  }
  solution={font,padding,groups};if(fits)break;
 }
 solution.groups.forEach(({group,heights:rawHeights,need:rawNeed},col)=>{
  // v12.18.0: equal item heights give a regular list rhythm instead of uneven boxes.
  const uniH=Math.max(...rawHeights),uniNeed=uniH*group.length+Math.max(0,group.length-1)*gap,useUni=uniNeed<=h&&uniH<=Math.min(...rawHeights)*1.9;
  const heights=useUni?rawHeights.map(()=>uniH):rawHeights,need=useUni?uniNeed:rawNeed;
  const spare=Math.max(0,h-need),addition=Math.min(28,spare/Math.max(1,group.length)),extraGap=group.length>1?Math.min(28,(spare-addition*group.length)/(group.length-1)):0;let yy=y;
  group.forEach((o,i)=>{o.x=Math.round(x+col*(cw+columnGap));o.y=Math.round(yy);o.w=Math.floor(cw);o.h=Math.ceil(heights[i]+addition);if(!o.layoutManualFont)o.style.fontSize=solution.font;o.layoutFont=o.style.fontSize;o.layoutPadding=solution.padding;o.layoutColumn=col;yy+=o.h+gap+extraGap;});
 });
 page.adaptiveLayout={...(page.adaptiveLayout||{}),version:1,columns};
}
function syncTocSteps(page,count){
 const before=new Map(page.objects.filter(o=>o.role==='toc-entry').map(o=>[o.id,clone(o)]));
 syncTocStepsLegacy(page,count);
 if(![5,6].includes(page.templateId))return;
 const items=page.objects.filter(o=>o.role==='toc-entry');
 for(const o of items){const old=before.get(o.id);if(old){o.style=old.style;o.locked=old.locked;o.layoutManualFont=old.layoutManualFont||old.layoutFont!=null&&old.layoutFont!==old.style.fontSize;}else o.style.fontSize=24;}
 let columns=page.adaptiveLayout?.columns===2&&!page.adaptiveLayout?.autoColumns?2:1;
 const area=page.templateId===5?{x:67,y:246,w:934,h:474,gap:6}:{x:476,y:106,w:574,h:598,gap:6};
 distributeAdaptive(page,items,{...area,columns});
 // v12.18.0: when one column cannot hold every entry, switch to two columns automatically.
 let auto=false;if(columns===1&&items.length>=7){const hs=items.map(o=>o.h);if(Math.max(...hs)-Math.min(...hs)>4||items.some(o=>layoutTextHeight(o,o.w,o.style.fontSize,o.layoutPadding??6)>o.h+1||o.style.fontSize<21)){columns=2;auto=true;distributeAdaptive(page,items,{...area,columns});}}
 page.adaptiveLayout.autoColumns=auto;
 syncTocDecor(page);page.adaptiveLayout.signature=adaptiveSignature(page);
}
function syncTocDecor(page){
 if(![5,6].includes(page.templateId)||!page.decorUpgraded)return;
 const items=page.objects.filter(o=>o.role==='toc-entry'),visuals=page.objects.filter(o=>o.role==='template-decor');
 const existingLines=page.objects.filter(o=>o.role==='toc-separator'),existingRails=page.objects.filter(o=>o.role==='toc-rail');
 page.objects=page.objects.filter(o=>!['toc-separator','toc-rail'].includes(o.role)&&!(o.role==='template-decor'&&o.decorIndex>=items.length));
 items.forEach((entry,i)=>{let marker=visuals.find(o=>o.decorIndex===i);
  if(!marker&&(i>=4||!page.adaptiveLayout?.signature)){marker=blankObject(page.templateId===6?'shape':'text',0,0,20,20);Object.assign(marker,{role:'template-decor',decorIndex:i,decorOriginal:page.templateId===6?'dot':'→',text:page.templateId===6?'':'→',locked:false,z:38+i,shapeType:page.templateId===6?'circle':'rect'});marker.style.fill=page.templateId===6?'#356A99':'transparent';marker.style.stroke='transparent';marker.style.fontSize=28;marker.style.textAlign='center';const look=visuals.find(v=>v.decorIndex===0&&v.style);if(look)for(const k of ['fill','textColor','fontFamily','fontSize','fontWeight'])marker.style[k]=look.style[k];page.objects.push(marker);}
  if(marker){marker.w=page.templateId===6?16:30;marker.h=page.templateId===6?16:32;marker.x=page.templateId===6?entry.x-38:entry.x+entry.w+4;marker.y=entry.y+(entry.h-marker.h)/2;}
  if(page.templateId===5){const line=existingLines[i]||blankObject('line',0,0,100,20);Object.assign(line,{role:'toc-separator',locked:false,lineDirection:'h',z:22,x:entry.x,y:entry.y+entry.h-8,w:entry.w+34,h:20});line.style.stroke='#97A8B8';line.style.strokeWidth=1;page.objects.push(line);}
 });
 if(page.templateId===6){const columns=[...new Set(items.map(o=>o.layoutColumn||0))];for(const col of columns){const group=items.filter(o=>(o.layoutColumn||0)===col),first=group[0],last=group.at(-1),line=existingRails[col]||blankObject('line',0,0,20,200);Object.assign(line,{role:'toc-rail',locked:false,lineDirection:'v',z:22,x:first.x-40,y:first.y+first.h/2-10,w:20,h:last.y+last.h/2-(first.y+first.h/2)+20});line.style.stroke='#356A99';line.style.strokeWidth=2;page.objects.push(line);}}
}
function syncTimelineSteps(page,count){
 const before=new Map(page.objects.filter(o=>o.role==='timeline-step').map(o=>[o.id,clone(o)]));
 syncTimelineStepsLegacy(page,count);const items=page.objects.filter(o=>o.role==='timeline-step');
 for(const o of items){const old=before.get(o.id);if(old){o.style=old.style;o.locked=old.locked;o.layoutManualFont=old.layoutManualFont||old.layoutFont!=null&&old.layoutFont!==old.style.fontSize;}}
 // Keep the proven single-column timeline; only expanded/long text needs reflow.
 if(page.adaptiveLayout?.columns===2||items.some((o,i)=>i&&o.y<items[i-1].y+items[i-1].h+2)||items.some(o=>layoutTextHeight(o,o.w,o.style.fontSize,5)>o.h))distributeAdaptive(page,items,{x:532,y:106,w:510,h:598,columns:page.adaptiveLayout?.columns===2?2:1,gap:6});
 page.adaptiveLayout={...(page.adaptiveLayout||{}),version:1,signature:adaptiveSignature(page)};
}
function syncCycleSteps(page,count){
 if(page.templateId!==17)return;
 const n=clamp(Math.round(number(count,3)),2,ADAPTIVE_MAX),old=page.objects.filter(o=>o.role==='cycle-step'),labels=['기획','실행','점검','개선','공유','확장','정리','다음 단계','피드백'],accent=page.cycle?.color||'#286B5A';
 page.objects=page.objects.filter(o=>!['cycle-step','cycle-label'].includes(o.role));
 const size=n<=4?142:n<=6?132:n<=8?116:108;
 for(let i=0;i<n;i++){
  const rad=(n===2?Math.PI:-Math.PI/2)+2*Math.PI*i/n,cx=560+320*Math.cos(rad),cy=482+(n>=7?174:164)*Math.sin(rad),o=old[i]||blankObject('shape',0,0,size,size);
  Object.assign(o,{kind:'shape',role:'cycle-step',shapeType:'circle',x:Math.round(cx-size/2),y:Math.round(cy-size/2),w:size,h:size,z:28+i});
  if(!old[i]){o.text=labels[i];o.locked=true;o.style.fill=i===0?accent:(page.cycle?.secondaryFill||'#E6F2F0');o.style.textColor='auto';o.style.textAlign='center';o.style.fontSize=24;o.style.fontWeight=650;}
  o.layoutManualFont=o.layoutManualFont||o.layoutFont!=null&&o.layoutFont!==o.style.fontSize;
  if(!o.layoutManualFont){o.style.fontSize=24;while(o.style.fontSize>20&&layoutTextHeight(o,size*.70,o.style.fontSize,Math.ceil(size*.17))>size)o.style.fontSize--;}
  o.layoutFont=o.style.fontSize;page.objects.push(o);
 }
 page.cycle={...page.cycle,count:n,color:accent};page.adaptiveLayout={...(page.adaptiveLayout||{}),version:1,signature:adaptiveSignature(page)};
}
function adaptiveSplit(page){
 const role=adaptiveRole(page),items=page.objects.filter(o=>o.role===role);if(items.length<4)return null;
 const half=Math.ceil(items.length/2),first=clone(page),second=clone(page);second.id=uid('page');second.title=page.title+' · 이어서';
 const groups=[items.slice(0,half),items.slice(half)];
 [first,second].forEach((p,index)=>{
  p.objects=p.objects.filter(o=>o.role!==role&&!['template-decor','toc-separator','toc-rail'].includes(o.role)).concat(clone(groups[index]));
  if(index){const ids=new Map(p.objects.map(o=>[o.id,uid('obj')]));for(const o of p.objects){if(o.parentId&&ids.has(o.parentId))o.parentId=ids.get(o.parentId);o.id=ids.get(o.id);}}
  p.adaptiveLayout={columns:1};const sync=role==='cycle-step'?syncCycleSteps:role==='timeline-step'?syncTimelineSteps:syncTocSteps;sync(p,groups[index].length);
 });
 return [first,second];
}

function idFill(templateId,i){return templateId===4?['#DDEAF7','#E2F2ED','#F4E8D7','#E8E2F3'][i%4]:templateId===7?['#E5F0FA','#E8F2EB','#F1E8F4','#FAEFDE'][i%4]:'#F2F6FB';}
function createPage(template,palette,pageIndex=0){SAMPLE_USED.clear();
 const objects=[];
 // v12.17.3: native editable renewal assets. Never flatten a page into a screenshot.
 if(Array.isArray(template.sceneObjects)){
   const allScene=[];
   for(const [index,source] of template.sceneObjects.entries()){
     if(!source||!['shape','text','image','line'].includes(source.kind))continue;
     const item=blankObject(source.kind,source.x,source.y,source.w,source.h);
     item.role=source.role||'renewal-item';item.locked=!!source.locked;
     item.z=Number(source.z)||30+index;item.text=source.text||'';
     item.shapeType=source.shapeType||'rect';item.style={...item.style,...source.style};
     // A curated design can be previewed or inserted with a different palette.
     if(template.sceneBasePalette&&template.recommendedThemeId!==palette.id){
       const base=template.sceneBasePalette;
       for(const key of ['fill','stroke','textColor']){
         const val=item.style[key];if(typeof val!=='string')continue;
         for(const role of ['accent','fg','panel','soft','tint','rule','muted']){
           if(base[role]&&val.toUpperCase()===String(base[role]).toUpperCase()&&palette[role]){item.style[key]=palette[role];break;}
         }
       }
     }
     if(source.kind==='image'&&source.media)item.media={...item.media,...source.media};
     allScene.push(item);
   }
   objects.push(...allScene);
 }

 (template.texts||[]).forEach((t,i)=>objects.push(textBox(t,i,pageIndex,palette,template.id)));
 for(const [i,s] of (template.slots||[]).entries()){
   const [x,y,w,h]=s,kind=[22,23,24,25].includes(template.id)?'video':'image';
   const obj=blankObject(kind,x,y,w,h);obj.locked=true;obj.role='media-slot';obj.z=20+i;obj.style.radius=template.id===2?10:8;objects.push(obj);
 }
 // Transfer every curated SVG card frame into an explicit selectable object.
 // Interior text is a separate object but is attached for coherent moving/resizing.
 for(const [i,f] of (template.frames||[]).entries()){
  const o=blankObject('shape',f.x,f.y,f.w,f.h);o.locked=true;o.role='template-frame';o.z=12+i;
  o.text='';o.frameFill=f.fill||'var(--soft)';o.frameIndex=i;o.style.fill='transparent';if(template.id===28)o.z=26+i;
  o.style.stroke=f.kind==='circle'?(f.stroke||'transparent'):'transparent';o.style.strokeWidth=f.strokeWidth||1.5;o.style.radius=f.radius||0;o.shapeType=f.kind==='circle'?'circle':f.radius?'rounded':'rect';
  o.linkHint=f.jump||null;objects.push(o);
  for(const text of objects.filter(x=>x.role==='template-text')){
   const cx=text.x+text.w/2,cy=text.y+text.h/2;
   if(cx>=f.x&&cx<=f.x+f.w&&cy>=f.y&&cy<=f.y+f.h&&!text.parentId)text.parentId=o.id;
  }
 }
 // Malfoy main form: the entire rounded card is a single, lockable, movable shape.
 // Its title and subtitle are part of the shape, not separate text objects.
 if(template.id===21){
  const cards=[
    ['핵심 방향','지금 필요한 변화를 정리합니다.'],
    ['실행 계획','단계별 우선순위를 설정합니다.'],
    ['성과 확인','진행 결과를 한눈에 봅니다.']
  ];
  for(let i=0;i<3;i++){
    const o=blankObject('shape',60+i*340,628,319,104);
    o.locked=true;o.role='template-card';o.shapeType='rounded';o.z=50+i;
    o.style.fill=i===1?(palette.tint||palette.soft||'#E9F0FD'):(palette.soft||palette.tint||'#F0F4FA');o.style.stroke=palette.rule||'#D1DDEB';
    o.style.textColor='auto';o.style.fontFamily='Noto Sans KR';o.style.fontSize=24;
    o.style.fontWeight=600;o.style.radius=12;
    o.text=cards[i].join('\n');o.textHtml='<strong>'+cards[i][0]+'</strong><br><span style="font-size:17px;font-weight:400">'+cards[i][1]+'</span>';objects.push(o);
  }
 }
 // Templates with structured content must not also show the old example cells or graph labels.
 if(template.id===14)for(let i=objects.length-1;i>=0;i--){
   const o=objects[i];if(o.role==='template-text'&&o.y>=254&&o.y<=633)objects.splice(i,1);
 }
 if(template.id===18||template.chartType)for(let i=objects.length-1;i>=0;i--){
   const o=objects[i];if(o.role==='template-text'&&o.y>=255&&o.y<=700)objects.splice(i,1);
 }
 if(template.id===16){
  // Existing static event labels are replaced by editable step objects.
  for(let i=objects.length-1;i>=0;i--){const o=objects[i];if(o.role==='template-text'&&o.x>=510&&o.y>95&&o.y<680)objects.splice(i,1);}
 }
 if(template.id===17){
   // The three original circles and their old connector shapes are replaced by editable steps.
   for(let i=objects.length-1;i>=0;i--){const o=objects[i];
     if(o.role==='template-frame'||o.role==='template-text'&&o.y>250&&o.y<660)objects.splice(i,1);
   }
 }
 const kinds={14:'table',18:'chart'};if(template.chartType)kinds[template.id]='chart';
 if(kinds[template.id]){
   const box=blankObject(kinds[template.id],60,template.id===14?254:315,1000,template.id===14?370:340);box.locked=true;box.role='data-slot';box.z=25;if(template.chartType){box.y=270;box.h=440;box.chart.type=template.chartType;box.chart.showValues=true;}if(template.id===14){box.table={cells:[['비교 항목','기본 구성','확장 구성'],['목표','핵심 정보 전달','상세 데이터 공유'],['준비 과정','내용과 이미지','표·그래프·영상'],['활용 방식','일반 프레젠테이션','상호작용형 발표']],striped:true,headFill:palette.tint||palette.soft||'#D7EAF9',cellFill:palette.panel||'#FFFFFF'};}objects.push(box);
 }
 // v12.20: generic template objects. Colours may be palette tokens (@accent, @ink, @paper, @soft, @tint, @rule, @muted, @accent2).
 if(Array.isArray(template.objects)){
  const P={paper:palette.panel||'#FFFFFF',ink:palette.fg||'#1C2C40',accent:palette.accent||'#2D5BD8',accent2:palette.accent2||'#E4572E',soft:palette.soft||'#EEF3FA',tint:palette.tint||'#E4ECFD',rule:palette.rule||'#D4DDEA',muted:palette.muted||'#66778A'};
  // @hl: a highlight that always stands apart from the accent (warm unless the accent itself is warm).
  {const a=hex(P.accent,'#2D5BD8'),r=parseInt(a.slice(1,3),16),g=parseInt(a.slice(3,5),16),b=parseInt(a.slice(5,7),16);P.hl=r>g+40&&r>b+40?'#1E6FD9':'#E4572E';}
  const tok=v=>typeof v==='string'&&v[0]==='@'?(P[v.slice(1)]||'#888888'):v,keys=new Map(),made=[];
  for(const [i,spec] of template.objects.entries()){
   const o=blankObject(spec.kind,spec.x,spec.y,spec.w,spec.h);
   for(const [k,v] of Object.entries(spec))if(!['kind','x','y','w','h','style','key','parent'].includes(k))o[k]=clone(v);
   o.style={...o.style,...Object.fromEntries(Object.entries(spec.style||{}).map(([k,v])=>[k,tok(v)]))};
   if(o.chart){if(Array.isArray(o.chart.series))o.chart.series=o.chart.series.map(s=>({...s,color:tok(s.color)}));if(o.chart.highlightColor)o.chart.highlightColor=tok(o.chart.highlightColor);}
   if(o.table){o.table.headFill=tok(o.table.headFill);o.table.cellFill=tok(o.table.cellFill);}
   o.z=spec.z??(30+i);o.locked=spec.locked??true;o.role=spec.role||(spec.kind==='text'?'template-text':'renewal-item');
   if(spec.key)keys.set(spec.key,o.id);made.push([o,spec.parent]);objects.push(o);
  }
  for(const [o,parent] of made)if(parent)o.parentId=keys.get(parent)||null;
 }
 if(template.chartExplain){
   const chart=blankObject('chart',60,262,640,452);chart.locked=true;chart.role='data-slot';chart.z=25;
   chart.chart={type:'bar',labels:['2023','2024','2025','2026'],series:[{name:'처리 건수',color:palette.accent||'#337CB3',values:[1240,1580,2110,2690]}],xLabel:'연도',yLabel:'건수',showValues:true,showLegend:false};
   chart.style.fill='#FFFFFF';chart.style.radius=12;objects.push(chart);
   const card=blankObject('shape',728,262,332,452);card.role='template-card';card.locked=true;card.z=24;card.shapeType='rounded';card.text='';card.style.fill=palette.soft||palette.tint||'#F1F5FA';card.style.stroke=palette.rule||'#D5DEE8';card.style.radius=14;objects.push(card);
   const add=(role,text,y,h,size,weight,color)=>{const t=blankObject('text',752,y,288,h);t.role=role;t.locked=true;t.z=40;t.text=text;t.parentId=card.id;Object.assign(t.style,{fontSize:size,fontWeight:weight,textColor:color||'auto',fill:'transparent',stroke:'transparent',textAlign:'left'});objects.push(t);return t;};
   add('explain-label','핵심 수치',286,30,17,700,palette.accent||'auto');
   add('explain-number','+117%',318,80,58,800,palette.accent||'auto');
   add('explain-caption','2023년 대비 2026년 처리 건수',400,32,17,500);
   add('explain-heading','해석',454,30,19,800);
   add('explain-body','전자 접수 비중이 늘면서 처리 건수가 4년 연속 증가했습니다.',486,82,19,400);
   add('explain-heading','시사점',580,30,19,800);
   add('explain-body','인력 재배치와 검수 자동화를 함께 검토해야 합니다.',612,82,19,400);
 }
 if(template.flowVariant&&flowCore()){
   const flow=blankObject('flow',template.flowBox?.[0]??300,template.flowBox?.[1]??236,template.flowBox?.[2]??520,template.flowBox?.[3]??514);
   flow.role='data-slot';flow.locked=true;flow.z=25;flow.flow=flowCore().create(template.flowVariant);objects.push(flow);
 }
 const page={id:uid('page'),title:template.name,templateId:template.id,themeId:palette.id,pageBgColor:template.id===20?(palette.accent||'#00764F'):null,gradient:{enabled:!!palette.pageGradient,from:palette.pageGradient?.[0]||'#EDF4FC',to:palette.pageGradient?.[1]||'#FFFFFF',angle:palette.pageGradient?.[2]||125,opacity:100},objects,transition:{type:'fade',duration:650},notes:''};
 if(template.id===16){page.timeline={count:4};syncTimelineSteps(page,4);}
 if(template.id===17){page.cycle={count:3,color:palette.accent||'#287255',secondaryFill:palette.tint||palette.soft||'#E6F2F0'};syncCycleSteps(page,3);}
 if(TOC_LAYOUTS.has(template.id))syncTocSteps(page,template.id===4?3:4);
 promoteStaticDecor(page);
 { const LITE={'NanumBarunGothic':'Pretendard','Noto Sans KR':'Pretendard','NanumMyeongjo':'Gowun Batang','NanumSquareRound':'NanumSquare'};for(const o of page.objects)if(o.style&&LITE[o.style.fontFamily])o.style.fontFamily=LITE[o.style.fontFamily]; } // v12.31 Lite sample fonts
 return page;
}
function syncTimelineStepsLegacy(page,count){
 if(page.templateId!==16)return;
 const n=clamp(Math.round(number(count,4)),2,ADAPTIVE_MAX);
 const existing=page.objects.filter(o=>o.role==='timeline-step');
 const legacyTexts=page.objects.filter(o=>o.role==='template-text'&&o.x>=510&&o.y>95&&o.y<690);
 const legacyGroups=Array.from({length:4},()=>[]);
 for(const obj of legacyTexts){const centers=[138,294,450,606];const center=obj.y+obj.h/2;let idx=0;
  for(let j=1;j<4;j++)if(Math.abs(center-centers[j])<Math.abs(center-centers[idx]))idx=j;
  legacyGroups[idx].push(obj);
 }
 const preservedLegacy=legacyGroups.map(group=>group.sort((a,b)=>a.y-b.y).map(x=>x.text.trim()).filter(Boolean).join(' · ').slice(0,190));
 const fallback=['준비 · 방향 설정','기획 · 자료 수집','제작 · 콘텐츠 완성','검토 · 최종 점검','발표 · 공유','피드백 · 개선','성과 · 기록','다음 일정','후속 관리'];
 page.objects=page.objects.filter(o=>o.role!=='timeline-step' && !(o.role==='template-text'&&o.x>=510&&o.y>95&&o.y<690));
 for(let i=0;i<n;i++){
  const centerY=138+468*i/(n-1),step=existing[i]||blankObject('shape',530,0,505,70);
  step.kind='shape';step.role='timeline-step';step.locked=true;step.shapeType='rounded';step.x=532;step.y=Math.round(centerY-31);
  step.w=510;step.h=62;step.z=54+i;
  if(!existing[i]){step.text=preservedLegacy[i]||((i+1)+'단계 · '+fallback[i]);step.textHtml=null;step.style.fill='#E8F1F7';step.style.stroke='transparent';step.style.radius=12;step.style.textColor='auto';step.style.fontSize=22;step.style.fontWeight=600;}
  page.objects.push(step);
 }
 page.timeline={...page.timeline,count:n};
}
function syncCycleStepsLegacy(page,count){
 if(page.templateId!==17)return;
 const n=clamp(Math.round(number(count,3)),2,ADAPTIVE_MAX);
 const previous=(page.objects||[]).filter(o=>o.role==='cycle-step');
 const labels=['기획','실행','점검','개선','공유','확장','정리','다음 단계'];
 page.objects=page.objects.filter(o=>!['cycle-step','cycle-label'].includes(o.role));
 const accent=page.cycle?.color||'#286B5A';
 for(let i=0;i<n;i++){
   const rad=-Math.PI/2+(2*Math.PI*i/n),cx=560+300*Math.cos(rad),cy=480+175*Math.sin(rad),size=116;
   const shape=previous[i]||blankObject('shape',0,0,size,size);
   Object.assign(shape,{kind:'shape',role:'cycle-step',locked:true,shapeType:'circle',x:Math.round(cx-size/2),y:Math.round(cy-size/2),w:size,h:size,z:28+i});
   if(!shape.text||shape.text==='새로운 내용을 입력하세요')shape.text=labels[i];shape.style.fill=i===0?accent:(page.cycle?.secondaryFill||'#E6F2F0');shape.style.textColor='auto';shape.style.radius=58;
   shape.style.textAlign='center';shape.style.fontSize=25;
   page.objects.push(shape);
 }
 page.cycle={...page.cycle,count:n,color:accent};
}
function createProject(catalog,palettes,videoSrc=''){
 const palette=palettes?.find(p=>p.id==='user-ice-navy-coral')||palettes?.[0]||PALETTES_FALLBACK[0];
 const ids=[1,2,4,9,10,12,14,18,22,21];
 const pages=ids.map((id,i)=>createPage(catalog.find(t=>t.id===id),palette,i));const tab=pages[6];tab.objects=tab.objects.filter(o=>o.role!=='template-text'||o.y<190||o.y>=740);tab.title='07 · 구성 방식 비교';
 pages[0].title='01 · 새롭게 시작하는 제안';pages[1].title='02 · 시각적 스토리텔링';pages[2].title='03 · 바로 이동하는 목차';
 pages[8].title='09 · 영상 프레젠테이션';pages[9].title='10 · 대형 미디어 메인형 카드';
 // First page theme uses navy reference; cinematic pages use darker palette.
 for(const i of [8,9])pages[i].themeId='pro-night-teal';
 const video=pages[8].objects.find(o=>o.kind==='video');if(video&&videoSrc)video.media.src=videoSrc,video.media.name='오리지널 배경 영상.mp4',video.media.muted=true,video.media.poster=typeof window!=='undefined'?(window.__DEMO_POSTER||''):'';
 const hub=pages[2].objects.filter(o=>o.role==='toc-entry');
 for(let i=0;i<3&&i<hub.length;i++)hub[i].linkTo=pages[[3,6,8][i]].id;
 const nav=pages[9].objects.find(o=>o.kind==='text'&&o.style.fontSize>=22);if(nav)nav.linkTo=pages[0].id;
 return {version:2,id:uid('project'),title:'페이지 공방 · 새로운 프로젝트',pages,currentPageId:pages[0].id};
}
function validateProject(raw){
 if(!raw||raw.version!==2||!Array.isArray(raw.pages)||!raw.pages.length||raw.pages.length>120)throw Error('지원하지 않는 프로젝트 형식입니다.');
 const project=clone(raw),ids=new Set();
 for(const p of project.pages){if(!p.id||ids.has(p.id))throw Error('페이지 식별자가 중복됩니다.');ids.add(p.id);if(!Array.isArray(p.objects))p.objects=[];if(p.templateId===20)p.objects=p.objects.filter(o=>!(o&&o.role==='template-decor'&&String(o.text||'').trim()==='→')); // v12.38
  if(p.templateId===107)for(const o of p.objects)if(o&&o.kind==='shape'&&o.x===60&&o.y===5&&(o.w===20||o.w===9)&&o.h===770){o.x=40;o.w=9;} // v12.34
  const objectIds=new Set();p.objects=p.objects.map(o=>normalizeObj(o));for(const o of p.objects){if(objectIds.has(o.id))throw Error('객체 ID 중복');objectIds.add(o.id);}
  if(p.pageBgColor&&!isHex(p.pageBgColor))p.pageBgColor=null;
  if(!p.gradient)p.gradient={enabled:false,from:'#FFFFFF',to:'#FFFFFF',angle:90,opacity:100};
  p.gradient.from=hex(p.gradient.from,'#FFFFFF');p.gradient.to=hex(p.gradient.to,'#FFFFFF');
  p.gradient.angle=clamp(number(p.gradient.angle,90),0,360);
  // Upgrade older Malfoy cards only when the child is the original attached text.
  if(p.templateId===21){const removed=new Set();for(const card of p.objects.filter(o=>o.role==='template-card')){
   const children=p.objects.filter(o=>o.parentId===card.id&&o.role==='template-text');
   if(children.length===1){const text=children[0];card.text=text.text||'';card.textHtml=text.textHtml||null;
    card.style.fontFamily=text.style.fontFamily||card.style.fontFamily;card.style.fontSize=text.style.fontSize||24;
    card.style.fontWeight=text.style.fontWeight||600;card.style.textColor=text.style.textColor||'auto';removed.add(text.id);}
  }if(removed.size)p.objects=p.objects.filter(o=>!removed.has(o.id));}
  if([22,25].includes(Number(p.templateId)))p.objects=p.objects.filter(o=>!(o.role==='template-decor'&&String(o.text||'').trim()==='▶')); // v12.43 장식 ▶ 없앰
  if(!p.decorUpgraded)promoteStaticDecor(p);
  if(TOC_LAYOUTS.has(Number(p.templateId))){if(!p.toc||!p.objects.some(o=>o.role==='toc-entry'))syncTocSteps(p,p.toc?.count||(p.templateId===4?3:4));else p.toc.count=clamp(Math.round(number(p.toc.count,p.objects.filter(o=>o.role==='toc-entry').length)),2,8);}
  if(p.templateId===16){p.timeline||={count:Math.max(2,p.objects.filter(o=>o.role==='timeline-step').length||4)};p.timeline.count=clamp(Math.round(number(p.timeline.count,4)),2,8);}
  if(p.templateId===17){if(!p.cycle)p.cycle={count:3,color:'#287255'};p.cycle.count=clamp(Math.round(number(p.cycle.count,3)),2,8);p.cycle.color=hex(p.cycle.color,'#287255');}
  if(!p.transition)p.transition={type:'fade',duration:650};p.transition.duration=clamp(number(p.transition.duration,650),100,4000);
  if(!['fade','none','slide-left','slide-right','slide-up','slide-down','blur'].includes(p.transition.type))p.transition.type='fade';
 }
 for(const p of project.pages)for(const o of p.objects)if(o.linkTo&&!ids.has(o.linkTo))o.linkTo=null;
 if(!ids.has(project.currentPageId))project.currentPageId=project.pages[0].id;
 return project;
}
function reorder(pages,id,delta){const i=pages.findIndex(p=>p.id===id);const j=i+delta;if(i>=0&&j>=0&&j<pages.length)[pages[i],pages[j]]=[pages[j],pages[i]];}
function duplicatePage(page){const copyPage=clone(page),oldId=copyPage.id;copyPage.id=uid('page');copyPage.title=page.title+' 복사';const newIds=new Map(copyPage.objects.map(o=>[o.id,uid('obj')]));copyPage.objects.forEach(o=>{if(o.parentId&&newIds.has(o.parentId))o.parentId=newIds.get(o.parentId);o.id=newIds.get(o.id);if(o.linkTo===oldId)o.linkTo=copyPage.id;});return copyPage;}
function deletePage(project,id){if(project.pages.length===1){const empty={id:uid('page'),title:'빈 페이지',templateId:0,themeId:project.pages[0].themeId,gradient:{enabled:false,from:'#FFFFFF',to:'#FFFFFF',angle:90,opacity:100},objects:[],transition:{type:'fade',duration:650},notes:''};project.pages=[empty];project.currentPageId=empty.id;return;}
 const idx=project.pages.findIndex(p=>p.id===id);if(idx<0)return;project.pages.splice(idx,1);for(const p of project.pages)for(const o of p.objects)if(o.linkTo===id)o.linkTo=null;if(project.currentPageId===id)project.currentPageId=project.pages[Math.min(idx,project.pages.length-1)].id;
}
// Template changes are content transactions, not replacements of the entire page.
// All meaningful content is either reused inside the new layout, freely placed,
// or parked invisibly on the same page as an explicit recoverable item.
function isContentObject(o){
 if(o.unplaced)return true;
 // Template artwork is normally decoration, but an edited frame or footer
 // card contains real user data and must survive a layout change.
 if(o.role==='template-frame')return !!(String(o.text||'').trim()||String(o.textHtml||'').trim()||o.linkTo);
 if(o.role==='template-card'){
  const untouched=[
   ['핵심 방향','지금 필요한 변화를 정리합니다.'],
   ['실행 계획','단계별 우선순위를 설정합니다.'],
   ['성과 확인','진행 결과를 한눈에 봅니다.']
  ];
  const text=String(o.text||'').trim().replace(/\r\n/g,'\n');
  return !untouched.some(([head,sub])=>{
   const sampleHtml='<strong>'+head+'</strong><br><span style="font-size:17px;font-weight:400">'+sub+'</span>';
   return text===head+'\n'+sub&&(!o.textHtml||o.textHtml===sampleHtml);
  })||!!o.linkTo;
 }
 if(['toc-separator','toc-rail'].includes(o.role))return false;
 if(o.role==='template-decor')return !!o.linkTo||String(o.text||'')!==String(o.decorOriginal==='dot'?'':o.decorOriginal||'');
 if(o.role==='toc-entry'&&!o.text&&!o.linkTo)return false;
 if(o.role==='cycle-step'&&!o.text&&!o.linkTo)return false;
 if(['image','video','audio'].includes(o.kind))return !!(o.media&&(o.media.src||o.media.assetRef||o.media.poster||o.media.posterRef));
 if(o.kind==='table'||o.kind==='chart'||o.kind==='flow')return true;
 if(o.kind==='text'||o.kind==='shape')return !!(String(o.text||'').trim()||String(o.textHtml||'').trim()||o.linkTo||o.role==='user'&&o.kind==='shape');
 return o.role==='user'&&o.kind==='line';
}
function contentLabel(o){
 const label=String(o.text||'').trim().split(/\n/)[0].replace(/\s+/g,' ').slice(0,32);
 return label||o.media?.name||TYPE_LABEL[o.kind]||'편집 개체';
}
function findFreeContentPosition(item,placed){
 const w=Math.min(item.w,W-36),h=Math.min(item.h,H-36);
 const fits=(x,y)=>{
  if(x<12||y<12||x+w>W-12||y+h>H-12)return false;
  const area=w*h;
  return placed.every(o=>{
   const ix=Math.max(0,Math.min(x+w,o.x+o.w)-Math.max(x,o.x));
   const iy=Math.max(0,Math.min(y+h,o.y+o.h)-Math.max(y,o.y));
   return ix*iy<Math.min(area,o.w*o.h)*.10;
  });
 };
 const x0=clamp(item.x,12,W-w-12),y0=clamp(item.y,12,H-h-12);
 if(fits(x0,y0))return {x:x0,y:y0,w,h};
 for(let y=18;y+h<=H-12;y+=32)for(let x=18;x+w<=W-12;x+=32)if(fits(x,y))return{x,y,w,h};
 return null;
}
function replaceTemplatePreservingContent(oldPage,template,palette){
 const next=createPage(template,palette,0);next.id=oldPage.id;next.title=oldPage.title;
 next.transition=clone(oldPage.transition||next.transition);
 next.gradient=clone(oldPage.gradient||next.gradient);
 next.pageBgColor=oldPage.pageBgColor??next.pageBgColor;
 next.notes=oldPage.notes||'';
 // Source objects are treated as read-only below. Avoid cloning embedded videos twice.
 const candidates=oldPage.objects.filter(isContentObject);
 // A blank page has no target slots. Preserve all existing content in-place;
 // do not convert former template text into hidden/unplaced objects.
 if(Number(template.id)===0){
  const detached=candidates.map(source=>{
   const o=clone(source);
   o.parentId=null;
   o.role='user';o.originalRole=source.originalRole||source.role;
   o.hidden=false;o.unplaced=false;o.locked=false;
   return o;
  });
  next.objects=detached;
  return {page:next,mapped:0,freePlaced:detached.length,parked:0,total:candidates.length};
 }
 // Reset new template example copy. Layout backgrounds and empty slots remain.
 if(candidates.length)for(const o of next.objects)if(o.role==='template-text'){
  o.text='';o.textHtml=null;o.linkTo=null;
 }
 const used=new Set(),reserved=new Set(),placed=[];
 let mapped=0,freePlaced=0,parked=0;
 const textSlots=next.objects.filter(o=>o.role==='template-text');
 const mediaSlots=next.objects.filter(o=>o.role==='media-slot');
 const dataSlots=next.objects.filter(o=>o.role==='data-slot');
 const rankText=o=>o.style?.fontSize||25;
 // Most prominent title first; match size hierarchy and relative slide position.
 const textItems=candidates.filter(o=>o.kind==='text').sort((a,b)=>rankText(b)-rankText(a)||a.y-b.y);
 const otherItems=candidates.filter(o=>o.kind!=='text');
 const ordered=[...textItems,...otherItems];
 for(const old of ordered){
  let pool=[];
  if(old.kind==='text')pool=textSlots.filter(o=>!reserved.has(o.id));
  else if(['image','video','audio'].includes(old.kind))pool=mediaSlots.filter(o=>!reserved.has(o.id));
  else if(['table','chart'].includes(old.kind))pool=dataSlots.filter(o=>!reserved.has(o.id)&&o.kind===old.kind);
  if(pool.length){
   // Avoid forcing a large original video/diagram into a tiny incompatible area.
   pool.sort((a,b)=>{
    const score=n=>Math.abs(Math.log(Math.max(1,n.w*n.h)/Math.max(1,old.w*old.h)))*11
      +Math.abs(n.x-old.x)/W*7+Math.abs(n.y-old.y)/H*9
      +(old.kind==='text'?Math.abs(Math.log(Math.max(12,rankText(n))/Math.max(12,rankText(old))))*28:0);
    return score(a)-score(b);
   });
   const target=pool[0];
   if(target){
    if(old.kind==='text'){
     // Keep user words and explicit formatting, but let the new template decide
     // the target geometry. Size text down conservatively to prevent clipping.
     const src=String(old.text||'');
     const width=Math.max(25,target.w-12),height=Math.max(22,target.h-8);
     const widthWeight=str=>[...str].reduce((n,c)=>n+(/[\x00-\x7F]/.test(c)?.58:1),0);
     let size=Math.min(80,Math.max(12,Number(target.style.fontSize)||28));
     let rows=0;
     for(const line of src.split(/\n/))rows+=Math.max(1,Math.ceil(widthWeight(line)*size/width));
     while(size>13&&rows*size*1.2>height){size-=1;rows=0;for(const line of src.split(/\n/))rows+=Math.max(1,Math.ceil(widthWeight(line)*size/width));}
     if(rows*size*1.2>height&&src.length>0){/* leave unmatched text parked */}
     else{
      target.text=old.text;target.textHtml=old.textHtml;target.linkTo=old.linkTo;
      target.id=old.id;
      target.style.fontSize=Math.max(12,size);
      if(old.style?.fontManual)target.style.fontFamily=old.style.fontFamily,target.style.fontManual=true;
      if(old.style?.textColor&&old.style.textColor!=='auto')target.style.textColor=old.style.textColor;
      reserved.add(target.id);used.add(old.id);mapped++;
     }
    }else if(['image','video','audio'].includes(old.kind)){
      target.kind=old.kind;target.id=old.id;target.media=clone(old.media);
      target.linkTo=old.linkTo;target.locked=true;
      target.eraseStrokes=clone(old.eraseStrokes||[]);
      reserved.add(target.id);used.add(old.id);mapped++;
    }else if(old.kind===target.kind){
      target.id=old.id;
      // Copy only the data model matching the destination. Cloning undefined
      // raised SyntaxError in both chart and table template conversions.
      if(old.kind==='chart'){target.chart=clone(old.chart||target.chart||blankObject('chart',0,0,100,100).chart);if(template.chartType)target.chart.type=template.chartType;}
      if(old.kind==='table')target.table=clone(old.table||target.table||blankObject('table',0,0,100,100).table);
      target.linkTo=old.linkTo;
      reserved.add(target.id);used.add(old.id);mapped++;
    }
   }
  }
 }
 // Geometry of newly matched slots is occupied; new decorative frames have
 // their own artwork but are not counted as separate copy from the old page.
 const occupied=next.objects.filter(o=>!o.hidden&&o.role!=='template-frame'&&o.role!=='template-card'&&o.kind!=='line'&&(
  (o.role==='template-text'&&String(o.text||'').trim())||
  (o.role==='media-slot'&&(o.media?.src||o.media?.assetRef))||
  o.role==='data-slot'||o.role==='user')).map(o=>({x:o.x,y:o.y,w:o.w,h:o.h}));
 for(const source of candidates){
  if(used.has(source.id))continue;
  const o=clone(source);o.parentId=null;
  // Re-home all remaining content, but do not place huge old backgrounds or
  // standalone story artwork over the new template without user approval.
  const canPlace=o.role==='user'&&!o.unplaced&&o.w<W*.80&&o.h<H*.70;
  const spot=canPlace?findFreeContentPosition(o,occupied):null;
  if(spot){Object.assign(o,spot);o.hidden=false;o.unplaced=false;o.locked=false;
   o.role='user';o.z=Math.max(1000,...next.objects.map(x=>x.z||0))+1;
   next.objects.push(o);occupied.push(spot);freePlaced++;
  }else{o.hidden=true;o.unplaced=true;o.role='unplaced';o.originalRole=source.originalRole||source.role;
    next.objects.push(o);parked++;}
 }
 return {page:next,mapped,freePlaced,parked,total:candidates.length};
}
function changeKind(obj,kind){if(!TYPE_LABEL[kind])throw Error('지원하지 않는 콘텐츠');const previous=obj.kind;obj.kind=kind;if(['image','video','audio'].includes(kind)){obj.media={src:'',name:'',autoplay:false,muted:true,loop:false,fit:'cover',pip:false,poster:'',clipStart:0,clipEnd:0,volume:100,fadeIn:0,fadeOut:0,...(obj.media||{})};if(previous!==kind)obj.media.src='';}if(kind==='chart'&&!obj.chart)obj.chart=blankObject('chart',0,0,100,100).chart;if(kind==='flow'&&!obj.flow&&flowCore())obj.flow=flowCore().create('yesno');if(kind==='table'&&previous!==kind){obj.style.radius=0;if(!obj.table)obj.table=blankObject('table',0,0,100,100).table;}return obj;}
return {ADAPTIVE_MAX,W,H,TYPE_LABEL,normalizeTableBorders,tableCellEdges,tableBorderColors,applyTableBorders,reindexTableBorders,uid,clone,clamp,number,hex,isHex,measureText,layoutTextHeight,adaptiveRole,adaptiveCheck,adaptiveSignature,adaptiveSplit,syncTimelineSteps,syncCycleSteps,syncTocSteps,createPage,createProject,blankObject,normalizeObj,validateProject,reorder,duplicatePage,deletePage,changeKind,replaceTemplatePreservingContent,isContentObject,contentLabel,findFreeContentPosition};
});
