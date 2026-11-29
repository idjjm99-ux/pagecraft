/* PageCraft v12.18.0 · RFlowCore: Yes/No business flowchart model + auto layout.
 * Pure data and geometry. No DOM. Connections are stored as node→node edges,
 * never as drawn line coordinates; every render recomputes the routes. */
(function(root,factory){const api=factory();if(typeof module!=='undefined'&&module.exports)module.exports=api;if(root)root.RFlowCore=api;})(typeof window!=='undefined'?window:globalThis,function(){
'use strict';
const TYPES=['start','process','decision','end'];
const TYPE_LABEL={start:'시작',process:'진행',decision:'판단',end:'종료'};
const clamp=(n,a,b)=>Math.max(a,Math.min(b,n));
const num=(v,f)=>Number.isFinite(+v)?+v:f;
const isHex=s=>/^#[0-9a-fA-F]{6}$/.test(s||'');
let seq=0;
const nid=p=>p+'-'+Date.now().toString(36)+'-'+(++seq).toString(36)+Math.random().toString(36).slice(2,6);
const VARIANTS={
 yesno:{name:'세로형 Yes/No 판단',nodes:[['s','start','신청 접수'],['a','process','서류 검토'],['d','decision','요건 충족?'],['y','process','승인 처리'],['e','end','완료'],['n','process','보완 요청 안내'],['n2','end','반려']],edges:[['s','a'],['a','d'],['d','y','yes'],['y','e'],['d','n','no'],['n','n2']]},
 merge:{name:'분기 후 합류',nodes:[['s','start','사건 접수'],['d','decision','긴급 사안?'],['y','process','즉시 처리'],['n','process','일반 절차 진행'],['m','process','결과 기록'],['e','end','종료']],edges:[['s','d'],['d','y','yes'],['d','n','no'],['y','m'],['n','m'],['m','e']]},
 loop:{name:'보완 후 재검토',nodes:[['s','start','초안 작성'],['a','process','검토 요청'],['d','decision','검토 통과?'],['y','process','최종 확정'],['e','end','배포'],['n','process','보완·재작성']],edges:[['s','a'],['a','d'],['d','y','yes'],['y','e'],['d','n','no'],['n','d']]},
 linear:{name:'단순 세로 절차',nodes:[['s','start','시작'],['a','process','1단계 · 준비'],['b','process','2단계 · 실행'],['c','process','3단계 · 확인'],['e','end','완료']],edges:[['s','a'],['a','b'],['b','c'],['c','e']]}
};
function create(variant='yesno'){
 const v=VARIANTS[variant]||VARIANTS.yesno,map=new Map();
 const nodes=v.nodes.map(([k,type,text])=>{const id=nid('fn');map.set(k,id);return {id,type,text,dx:0,dy:0,mainBranch:'yes',side:'right',fill:''};});
 const edges=v.edges.map(([a,b,label])=>({id:nid('fe'),from:map.get(a),to:map.get(b),label:label||''}));
 return normalize({version:1,variant:VARIANTS[variant]?variant:'yesno',labelMode:'en',lineColor:'',lineWidth:2.5,arrow:true,fontSize:20,colors:{process:'',decision:'',terminal:''},nodes,edges});
}
function normalize(raw){
 const f=raw&&typeof raw==='object'?raw:create('yesno');
 const out={version:1,variant:VARIANTS[f.variant]?f.variant:'custom',labelMode:f.labelMode==='ko'?'ko':'en',
  lineColor:isHex(f.lineColor)?f.lineColor:'',lineWidth:clamp(num(f.lineWidth,2.5),1,8),arrow:f.arrow!==false,
  fontSize:clamp(num(f.fontSize,20),12,40),colors:{process:'',decision:'',terminal:''},nodes:[],edges:[],...(isHex(f.textColor)?{textColor:f.textColor}:{})};
 for(const k of ['process','decision','terminal'])out.colors[k]=isHex(f.colors?.[k])?f.colors[k]:'';
 const seen=new Set();
 for(const n of (Array.isArray(f.nodes)?f.nodes:[]).slice(0,40)){
  if(!n||typeof n!=='object')continue;let id=typeof n.id==='string'&&/^[\w-]{1,80}$/.test(n.id)?n.id:nid('fn');if(seen.has(id))id=nid('fn');seen.add(id);
  out.nodes.push({id,type:TYPES.includes(n.type)?n.type:'process',text:String(n.text??'').slice(0,300),dx:clamp(num(n.dx,0),-1500,1500),dy:clamp(num(n.dy,0),-1500,1500),
   mainBranch:n.mainBranch==='no'?'no':'yes',side:n.side==='left'?'left':'right',fill:isHex(n.fill)?n.fill:'',...(isHex(n.color)?{color:n.color}:{})});
 }
 if(!out.nodes.length)return create('linear');
 const ids=new Set(out.nodes.map(n=>n.id)),pair=new Set();
 for(const e of (Array.isArray(f.edges)?f.edges:[]).slice(0,80)){
  if(!e||!ids.has(e.from)||!ids.has(e.to)||e.from===e.to)continue;
  const label=['yes','no'].includes(e.label)?e.label:'';const key=e.from+'>'+e.to+'>'+label;if(pair.has(key))continue;pair.add(key);
  out.edges.push({id:typeof e.id==='string'&&/^[\w-]{1,80}$/.test(e.id)?e.id:nid('fe'),from:e.from,to:e.to,label});
 }
 // A decision has at most one Yes and one No; a non-decision has one plain exit.
 const keep=[];const used=new Set();
 for(const e of out.edges){const n=out.nodes.find(x=>x.id===e.from);
  if(n.type==='decision'){if(!e.label)e.label=used.has(e.from+':yes')?'no':'yes';const k=e.from+':'+e.label;if(used.has(k))continue;used.add(k);}
  else{e.label='';const k=e.from+':out';if(used.has(k))continue;used.add(k);}
  keep.push(e);
 }
 out.edges=keep;return out;
}
const node=(f,id)=>f.nodes.find(n=>n.id===id);
const outs=(f,id)=>f.edges.filter(e=>e.from===id);
const ins=(f,id)=>f.edges.filter(e=>e.to===id);
function startNode(f){return f.nodes.find(n=>n.type==='start'&&!ins(f,n.id).length)||f.nodes.find(n=>n.type==='start')||f.nodes.find(n=>!ins(f,n.id).length)||f.nodes[0];}
function mainEdge(f,id){const n=node(f,id),list=outs(f,id);if(!n)return null;if(n.type!=='decision')return list[0]||null;return list.find(e=>e.label===n.mainBranch)||list[0]||null;}
function sideEdge(f,id){const n=node(f,id);if(!n||n.type!=='decision')return null;const m=mainEdge(f,id);return outs(f,id).find(e=>e!==m)||null;}
function label(f,l){if(!l)return '';return f.labelMode==='ko'?(l==='yes'?'예':'아니오'):(l==='yes'?'Yes':'No');}
/* ---------- editing operations (all return true when the flow changed) ---------- */
function blank(type,text){return {id:nid('fn'),type,text:text??(type==='decision'?'조건을 확인합니까?':type==='start'?'시작':type==='end'?'종료':'새 단계'),dx:0,dy:0,mainBranch:'yes',side:'right',fill:''};}
function pruneOrphans(f){
 // Remove only steps that can no longer be reached from the start step.
 const start=startNode(f);if(!start)return;const seen=new Set([start.id]),todo=[start.id];
 while(todo.length){const id=todo.pop();for(const e of outs(f,id))if(!seen.has(e.to)){seen.add(e.to);todo.push(e.to);}}
 if(seen.size===f.nodes.length)return;f.nodes=f.nodes.filter(n=>seen.has(n.id));f.edges=f.edges.filter(e=>seen.has(e.from)&&seen.has(e.to));
}
function addAfter(f,id,type='process',text){
 if(f.nodes.length>=40)return null;
 let n=node(f,id);if(!n)return null;
 const fresh=blank(type,text);
 if(n.type==='end'){
  // Never append below a terminal: insert before it instead.
  const into=ins(f,n.id);f.nodes.splice(f.nodes.indexOf(n),0,fresh);
  for(const e of into)e.to=fresh.id;f.edges.push({id:nid('fe'),from:fresh.id,to:n.id,label:''});
 }else{
  const exit=mainEdge(f,n.id);f.nodes.splice(f.nodes.indexOf(n)+1,0,fresh);
  if(exit){f.edges.push({id:nid('fe'),from:fresh.id,to:exit.to,label:''});exit.to=fresh.id;}
  else f.edges.push({id:nid('fe'),from:n.id,to:fresh.id,label:n.type==='decision'?n.mainBranch:''});
 }
 if(type==='decision')attachNoBranch(f,fresh);
 return fresh;
}
function attachNoBranch(f,n){
 const other=n.mainBranch==='yes'?'no':'yes';if(outs(f,n.id).some(e=>e.label===other))return;
 const exit=mainEdge(f,n.id);if(exit&&!exit.label)exit.label=n.mainBranch;
 const side=blank('process','보완 처리');f.nodes.splice(f.nodes.indexOf(n)+1,0,side);
 f.edges.push({id:nid('fe'),from:n.id,to:side.id,label:other});
 if(exit)f.edges.push({id:nid('fe'),from:side.id,to:exit.to,label:''});
}
function setType(f,id,type){
 const n=node(f,id);if(!n||!TYPES.includes(type)||n.type===type)return false;
 const was=n.type;n.type=type;
 if(type==='decision'){for(const e of outs(f,id))e.label=n.mainBranch;attachNoBranch(f,n);}
 else if(was==='decision'){const m=mainEdge(f,id);f.edges=f.edges.filter(e=>e.from!==id||e===m);if(m)m.label='';pruneOrphans(f);}
 if(type==='end'){ // A terminal has no exits.
  const next=mainEdge(f,id);f.edges=f.edges.filter(e=>e.from!==id);if(next)pruneOrphans(f);
 }
 return true;
}
function remove(f,id){
 const n=node(f,id);if(!n||f.nodes.length<=1)return false;
 const main=mainEdge(f,id),into=ins(f,id);
 f.edges=f.edges.filter(e=>e.from!==id&&e.to!==id);f.nodes=f.nodes.filter(x=>x!==n);
 if(main)for(const e of into){if(e.from===main.to)continue;if(f.edges.some(x=>x.from===e.from&&x.label===e.label))continue;f.edges.push({id:nid('fe'),from:e.from,to:main.to,label:e.label});}
 pruneOrphans(f);return true;
}
function duplicate(f,id){const n=node(f,id);if(!n||n.type==='start')return null;const copy=addAfter(f,n.type==='end'?ins(f,id)[0]?.from||id:id,n.type==='end'?'process':n.type,n.text);if(copy)copy.fill=n.fill;return copy;}
function chainNeighbor(f,id,dir){
 if(dir<0){const e=f.edges.find(x=>x.to===id&&mainEdge(f,x.from)===x);return e?node(f,e.from):null;}
 const e=mainEdge(f,id);return e?node(f,e.to):null;
}
function move(f,id,dir){
 const a=node(f,id),b=chainNeighbor(f,id,dir);if(!a||!b)return false;
 const swappable=t=>t==='process';if(!(swappable(a.type)&&swappable(b.type)))return false;
 [a.text,b.text]=[b.text,a.text];[a.fill,b.fill]=[b.fill,a.fill];return true;
}
function swapBranches(f,id){const n=node(f,id);if(!n||n.type!=='decision')return false;n.mainBranch=n.mainBranch==='yes'?'no':'yes';return true;}
function flipSide(f,id){const n=node(f,id);if(!n||n.type!=='decision')return false;n.side=n.side==='right'?'left':'right';return true;}
function swapLabels(f,id){const n=node(f,id);if(!n||n.type!=='decision')return false;for(const e of outs(f,id))e.label=e.label==='yes'?'no':'yes';return true;}
function reconnect(f,from,labelKey,to){
 const a=node(f,from),b=node(f,to);if(!a||!b||a===b||a.type==='end')return false;
 const key=a.type==='decision'?labelKey:'';let e=outs(f,from).find(x=>x.label===key);
 if(e){if(e.to===to)return false;e.to=to;}else f.edges.push({id:nid('fe'),from,to,label:key});
 pruneOrphans(f);return true;
}
function resetPositions(f){let c=false;for(const n of f.nodes){if(n.dx||n.dy)c=true;n.dx=0;n.dy=0;}return c;}
/* ---------- layout ---------- */
function wrapText(text,maxW,size,measure){
 const lines=[];for(const para of String(text||'').split(/\n/)){
  const words=para.split(/(\s+)/);let row='';
  for(const w of words){
   if(measure(row+w,size)<=maxW||!row.trim()){
    if(measure(row+w,size)>maxW){for(const ch of w){if(row&&measure(row+ch,size)>maxW){lines.push(row);row=ch.trim()?ch:'';}else row+=ch;}}
    else row+=w;
   }else{lines.push(row.trimEnd());row=w.trimStart();}
  }
  lines.push(row.trimEnd());
 }
 return lines.length?lines:[''];
}
function fallbackMeasure(s,size){return [...String(s)].reduce((n,c)=>n+(/[\x00-\x7F]/.test(c)?.56:1),0)*size;}
function sizeNode(n,fs,measure){
 const lh=Math.round(fs*1.32);
 if(n.type==='decision'){
  const maxW=230;const lines=wrapText(n.text,maxW*0.62,fs,measure);const tw=Math.max(...lines.map(l=>measure(l,fs)));
  const w=clamp(Math.round(tw/0.6+34),200,330),h=clamp(Math.round(lines.length*lh/0.55+26),96,240);
  return {w,h,lines,lh};
 }
 const terminal=n.type!=='process';const maxW=terminal?220:250;
 const lines=wrapText(n.text,maxW,fs,measure);const tw=Math.max(...lines.map(l=>measure(l,fs)));
 const w=clamp(Math.round(tw+(terminal?60:44)),terminal?150:180,terminal?280:300),h=Math.max(terminal?54:62,lines.length*lh+(terminal?22:28));
 return {w,h,lines,lh};
}
function layout(raw,opts={}){
 const f=raw,measure=opts.measure||fallbackMeasure,fs=f.fontSize||20,gapY=opts.gapY??54,gapX=opts.gapX??92;
 const nodes=new Map(f.nodes.map(n=>[n.id,{n,...sizeNode(n,fs,measure),row:0,col:null}]));
 const start=startNode(f);
 // DFS: classify back edges (edges into the current path) as loops.
 const state=new Map(),back=new Set(),order=[];
 const visit=id=>{state.set(id,1);const list=outs(f,id);const m=mainEdge(f,id);list.sort((a,b)=>(a===m?-1:0)-(b===m?-1:0));
  for(const e of list){const s=state.get(e.to);if(s===1)back.add(e.id);else if(!s)visit(e.to);}state.set(id,2);order.push(id);};
 if(start)visit(start.id);for(const n of f.nodes)if(!state.get(n.id))visit(n.id);
 order.reverse();
 const isSide=e=>{const s=sideEdge(f,e.from);return s&&s.id===e.id;};
 // Rows: longest path where a decision's side branch stays on the decision row.
 const fwd=f.edges.filter(e=>!back.has(e.id));
 for(const id of order){const me=nodes.get(id);for(const e of fwd.filter(x=>x.from===id)){const t=nodes.get(e.to);const w=isSide(e)&&ins(f,e.to).filter(x=>!back.has(x.id)).length===1?0:1;t.row=Math.max(t.row,me.row+w);}}
 // Columns: main path keeps the column, side branches step outward.
 const startInfo=nodes.get(start?.id);if(startInfo)startInfo.col=0;
 for(const id of order){const me=nodes.get(id);if(me.col==null)me.col=0;
  const list=fwd.filter(x=>x.from===id),m=mainEdge(f,id);list.sort((a,b)=>(a===m?-1:0)-(b===m?-1:0));
  for(const e of list){const t=nodes.get(e.to);if(t.col!=null)continue;t.col=isSide(e)?me.col+(me.n.side==='left'?-1:1):me.col;}}
 // Resolve two nodes on one grid cell by moving the later one (and its descendants) down.
 for(let guard=0;guard<60;guard++){
  const cell=new Map();let clash=null;
  for(const id of order){const me=nodes.get(id),k=me.row+':'+me.col;if(cell.has(k)){clash=me;break;}cell.set(k,me);}
  if(!clash)break;clash.row++;
  for(const id of order){const me=nodes.get(id);for(const e of fwd.filter(x=>x.from===id)){const t=nodes.get(e.to);const w=isSide(e)&&ins(f,e.to).filter(x=>!back.has(x.id)).length===1?0:1;t.row=Math.max(t.row,me.row+w);}}
 }
 // Grid → coordinates.
 const cols=[...new Set([...nodes.values()].map(v=>v.col))].sort((a,b)=>a-b),rows=[...new Set([...nodes.values()].map(v=>v.row))].sort((a,b)=>a-b);
 const colW=new Map(cols.map(c=>[c,Math.max(...[...nodes.values()].filter(v=>v.col===c).map(v=>v.w))]));
 const rowH=new Map(rows.map(r=>[r,Math.max(...[...nodes.values()].filter(v=>v.row===r).map(v=>v.h))]));
 const colX=new Map();let x=0;for(const c of cols){colX.set(c,x+colW.get(c)/2);x+=colW.get(c)+gapX;}
 const rowY=new Map();let y=0;for(const r of rows){rowY.set(r,y+rowH.get(r)/2);y+=rowH.get(r)+gapY;}
 for(const v of nodes.values()){v.cx=colX.get(v.col)+v.n.dx;v.cy=rowY.get(v.row)+v.n.dy;}
 const port=(v,side)=>side==='top'?[v.cx,v.cy-v.h/2]:side==='bottom'?[v.cx,v.cy+v.h/2]:side==='left'?[v.cx-v.w/2,v.cy]:[v.cx+v.w/2,v.cy];
 const edges=[];const laneUse={left:0,right:0};
 for(const e of f.edges){
  const a=nodes.get(e.from),b=nodes.get(e.to);if(!a||!b)continue;let pts;
  const decisionSide=isSide(e)?(a.n.side==='left'?'left':'right'):null;
  if(back.has(e.id)||b.row<a.row){
   // Loops re-enter the target from above (the usual flowchart convention), never through a side exit.
   const above=b.cy-b.h/2-Math.max(14,gapY*.45),top=port(b,'top');
   if(a.row===b.row&&a.col!==b.col){const s=port(a,'top');pts=[s,[s[0],above],[top[0],above],top];}
   else{
    const side=a.col>b.col?'right':a.col<b.col?'left':(b.n.type==='decision'&&b.n.side==='right'?'left':'right');const sgn=side==='left'?-1:1;
    const span=[...nodes.values()].filter(v=>v.row>=Math.min(a.row,b.row)&&v.row<=Math.max(a.row,b.row));
    const lane=(side==='left'?Math.min(...span.map(v=>v.cx-v.w/2)):Math.max(...span.map(v=>v.cx+v.w/2)))+sgn*(34+laneUse[side]*18);laneUse[side]++;
    const s=a.n.type==='decision'&&decisionSide?port(a,decisionSide):port(a,side);pts=[s,[lane,s[1]],[lane,above],[top[0],above],top];
   }
  }else if(decisionSide){
   const s=port(a,decisionSide);
   if(Math.abs(b.cy-a.cy)<b.h/2-4)pts=[s,[(s[0]+port(b,decisionSide==='left'?'right':'left')[0])/2,s[1]],[(s[0]+port(b,decisionSide==='left'?'right':'left')[0])/2,b.cy],port(b,decisionSide==='left'?'right':'left')];
   else pts=[s,[b.cx,s[1]],port(b,'top')];
  }else if(b.col===a.col||Math.abs(b.cx-a.cx)<1){
   const s=port(a,'bottom'),t=port(b,'top');pts=Math.abs(s[0]-t[0])<1?[s,t]:[s,[s[0],(s[1]+t[1])/2],[t[0],(s[1]+t[1])/2],t];
  }else{
   // Merge back toward another column: drop down, then enter from the facing side.
   const toward=b.cx<a.cx?'right':'left',t=port(b,toward),s=port(a,'bottom');
   const blocked=b.n.type==='decision'||[...nodes.values()].some(v=>v!==a&&v!==b&&v.col===a.col&&v.row>a.row&&v.row<=b.row);
   if(t[1]>s[1]+8&&!blocked)pts=[s,[s[0],t[1]],t];else{const top=port(b,'top'),mid=top[1]-Math.min(gapY/2,Math.max(10,(top[1]-s[1])/2));pts=[s,[s[0],mid],[b.cx,mid],top];}
  }
  const clean=[pts[0]];for(const p of pts.slice(1)){const q=clean.at(-1);if(Math.abs(p[0]-q[0])>.5||Math.abs(p[1]-q[1])>.5)clean.push(p);}
  const [p0,p1]=[clean[0],clean[1]||clean[0]];const horizontal=Math.abs(p1[1]-p0[1])<Math.abs(p1[0]-p0[0]);
  const lp=e.label?(horizontal?{x:p0[0]+(p1[0]>p0[0]?10:-10),y:p0[1]-9,anchor:p1[0]>p0[0]?'start':'end'}:{x:p0[0]+10,y:p0[1]+20,anchor:'start'}):null;
  edges.push({id:e.id,from:e.from,to:e.to,label:e.label,text:label(f,e.label),points:clean,labelPos:lp,back:back.has(e.id)});
 }
 // Bounds including labels and loop lanes.
 const xs=[],ys=[];for(const v of nodes.values()){xs.push(v.cx-v.w/2,v.cx+v.w/2);ys.push(v.cy-v.h/2,v.cy+v.h/2);}
 for(const e of edges){for(const [px,py] of e.points){xs.push(px);ys.push(py);}if(e.labelPos){const w=measure(e.text,fs*0.8)+6;xs.push(e.labelPos.anchor==='end'?e.labelPos.x-w:e.labelPos.x+w);ys.push(e.labelPos.y-fs);}}
 const pad=16,minX=Math.min(...xs)-pad,minY=Math.min(...ys)-pad,maxX=Math.max(...xs)+pad,maxY=Math.max(...ys)+pad;
 const shift=([px,py])=>[px-minX,py-minY];
 const outNodes=f.nodes.map(n=>{const v=nodes.get(n.id);return {id:n.id,type:n.type,text:n.text,fill:n.fill,x:v.cx-v.w/2-minX,y:v.cy-v.h/2-minY,w:v.w,h:v.h,cx:v.cx-minX,cy:v.cy-minY,lines:v.lines,lh:v.lh,row:v.row,col:v.col};});
 for(const e of edges){e.points=e.points.map(shift);if(e.labelPos){e.labelPos.x-=minX;e.labelPos.y-=minY;}}
 return {width:maxX-minX,height:maxY-minY,nodes:outNodes,edges,fontSize:fs};
}
function check(f,lay){
 // Diagnostics for tests: node overlaps and edges crossing unrelated nodes.
 const issues=[];const L=lay||layout(f);
 for(let i=0;i<L.nodes.length;i++)for(let j=i+1;j<L.nodes.length;j++){const a=L.nodes[i],b=L.nodes[j];if(a.x<b.x+b.w-2&&a.x+a.w-2>b.x&&a.y<b.y+b.h-2&&a.y+a.h-2>b.y)issues.push({type:'overlap',a:a.id,b:b.id});}
 for(const e of L.edges){for(let k=0;k<e.points.length-1;k++){const [x1,y1]=e.points[k],[x2,y2]=e.points[k+1];
  for(const n of L.nodes){if(n.id===e.from||n.id===e.to)continue;const ix=Math.min(Math.max(x1,x2),n.x+n.w-3)-Math.max(Math.min(x1,x2),n.x+3),iy=Math.min(Math.max(y1,y2),n.y+n.h-3)-Math.max(Math.min(y1,y2),n.y+3);if(ix>=0&&iy>=0)issues.push({type:'cross',edge:e.id,node:n.id});}}}
 const s=startNode(f);const seen=new Set();const walk=id=>{if(seen.has(id))return;seen.add(id);for(const e of outs(f,id))walk(e.to);};if(s)walk(s.id);
 for(const n of f.nodes)if(!seen.has(n.id))issues.push({type:'unreachable',node:n.id});
 return issues;
}
return Object.freeze({TYPES,TYPE_LABEL,VARIANTS,create,normalize,layout,check,addAfter,setType,remove,duplicate,move,swapBranches,flipSide,swapLabels,reconnect,resetPositions,mainEdge,sideEdge,startNode,label,wrapText});
});
