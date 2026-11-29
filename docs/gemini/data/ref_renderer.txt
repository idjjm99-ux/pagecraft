/* Page Workshop Revival: one scene graph renderer for edit, thumbs and presentation. */
(function(root,factory){const api=factory(root.RModel);if(typeof module!=='undefined'&&module.exports)module.exports=api;if(root)root.RView=api;})(typeof window!=='undefined'?window:globalThis,function(M){
'use strict';
const NS='http://www.w3.org/2000/svg';
const elt=(tag,cls)=>{const e=document.createElement(tag);if(cls)e.className=cls;return e};
const txt=(tag,contents,cls)=>{const e=elt(tag,cls);e.textContent=String(contents??'');return e};
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function contrastColor(hex){
 // Choose the higher WCAG-contrast foreground rather than using an arbitrary
 // luminance threshold (a frequent cause of illegible text on mid-tone themes).
 if(!/^#[0-9a-f]{6}$/i.test(hex||''))return '#152535';
 const dark='#05090D',light='#FFFFFF';
 return ratio(dark,hex)>=ratio(light,hex)?dark:light;
}
function ratio(a,b){const v=c=>{const h=(c||'').replace('#','');if(!/^[0-9a-f]{6}$/i.test(h))return 0;const v=[0,2,4].map(i=>parseInt(h.slice(i,i+2),16)/255).map(x=>x<=.04045?x/12.92:Math.pow((x+.055)/1.055,2.4));return v[0]*.2126+v[1]*.7152+v[2]*.0722};const x=v(a),y=v(b);return (Math.max(x,y)+.05)/(Math.min(x,y)+.05)}
function sanitizedRich(source){
 const temp=document.createElement('template');temp.innerHTML=String(source||'');
 const allow=new Set(['SPAN','B','STRONG','I','EM','U','BR','DIV','P','UL','OL','LI']);
 const escText=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 function walk(node){if(node.nodeType===3)return escText(node.nodeValue);if(node.nodeType!==1||['SCRIPT','STYLE','SVG','IFRAME','OBJECT','IMG','FORM'].includes(node.tagName))return '';const children=[...node.childNodes].map(walk).join('');if(!allow.has(node.tagName))return children;if(node.tagName==='BR')return '<br>';
 let styles=[];if(node.tagName==='SPAN'){for(const [key,css] of [['color','color'],['backgroundColor','background-color']]){const v=node.style[key];if(/^#[0-9a-f]{3,8}$/i.test(v||'')||/^rgb\(\d+,\s*\d+,\s*\d+\)$/i.test(v||''))styles.push(css+':'+v)}const fs=node.style.fontSize;if(/^\d{1,3}px$/.test(fs||''))styles.push('font-size:'+fs);const ff=node.style.fontFamily;if(/^[a-zA-Z가-힣0-9 ,"\-]{1,80}$/.test(ff||''))styles.push('font-family:'+ff);const fw=node.style.fontWeight;if(/^(normal|bold|[1-9]00)$/.test(fw||''))styles.push('font-weight:'+fw);const td=node.style.textDecoration;if(/^(underline|none)$/.test(td||''))styles.push('text-decoration:'+td)}const tag=node.tagName.toLowerCase();return '<'+tag+(styles.length?' style="'+styles.join(';')+'"':'')+'>'+children+'</'+tag+'>'}
 return [...temp.content.childNodes].map(walk).join('');
}
function paletteFor(page,palettes){return palettes.find(p=>p.id===page.themeId)||palettes[0]||{panel:'#fff',fg:'#182a3f',accent:'#395578'}}
function bgObj(page,palettes){
 const p=paletteFor(page,palettes),paper=p.panel||'#fff',ink=p.fg||'#192b3e',accent=p.accent||'#3E6C97';
 const mix=(a,b,k)=>{const r=[1,3,5].map(i=>Math.round(parseInt(a.slice(i,i+2),16)*(1-k)+parseInt(b.slice(i,i+2),16)*k));return '#'+r.map(x=>x.toString(16).padStart(2,'0')).join('').toUpperCase();};
 const secondary=p.accent2||mix(accent,ink,.3),soft=p.soft||mix(paper,ink,.075),tint=p.tint||mix(paper,accent,.11),rule=p.rule||mix(paper,ink,.21);
 const good=(color,under)=>ratio(color,under)>=4.5;
 const muted=p.muted&&good(p.muted,paper)?p.muted:(good(mix(paper,ink,.72),paper)?mix(paper,ink,.72):ink);
 const gray=c=>{if(!/^#[0-9a-f]{6}$/i.test(c||''))return false;const v=[1,3,5].map(i=>parseInt(c.slice(i,i+2),16));return Math.max(...v)-Math.min(...v)<28;};
 const accentband=gray(secondary)&&!gray(accent)?mix(paper,accent,.38):secondary; // v12.38
 return {paper,ink,accent,accent2:secondary,muted,soft,rule,onaccent:contrastColor(accent),tint,accentband};
}
// v12.26: text drawn in a light brand colour (Kakao yellow, Webtoon green…) would vanish on a light page.
// Yellow → the theme's ink (black text, as the brands do); other hues → the same hue darkened to 4.5:1.
function pcAccentInk(c,under,ink){if(!/^#[0-9a-f]{6}$/i.test(c||'')||!/^#[0-9a-f]{6}$/i.test(under||''))return null;if(ratio(c,under)>=3)return null;
 const n=[1,3,5].map(i=>parseInt(c.slice(i,i+2),16));
 const lightUnder=ratio(under,'#000000')>=ratio(under,'#FFFFFF');if(lightUnder&&n[0]>170&&n[1]>145&&n[2]<155&&n[0]+n[1]>360)return ink||'#1E1E1E';
 for(let k=.05;k<=1;k+=.05){const x='#'+n.map(v=>Math.round(lightUnder?v*(1-k):v+(255-v)*k).toString(16).padStart(2,'0')).join('').toUpperCase();if(ratio(x,under)>=4.5)return x;}return lightUnder?(ink||'#1E1E1E'):'#FFFFFF';}
function styleStage(stage,page,palettes){stage.dataset.manualPageBackground=page.pageBackgroundManual?"true":"false";const colors=bgObj(page,palettes);const ac=colors.accent||'#777777';if(M.isHex(ac)){const r=parseInt(ac.slice(1,3),16),g=parseInt(ac.slice(3,5),16),bl=parseInt(ac.slice(5,7),16);stage.dataset.brightYellowAccent=(r>170&&g>145&&bl<155&&r+g>360)?'true':'false';}for(const[k,v]of Object.entries(colors))stage.style.setProperty('--'+k,v);{const under=M.isHex(page.pageBgColor||'')?page.pageBgColor:colors.paper;for(const key of ['accent','accent2']){const ink=pcAccentInk(colors[key],under,colors.ink);stage.dataset[key==='accent'?'lightAccent':'lightAccent2']=ink?'true':'false';stage.style.setProperty('--'+key+'Ink',ink||'var(--'+key+')');}}const g=page.gradient||{};const palette=paletteFor(page,palettes);const basePage=page.pageBgColor||colors.paper;stage.style.background=g.enabled?`linear-gradient(${g.angle||90}deg, ${g.from||colors.paper}, ${g.to||colors.paper})`:page.pageBgColor?basePage:palette.legacyTexture?`${palette.legacyTexture},${basePage}`:basePage;stage.style.setProperty('--paper',g.enabled?'transparent':basePage);return colors;}
function chartNumberFormat(d,axis2=false){
 // Prefix/suffix, thousands separators and decimals. One formatter for axis ticks and value labels.
 const pre=String((axis2?d.numPrefix2:d.numPrefix)??'').slice(0,6),suf=String((axis2?d.numSuffix2:d.numSuffix)??'').slice(0,8);
 const dec=Number.isInteger(d.decimals)&&d.decimals>=0?d.decimals:null,th=d.thousands!==false;
 return v=>{const n=Number(v)||0;let s=dec==null?String(Number(Math.abs(n).toFixed(4))):Math.abs(n).toFixed(dec);
  if(th){const [i,f]=s.split('.');s=i.replace(/\B(?=(\d{3})+(?!\d))/g,',')+(f!=null?'.'+f:'');}
  return (n<0?'-':'')+pre+s+suf;};
}
function niceScale(lo,hi,target=4){target=Math.max(1,Math.min(8,Math.round(target)));
 if(!(hi>lo))hi=lo+1;const rough=(hi-lo)/target,mag=Math.pow(10,Math.floor(Math.log10(rough))),norm=rough/mag;
 const step=(norm<=1?1:norm<=2?2:norm<=2.5?2.5:norm<=5?5:10)*mag;
 const a=Math.floor(lo/step+1e-9)*step,b=Math.ceil(hi/step-1e-9)*step;
 return {min:a,max:b>a?b:a+step,step};
}
function plotChart(data,thumb=false,options={}){
 if(data&&['pie','donut'].includes(data.type)&&(data.labels||[]).length>6){const L=data.labels.slice(0,20),S=Array.isArray(data.series)&&data.series.length?data.series:[{name:'계열 1',color:data.accent||'#347CB4',values:data.values||[]}],v=S[0].values||[];if(!v.some(x=>Number(x)<0)){const rest=L.slice(5),sum=rest.reduce((a,_,i)=>a+Math.max(0,Number(v[i+5])||0),0);data={...data,labels:[...L.slice(0,5),'기타'],series:[{...S[0],values:[...v.slice(0,5),sum]},...S.slice(1)],highlight:Number.isInteger(data.highlight)&&data.highlight<5?data.highlight:-1,pieOther:rest};}} // v12.40 원·도넛 6개까지
 const d=data||{},labels=(d.labels||['A','B','C']).slice(0,20),series=(Array.isArray(d.series)&&d.series.length?d.series:[{name:'계열 1',color:d.accent||'#347CB4',values:d.values||[]}]).slice(0,6);
 const W=Math.max(240,Number(options.width)||976),H=Math.max(180,Number(options.height)||396);
 const ink=options.ink||'#142638',grid=options.grid||'#B5C3D1',halo=options.halo||'#FFFFFF';
 const colors=['#337CB3','#09877F','#D86B20','#8050B1','#C84561','#617938'];
 const numeric=v=>Number.isFinite(Number(v))?Number(v):0;
 const k=Math.max(.55,Math.min(1,H/380,H>=W*.8&&(['hbar','pie','donut'].includes(d.type)||labels.length<=6)?W/480:W/700)),F=n=>Math.round(n*k),font=F(20),tickFont=F(18),lineHeight=F(24),type=d.type||'bar';
 const width=(s,size=font)=>M.measureText(String(s),size,options.fontFamily||'Noto Sans KR');
 const fit=(value,max,size=font)=>{let s=String(value??'');if(width(s,size)<=max)return s;while(s&&width(s+'…',size)>max)s=s.slice(0,-1);return s+'…';};
 const text=(x,y,value,size=font,anchor='middle',extra='')=>`<text x="${x}" y="${y}" text-anchor="${anchor}" font-size="${size}" font-weight="600" fill="${ink}" ${extra}>${esc(value)}</text>`;
 const wrap=(value,max)=>{const out=[];let row='';for(const char of String(value??'')){if(row&&width(row+char)>max){out.push(row);row=char;}else row+=char;}if(row)out.push(row);return out.length?out:[''];};
 const fmt=chartNumberFormat(d),fmt2=chartNumberFormat(d,true),showValues=d.showValues!==false;
 const hl=Number.isInteger(d.highlight)&&d.highlight>=0&&d.highlight<labels.length?d.highlight:-1,hlColor=M.isHex(d.highlightColor)?d.highlightColor:'#E4572E';
 const colorOf=(s,j)=>M.hex(s.color,colors[j%colors.length]);
 const NAMES={bar:'막대 그래프',hbar:'가로 막대 그래프',stack:'누적 막대 그래프',hstack:'가로 누적 막대 그래프',combo:'막대·선 혼합 그래프',line:'선 그래프',pie:'원형 그래프',donut:'도넛 그래프',gantt:'일정 그래프'};
 let svg=`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" preserveAspectRatio="xMidYMid meet" role="img" aria-label="${esc(NAMES[type]||'그래프')}" data-chart-type="${esc(type)}" font-family="${esc(options.fontFamily||'Noto Sans KR')}, Malgun Gothic, sans-serif">`;
 /* ---------- circular charts ---------- */
 if(type==='pie'||type==='donut'){
  if((series[0]?.values||[]).some(v=>numeric(v)<0))return svg+text(W/2,H/2-12,'음수 값은 원형으로 표시할 수 없습니다.',18)+text(W/2,H/2+18,'막대·선 그래프로 바꾸세요.',18)+'</svg>';
  const values=labels.map((_,i)=>Math.max(0,numeric(series[0]?.values?.[i]))),sum=values.reduce((a,b)=>a+b,0);
  const maxRows=Math.max(3,Math.floor((H-42)/30)),cols=Math.ceil(labels.length/maxRows),legendWidth=Math.min(W*.56,Math.max(W*.32,cols*190)),plotWidth=W-legendWidth;
  const cx=plotWidth/2,cy=H/2-8,r=Math.max(30,Math.min(plotWidth/2-20,H/2-36)),inner=type==='donut'?r*.58:0;let angle=-Math.PI/2;
  const sliceColor=i=>i===hl?hlColor:colors[i%colors.length];let sliceLabels='';
  if(!sum)svg+=`<circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="${grid}" stroke-width="3"/>`+text(cx,cy,'값 없음');
  values.forEach((v,i)=>{if(!v||!sum)return;const sweep=v/sum*Math.PI*2,end=angle+sweep,mid=(angle+end)/2,color=sliceColor(i);
   const title=`<title>${esc(labels[i])}: ${esc(fmt(v))} (${(v/sum*100).toFixed(1)}%)</title>`;
   if(sweep>=Math.PI*2-1e-7)svg+=`<circle cx="${cx}" cy="${cy}" r="${r}" fill="${color}">${title}</circle>`;
   else svg+=`<path d="M${cx},${cy} L${cx+r*Math.cos(angle)},${cy+r*Math.sin(angle)} A${r},${r} 0 ${sweep>Math.PI?1:0} 1 ${cx+r*Math.cos(end)},${cy+r*Math.sin(end)} Z" fill="${color}" stroke="${halo}" stroke-width="2">${title}</path>`;
   const lr=inner?(r+inner)/2:r*.66,label=d.pieLabel==='percent'?(v/sum*100).toFixed(0)+'%':fmt(v);
   if(showValues&&sweep*lr>width(label,F(18))+12&&(!inner||width(label,F(18))<=(r-inner)*1.25))sliceLabels+=`<text x="${cx+lr*Math.cos(mid)}" y="${cy+lr*Math.sin(mid)+6}" text-anchor="middle" font-size="${F(18)}" font-weight="700" fill="${contrastColor(color)}" data-chart-label="value">${esc(label)}</text>`;
   angle=end;
  });
  if(inner)svg+=`<circle cx="${cx}" cy="${cy}" r="${inner}" fill="${halo}"/>`;svg+=sliceLabels;
  if(inner){const total=fmt(sum);let ts=Math.round(Math.min(30,Math.max(12,inner*.34)));while(ts>11&&width(total,ts)>inner*1.6)ts--;svg+=text(cx,cy+4,total,ts,'middle','font-weight="800" data-chart-label="total"')+text(cx,cy+30,fit(series[0]?.name||'합계',inner*1.6,F(15)),F(15),'middle','data-chart-label="total-name"');}
  labels.forEach((label,i)=>{const col=Math.floor(i/maxRows),row=i%maxRows,cw=legendWidth/cols,x=plotWidth+col*cw,y=26+row*30;
   svg+=`<g><title>${esc(label)}: ${esc(fmt(values[i]))}</title><rect x="${x}" y="${y-14}" width="14" height="14" rx="3" fill="${sliceColor(i)}"/>`+text(x+Math.max(20,F(23)),y,fit(label+(d.legendValues?` · ${fmt(values[i])}`:''),cw-31,F(18)),F(18),'start','data-chart-label="pie"')+'</g>';
  });
  return svg+(inner?'':text(cx,H-7,fit(series[0]?.name||'계열 1',plotWidth-24,F(18)),F(18)))+'</svg>';
 }
 /* ---------- cartesian charts ---------- */
 const horizontal=['hbar','hstack','gantt'].includes(type),stacked=['stack','hstack','gantt'].includes(type),combo=type==='combo'&&series.length>1;
 const barSeries=type==='line'?[]:combo?series.slice(0,1):series,lineSeries=type==='line'?series:combo?series.slice(1):[];
 const domainOf=list=>{let lo=0,hi=0;if(stacked)labels.forEach((_,i)=>{let p=0,n=0;list.forEach(s=>{const v=numeric(s.values?.[i]);if(v>=0)p+=v;else n+=v;});hi=Math.max(hi,p);lo=Math.min(lo,n);});else for(const s of list)for(const v of s.values||[]){hi=Math.max(hi,numeric(v));lo=Math.min(lo,numeric(v));}return [lo,hi];};
 let [lo,hi]=domainOf(type==='line'?lineSeries:barSeries);
 if(Number.isFinite(d.axisMin)&&d.axisMin!==null)lo=d.axisMin;if(Number.isFinite(d.axisMax)&&d.axisMax!==null)hi=d.axisMax;if(hi<=lo)hi=lo+1;
 const axisLen=horizontal?W*.6:H*.62,tickRoom=horizontal?Math.max(...[lo,hi].map(v=>width(fmt(v),tickFont)))+18:tickFont*2.2,target=Math.max(2,Math.min(5,Math.floor(axisLen/tickRoom)));
 const scale=Number.isFinite(d.axisMin)||Number.isFinite(d.axisMax)?(()=>{const s=niceScale(lo,hi,target);return {min:Number.isFinite(d.axisMin)?d.axisMin:s.min,max:Number.isFinite(d.axisMax)?d.axisMax:s.max,step:(((Number.isFinite(d.axisMax)?d.axisMax:s.max)-(Number.isFinite(d.axisMin)?d.axisMin:s.min))/4)};})():niceScale(lo,hi,target);
 const stepDec=s=>{if(!(s>0))return 0;for(let q=0;q<=4;q++){const v=s*Math.pow(10,q);if(Math.abs(Math.round(v)-v)<1e-6)return q;}return 4;},tickFmt=v=>chartNumberFormat({...d,decimals:d.decimals==null?stepDec(Math.abs(v)):Math.min(d.decimals,stepDec(Math.abs(v)))})(v);
 const ticks=[];for(let t=scale.min;t<=scale.max+scale.step*1e-6&&ticks.length<12;t+=scale.step)ticks.push(Number(t.toFixed(10)));
 let scale2=null,ticks2=[],tickFmt2=fmt2;if(combo){const [a,b]=domainOf(lineSeries);scale2=niceScale(Math.min(0,a),Math.max(b,a+1),target);for(let t=scale2.min;t<=scale2.max+scale2.step*1e-6&&ticks2.length<12;t+=scale2.step)ticks2.push(Number(t.toFixed(10)));tickFmt2=v=>chartNumberFormat({...d,decimals:stepDec(Math.abs(v))},true)(v);}
 const legend=d.showLegend!==false&&series.length>1&&type!=='gantt';
 const yTitleW=d.yLabel?width(d.yLabel,F(18)):0,yTitleMode=!d.yLabel||horizontal?'none':yTitleW<=Math.min(240,W*.42)?'horizontal':'rotate';
 const occupied=[];
 const valueLabel=(x,y,value,bounds,anchor='middle',fill=ink,haloOn=true)=>{const tw=width(value,F(18))+8,bx=anchor==='start'?x:anchor==='end'?x-tw:x-tw/2,box={x:bx,y:y-F(21),w:tw,h:F(26)};
  const P=5;if(box.x<bounds.l-2||box.x+tw>bounds.r+2||box.y<2||box.y+F(23)>bounds.b+5||occupied.some(q=>{const p=q.pad??P;return box.x-p<q.x+q.w&&box.x+box.w+p>q.x&&box.y-p<q.y+q.h&&box.y+box.h+p>q.y;}))return '';
  occupied.push(box);return text(x,y,value,F(18),anchor,`data-chart-label="value" ${haloOn?`paint-order="stroke" stroke="${halo}" stroke-width="4" stroke-linejoin="round"`:''}`).replace(`fill="${ink}" `,`fill="${fill}" `);};
 const legendCols=Math.min(series.length,Math.max(1,Math.floor((W-80)/190))),legendRows=legend?Math.ceil(series.length/legendCols):0,legendHeight=legendRows*F(29);
 if(horizontal){
  const catW=Math.min(W*.3,Math.max(60,...labels.map(l=>width(l,tickFont)+18))),left=catW+8,right=W-(showValues?Math.max(56,...barSeries.map(s=>Math.max(...(s.values||[0]).map(v=>width(fmt(v),F(18))))).concat([0]))+16:24),top=10;
  const bottom=H-12-legendHeight-(d.xLabel?30:0)-30,height=bottom-top,xOf=v=>left+(numeric(v)-scale.min)/(scale.max-scale.min)*(right-left),zeroX=xOf(Math.max(scale.min,Math.min(scale.max,0)));
  const band=height/Math.max(1,labels.length),bar=band*.62;
  ticks.forEach(v=>{const x=xOf(v);svg+=`<line x1="${x}" y1="${top}" x2="${x}" y2="${bottom}" stroke="${grid}" stroke-opacity=".55"/>`+text(x,bottom+F(24),tickFmt(v),tickFont-2,'middle','data-chart-label="tick"');});
  svg+=`<line x1="${zeroX}" y1="${top}" x2="${zeroX}" y2="${bottom}" stroke="${ink}" stroke-width="1.5" data-zero-baseline="true"/>`;
  labels.forEach((label,i)=>{const yc=top+band*(i+.5);
   if(hl===i&&series.length>1)svg+=`<rect x="${left}" y="${top+band*i}" width="${right-left}" height="${band}" fill="${hlColor}" fill-opacity=".12"/>`;
   if(!(band<tickFont*1.15&&i%Math.ceil(tickFont*1.15/band)))svg+=text(left-10,yc+6,fit(label,catW-10,tickFont),tickFont,'end',`data-chart-label="category"`).replace('<text ',`<text data-full="${esc(label)}" `);
   if(type==='gantt'){const start=series.length>1?numeric(series[0].values?.[i]):0,len=numeric((series[1]||series[0]).values?.[i]),c=hl===i?hlColor:colorOf(series[1]||series[0],1);const x1=xOf(start),x2=xOf(start+len);
    svg+=`<rect x="${Math.min(x1,x2)}" y="${yc-bar/2}" width="${Math.max(2,Math.abs(x2-x1))}" height="${bar}" rx="${Math.min(8,bar/3)}" fill="${c}" data-value="${len}"><title>${esc(label)}: ${esc(fmt(start))} → ${esc(fmt(start+len))}</title></rect>`;
    if(showValues){const lab=fmt(len),inside=Math.abs(x2-x1)>width(lab,F(17))+16;svg+=inside?text((x1+x2)/2,yc+6,lab,F(17),'middle',`data-chart-label="value"`).replace(`fill="${ink}"`,`fill="${contrastColor(c)}"`):valueLabel(Math.max(x1,x2)+8,yc+6,lab,{l:left,r:W,b:bottom},'start');}
    return;}
   let pos=0,neg=0;const slot=stacked?bar:bar/barSeries.length;
   barSeries.forEach((s,j)=>{const v=numeric(s.values?.[i]),c=(hl===i&&barSeries.length===1)?hlColor:colorOf(s,j);let x1,x2,y=stacked?yc-bar/2:yc-bar/2+slot*j;
    if(stacked){if(v>=0){x1=xOf(pos);pos+=v;x2=xOf(pos);}else{x2=xOf(neg);neg+=v;x1=xOf(neg);}}else{x1=Math.min(zeroX,xOf(v));x2=Math.max(zeroX,xOf(v));}
    svg+=`<rect x="${x1}" y="${y}" width="${Math.max(1,x2-x1)}" height="${Math.max(1,slot-2)}" rx="2" fill="${c}" data-value="${v}"><title>${esc(label)} · ${esc(s.name)}: ${esc(fmt(v))}</title></rect>`;
    if(showValues&&v){const lab=fmt(v);if(stacked||d.labelPos==='inside'){if(x2-x1>width(lab,F(16))+10&&slot>F(16)+4)svg+=text((x1+x2)/2,y+slot/2+6,lab,F(16),'middle','data-chart-label="value"').replace(`fill="${ink}"`,`fill="${contrastColor(c)}"`);}
     else svg+=valueLabel(v>=0?x2+8:x1-8,y+slot/2+6,lab,{l:0,r:W,b:H},v>=0?'start':'end');}
   });
   if(stacked&&showValues&&barSeries.length>1)svg+=valueLabel(xOf(pos)+8,yc+6,fmt(pos),{l:0,r:W,b:H},'start');
  });
  if(d.xLabel)svg+=text((left+right)/2,bottom+54,fit(d.xLabel,right-left),F(18),'middle','data-chart-label="x-title"');
 }else{
  const tickW=Math.max(F(64),...ticks.map(v=>width(tickFmt(v),tickFont)+16)),tick2W=combo?Math.max(F(56),...ticks2.map(v=>width(tickFmt2(v),tickFont)+16)):0;
  const left=tickW+(yTitleMode==='rotate'?34:0),right=W-(combo?tick2W:22),top=yTitleMode==='horizontal'||combo?54:32;
  const xStep=Math.max(1,(right-left)/Math.max(1,labels.length)),rows=labels.map(label=>wrap(label,Math.max(30,xStep-10))),labelRows=Math.min(3,Math.max(...rows.map(r=>r.length),1));
  const catFs=F(20),tilt=labels.length>8&&Math.max(...rows.map(r=>Math.max(...r.map(s=>width(s,catFs)))))>xStep-4;let tiltSkip=1,tiltW=0; // v12.40
  if(tilt){tiltSkip=Math.max(1,Math.ceil(catFs*1.25/(xStep*.7071)));tiltW=Math.min(Math.max(...labels.map(l=>width(l,catFs))),Math.max(40,H*.26/.7071));}
  const labelBlock=tilt?tiltW*.7071+catFs*.9:labelRows*lineHeight;
  const bottom=Math.max(top+45,H-12-legendHeight-(d.xLabel?32:0)-labelBlock-16),height=bottom-top;
  const yOf=v=>bottom-(numeric(v)-scale.min)/(scale.max-scale.min)*height,zeroY=yOf(Math.max(scale.min,Math.min(scale.max,0)));
  const y2Of=v=>scale2?bottom-(numeric(v)-scale2.min)/(scale2.max-scale2.min)*height:0;
  ticks.forEach((value,k)=>{const y=yOf(value);svg+=`<line x1="${left}" y1="${y}" x2="${right}" y2="${y}" stroke="${grid}" stroke-opacity=".65"/>`+text(left-10,y+6,tickFmt(value),tickFont,'end','data-chart-label="tick"');});
  if(combo)ticks2.forEach(v=>{svg+=text(right+10,y2Of(v)+6,tickFmt2(v),tickFont,'start','data-chart-label="tick2"');});
  svg+=`<line x1="${left}" y1="${zeroY}" x2="${right}" y2="${zeroY}" stroke="${ink}" stroke-width="1.5" data-zero-baseline="true"/>`;
  if(hl>=0&&(barSeries.length>1||type==='line'))svg+=`<rect x="${left+xStep*hl}" y="${top}" width="${xStep}" height="${height}" fill="${hlColor}" fill-opacity=".12"/>`;
  const bounds={l:left,r:right,b:bottom};
  lineSeries.forEach((s,jj)=>{const Y=combo?y2Of:yOf;labels.forEach((_,i)=>{const x=left+xStep*(i+.5),y=Y(s.values?.[i]);occupied.push({x:x-6,y:y-6,w:12,h:12,pad:0});});});
  labels.forEach((label,i)=>{let pos=0,neg=0;const slot=xStep*.78,bw=stacked?slot:slot/Math.max(1,barSeries.length);
   barSeries.forEach((s,j)=>{const v=numeric(s.values?.[i]),c=(hl===i&&barSeries.length===1)?hlColor:colorOf(s,j),x=left+xStep*i+(xStep-slot)/2+(stacked?0:bw*j);let y1,y2;
    if(stacked){if(v>=0){y2=yOf(pos);pos+=v;y1=yOf(pos);}else{y1=yOf(neg);neg+=v;y2=yOf(neg);}}else{y1=Math.min(yOf(v),zeroY);y2=Math.max(yOf(v),zeroY);}
    svg+=`<rect x="${x}" y="${y1}" width="${Math.max(1,bw-3)}" height="${Math.max(0,y2-y1)}" fill="${c}" rx="2" data-value="${v}"><title>${esc(label)} · ${esc(s.name)}: ${esc(fmt(v))}</title></rect>`;
    if(showValues&&v){const lab=fmt(v);if(stacked||d.labelPos==='inside'){if(y2-y1>24&&bw-3>width(lab,F(15))+4)svg+=text(x+(bw-3)/2,(y1+y2)/2+6,lab,F(15),'middle','data-chart-label="value"').replace(`fill="${ink}"`,`fill="${contrastColor(c)}"`);}
     else{const out=valueLabel(x+(bw-3)/2,v>=0?y1-10:y2+24,lab,bounds);if(out)svg+=out;else if(y2-y1>F(30)&&bw-3>width(lab,F(18))+4)svg+=valueLabel(x+(bw-3)/2,v>=0?y1+F(22):y2-8,lab,bounds,'middle',contrastColor(c),false);}}
   });
   if(stacked&&showValues&&barSeries.length>1)svg+=valueLabel(left+xStep*(i+.5),yOf(pos)-10,fmt(pos),bounds);
  });
  lineSeries.forEach((s,jj)=>{const j=combo?jj+1:jj,stroke=colorOf(s,j),Y=combo?y2Of:yOf,f=combo?fmt2:fmt;
   const points=labels.map((_,i)=>[left+xStep*(i+.5),Y(s.values?.[i])]);
   svg+=`<polyline points="${points.map(pt=>pt.join(',')).join(' ')}" fill="none" stroke="${stroke}" stroke-width="${thumb?9:3.5}" stroke-linecap="round" stroke-linejoin="round"/>`;
   points.forEach(([x,y],i)=>{const val=numeric(s.values?.[i]),c=hl===i?hlColor:stroke;svg+=`<circle cx="${x}" cy="${y}" r="${(hl===i?7:5)*(thumb?1.8:1)}" fill="${c}" stroke="${halo}" stroke-width="1.5"><title>${esc(labels[i])} · ${esc(s.name)}: ${esc(f(val))}</title></circle>`;if(showValues)svg+=valueLabel(x,y-12,f(val),bounds)||valueLabel(x,y+28,f(val),bounds)||valueLabel(x+12,y+6,f(val),bounds,'start')||valueLabel(x-12,y+6,f(val),bounds,'end');});
  });
  labels.forEach((label,i)=>{const x=left+xStep*(i+.5);
   if(tilt){if(i%tiltSkip)return;const ax=x+catFs*.3,ay=bottom+catFs*.95,mw=Math.min(tiltW,(ax-2)/.7071);svg+=`<text x="${ax}" y="${ay}" transform="rotate(-45 ${ax} ${ay})" text-anchor="end" font-size="${catFs}" font-weight="${hl===i?800:600}" fill="${ink}" data-chart-label="category" data-tilt="45"><title>${esc(label)}</title>${esc(fit(label,mw,catFs))}</text>`;return;}
   const lines=rows[i].slice(0,labelRows);if(rows[i].length>labelRows)lines[labelRows-1]=fit(lines.at(-1)+'…',xStep-10);
   svg+=`<text x="${x}" y="${bottom+27}" text-anchor="middle" font-size="${F(20)}" font-weight="${hl===i?800:600}" fill="${ink}" data-chart-label="category"><title>${esc(label)}</title>${lines.map((l,j)=>`<tspan x="${x}" dy="${j?lineHeight:0}">${esc(l)}</tspan>`).join('')}</text>`;
  });
  if(d.xLabel)svg+=text((left+right)/2,bottom+labelBlock+35,fit(d.xLabel,right-left),20,'middle','data-chart-label="x-title"');
  if(yTitleMode==='horizontal'||(combo&&d.yLabel))svg+=`<text x="${Math.max(8,left-10)}" y="24" text-anchor="${left-10-yTitleW>8?'end':'start'}" font-size="${F(18)}" font-weight="700" fill="${ink}" data-chart-label="y-title" data-orientation="horizontal"><title>${esc(d.yLabel)}</title>${esc(fit(d.yLabel,Math.max(120,left+120)))}</text>`;
  else if(yTitleMode==='rotate'){const cy=(top+bottom)/2;const ls=width(d.yLabel,F(18))>height?wrap(d.yLabel,height).slice(0,2):[d.yLabel],tx=ls.length>1?16:23;svg+=`<text x="${tx}" y="${cy}" transform="rotate(-90 ${tx} ${cy})" text-anchor="middle" font-size="${F(18)}" font-weight="700" fill="${ink}" data-chart-label="y-title" data-orientation="rotate"><title>${esc(d.yLabel)}</title>${ls.map((l,j)=>`<tspan x="${tx}" dy="${j?20:0}">${esc(fit(l,height))}</tspan>`).join('')}</text>`;}
  if(combo&&d.y2Label)svg+=text(Math.min(W-8,right+10),24,fit(d.y2Label,tick2W+60,F(18)),F(18),'end','font-weight="700" data-chart-label="y2-title"');
 }
 if(legend){const cw=(W-40)/legendCols;series.forEach((s,i)=>{const x=20+(i%legendCols)*cw,y=H-8-(legendRows-1-Math.floor(i/legendCols))*F(29),isLine=type==='line'||(combo&&i>0);svg+=isLine?`<line x1="${x}" y1="${y-7}" x2="${x+16}" y2="${y-7}" stroke="${colorOf(s,i)}" stroke-width="4" stroke-linecap="round"/>`:`<rect x="${x}" y="${y-14}" width="14" height="14" rx="3" fill="${colorOf(s,i)}"/>`;svg+=text(x+Math.max(20,F(23)),y,fit(s.name+(combo&&i>0?' (오른쪽 축)':''),cw-32,F(18)),F(18),'start','data-chart-label="legend"');});}
 return svg+'</svg>';
}

function tableDOM(data,thumb,editable=false){
 const t=elt('table','rv-data-table');if(thumb)t.classList.add('mini-table');const cells=(data?.cells||[['구분','내용'],['A','설명']]).slice(0,15),even=!!data?.striped,ncols=cells[0]?.length||1;
 const merges=Array.isArray(data?.merges)?data.merges:[],covered=new Set(),anchors=new Map();
 merges.forEach(m=>{anchors.set(m.r+':'+m.c,m);for(let r=m.r;r<m.r+m.rowspan;r++)for(let c=m.c;c<m.c+m.colspan;c++)if(r!==m.r||c!==m.c)covered.add(r+':'+c);});
 const colgroup=elt('colgroup');for(let col=0;col<ncols;col++){const node=elt('col');node.style.width=(data?.colWidths?.[col]??100/ncols)+'%';colgroup.append(node);}t.append(colgroup);
 cells.forEach((row,i)=>{const tr=elt('tr');tr.style.height=(data?.rowHeights?.[i]??100/cells.length)+'%';for(const [column,v] of (row||[]).slice(0,10).entries()){
  const key=i+':'+column;if(covered.has(key))continue;const cell=txt(i?'td':'th',v),merged=anchors.get(key),style=data?.cellStyles?.[key]||{};
  if(merged){cell.rowSpan=merged.rowspan;cell.colSpan=merged.colspan;}
  if(editable){cell.dataset.tableRow=i;cell.dataset.tableCol=column;cell.dataset.cellEditable='true';cell.title='클릭: 셀 선택 · 더블클릭/Enter: 글자 편집 · Delete: 표 삭제 · Shift+클릭: 영역 선택';cell.tabIndex=0;}
  cell.style.background=style.gradient?`linear-gradient(${M.clamp(Number(style.gradient.angle)||0,0,360)}deg, ${M.hex(style.gradient.from,'#426BA4')}, ${M.hex(style.gradient.to,'#DCEAF4')})`:(style.fill||((i===0)?data?.headFill||'#DAEAF4':even&&i%2===0?'#EDF3F8':data?.cellFill||'#FFFFFF'));
  const borders=M.tableBorderColors(data||{},i,column);const bw=data?.borderWidth==null?1:M.clamp(Number(data.borderWidth)||0,0,8);for(const [side,color] of Object.entries(borders))cell.style['border'+side[0].toUpperCase()+side.slice(1)]=bw>0?bw+'px solid '+color:'0 none '+color;
  if(style.textColor)cell.style.color=style.textColor;if(style.bold)cell.style.fontWeight='700';if(style.fontSize)cell.style.fontSize=M.clamp(Number(style.fontSize),10,52)+'px';if(style.fontFamily)cell.style.fontFamily=style.fontFamily;tr.append(cell);
 }t.append(tr)});return t;
}
function eraseMaskUrl(o){
 const strokes=o.eraseStrokes||[];if(!strokes.length)return '';
 const canvas=document.createElement('canvas');canvas.width=Math.round(Math.max(1,o.w));canvas.height=Math.round(Math.max(1,o.h));
 const ctx=canvas.getContext('2d');if(!ctx)return '';
 ctx.fillStyle='#ffffff';ctx.fillRect(0,0,canvas.width,canvas.height);
 ctx.globalCompositeOperation='destination-out';ctx.lineJoin='round';ctx.lineCap='round';
 for(const stroke of strokes){const pts=stroke.points||[];if(!pts.length)continue;
  ctx.lineWidth=Math.max(4,Number(stroke.size)||28);
  ctx.beginPath();ctx.moveTo(pts[0][0]*canvas.width,pts[0][1]*canvas.height);
  for(let i=1;i<pts.length;i++)ctx.lineTo(pts[i][0]*canvas.width,pts[i][1]*canvas.height);
  if(pts.length>1)ctx.stroke();
  for(const [u,v] of [pts[0],pts[pts.length-1]]){ctx.beginPath();ctx.arc(u*canvas.width,v*canvas.height,ctx.lineWidth/2,0,Math.PI*2);ctx.fill();}
 }
 return 'url("'+canvas.toDataURL('image/png')+'")';
}
function applyEraseMask(n,o){const mask=eraseMaskUrl(o);if(mask)n.style.setProperty('--rv-erase-mask',mask);else n.style.removeProperty('--rv-erase-mask');}
// v12.41: 양식 04·07 목차 칸 — 고정 파스텔 대신 테마별 칸 모양(강조 방식·모서리). 파스텔 기본색일 때만 적용 → 사용자가 바꾼 색·테두리·모서리는 그대로.
const PC_TOC_PASTEL=new Set(['#DDEAF7','#E2F2ED','#F4E8D7','#E8E2F3','#E5F0FA','#E8F2EB','#F1E8F4','#FAEFDE']);
const PC_CARD_DEFAULT={mode:'top',w:5,r:10};
const PC_CARD_STYLE={'nintendo-light':{mode:'border',w:2,r:18},'krafton-light':{mode:'left',w:5,r:2},'pro-ivory-brick':{mode:'top',w:4,r:0},'google-light':{mode:'border',w:1.5,r:16},'kakao-bank-light':{mode:'top',w:8,r:18},'zara-editorial':{mode:'top',w:3,r:0},'malfoy-v122-archive':{mode:'border',w:1.5,r:0}};
function pcSurfaceFill(c){
 const chroma=h=>{const v=[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));return Math.max(...v)-Math.min(...v);};
 const ok=[c.soft,c.tint].filter(x=>M.isHex(x)&&M.isHex(c.paper)&&ratio(x,c.paper)>=1.04).sort((a,b)=>chroma(a)-chroma(b));
 if(ok.length)return ok[0];
 if(!M.isHex(c.paper)||!M.isHex(c.ink))return c.soft||c.paper;
 return '#'+[1,3,5].map(i=>Math.round(parseInt(c.paper.slice(i,i+2),16)*.94+parseInt(c.ink.slice(i,i+2),16)*.06).toString(16).padStart(2,'0')).join('').toUpperCase();
}
function pcRailColor(c){
 for(const x of [c.accent,c.accent2])if(M.isHex(x)&&M.isHex(c.paper)&&ratio(x,c.paper)>=3)return x;
 if(!M.isHex(c.accent)||!M.isHex(c.paper)||!M.isHex(c.ink))return c.ink||'#356A99';
 for(let k=.1;k<=1.001;k+=.1){const m='#'+[1,3,5].map(i=>Math.round(parseInt(c.accent.slice(i,i+2),16)*(1-k)+parseInt(c.ink.slice(i,i+2),16)*k).toString(16).padStart(2,'0')).join('').toUpperCase();if(ratio(m,c.paper)>=3)return m;}
 return c.ink;
}
function pcIsRail(o,page){if(!o||!page)return false;const role=o.pcCardRole||o.role,tpl=Number(o.pcCardTpl??page.templateId);return tpl===6&&(role==='toc-rail'||(role==='template-decor'&&o.decorOriginal==='dot'));}
function pcThemeRail(o,page,palettes){
 // v12.43: 06 레일 선(stroke)·점(fill) — 기본 파랑일 때만 테마색
 if(!pcIsRail(o,page)||o.style?.gradient)return null;
 const v=String(o.kind==='line'?o.style?.stroke:o.style?.fill||'').toUpperCase();
 return v==='#356A99'?pcRailColor(bgObj(page,palettes)):null;
}
function pcSepColor(c){
 // v12.44: 05 구분선 — 테마 구분선색(rule). 바탕과 너무 비슷하면(대비<1.5) 글자색 쪽으로 섞음
 const base=M.isHex(c.rule)?c.rule:null;if(!M.isHex(c.paper)||!M.isHex(c.ink))return base||'#C2CAD4';
 if(base&&ratio(base,c.paper)>=1.5)return base;
 const from=base||c.paper;
 for(let k=.1;k<=1.001;k+=.1){const m='#'+[1,3,5].map(i=>Math.round(parseInt(from.slice(i,i+2),16)*(1-k)+parseInt(c.ink.slice(i,i+2),16)*k).toString(16).padStart(2,'0')).join('').toUpperCase();if(ratio(m,c.paper)>=1.5)return m;}
 return c.ink;
}
function pcThemeSep(o,page,palettes){
 if(!o||!page||o.kind!=='line'||o.style?.gradient)return null;const role=o.pcCardRole||o.role,tpl=Number(o.pcCardTpl??page.templateId);
 if(role!=='toc-separator'||tpl!==5)return null;
 return ['#97A8B8','#C2CAD4'].includes(String(o.style?.stroke||'').toUpperCase())?pcSepColor(bgObj(page,palettes)):null;
}
function pcThemeCard(o,page,palettes){
 if(!o||!page||o.kind!=='shape')return null;
 {const rc=pcThemeRail(o,page,palettes);if(rc)return {fill:rc,mode:'fill',border:false,radius:null};}
 // v12.42: 복사·복제한 칸은 원래 역할·양식(pcCardRole·pcCardTpl)으로 판단 → 붙여넣어도 파스텔로 안 돌아감
 const role=o.pcCardRole||o.role,tpl=Number(o.pcCardTpl??page.templateId);
 // v12.42: 05·06 목차 칸 #F2F6FB, 16 타임라인 단계 #E8F1F7(기본색 그대로일 때만) → 테마 바탕 면. 모양·테두리는 그대로
 if(!o.style?.gradient&&typeof o.style?.fill==='string'){const F=o.style.fill.toUpperCase();
  if((role==='toc-entry'&&[5,6].includes(tpl)&&F==='#F2F6FB')||(role==='timeline-step'&&tpl===16&&F==='#E8F1F7'))return {fill:pcSurfaceFill(bgObj(page,palettes)),mode:'fill',border:false,radius:null};}
 if(role!=='toc-entry'||![4,7].includes(tpl))return null;
 const s=o.style||{};if(s.gradient||typeof s.fill!=='string'||!PC_TOC_PASTEL.has(s.fill.toUpperCase()))return null;
 const p=paletteFor(page,palettes)||{},c=bgObj(page,palettes),cfg=PC_CARD_STYLE[page.themeId]||PC_CARD_DEFAULT;
 const dark=M.isHex(c.paper)&&ratio(c.paper,'#000000')<4.2;
 const fill=M.isHex(p.categoryCardFill)?p.categoryCardFill:(dark?c.soft:c.paper);
 const radius=(!o.shapeType||o.shapeType==='rect')?cfg.r:null; // 기본 직사각형일 때만 테마 모서리, '둥근 사각형' 등으로 바꾸면 사용자 값
 const border=s.borderWidth==null&&(!s.stroke||s.stroke==='transparent'||String(s.stroke).toUpperCase()==='#BFD3E6');
 return {fill,mode:cfg.mode,w:cfg.w,radius,border,accent:c.accent,rule:c.rule};
}
function resolveToken(v,colors){if(!v)return null;const m=/^var\(--([a-z]+)\)$/.exec(v);return m?colors[m[1]]||null:v;}
function effectiveBackdrop(o,page,palettes){
 const pal=paletteFor(page,palettes),colors=bgObj(page,palettes),objFill=o.style?.fill;
 const token=pcThemeCard(o,page,palettes)?.fill||resolveToken(objFill,colors);
 if(M.isHex(token)&&Number(o.style?.bgTransparency||0)<30)return token;
 // Respect the visible, higher-z filled object beneath this text rather than
 // assuming every label sits directly on the page background.
 const cx=o.x+o.w/2,cy=o.y+o.h/2;
 const covering=(page.objects||[]).filter(q=>q.id!==o.id&&!q.hidden&&!q.unplaced&&q.z<o.z&&
   cx>=q.x&&cx<=q.x+q.w&&cy>=q.y&&cy<=q.y+q.h&&Number(q.style?.bgTransparency||0)<30)
  .sort((a,b)=>b.z-a.z);
 for(const underneath of covering){
  const fill=resolveToken(underneath.style?.fill,colors)||resolveToken(underneath.frameFill,colors);
  if(M.isHex(fill))return fill;
  if(underneath.style?.gradient){const g=underneath.style.gradient;if(M.isHex(g.from)&&M.isHex(g.to))return mixColors(g.from,g.to,.5);}
 }

 const parent=page.objects?.find(item=>item.id===o.parentId);
 if(parent){const parentFill=resolveToken(parent.style?.fill,colors);
  if(M.isHex(parentFill)&&parentFill!=='#FFFFFF')return parentFill;
  const frame=resolveToken(parent.frameFill,colors);if(M.isHex(frame))return frame;
 }
 if(o.role==='template-frame'){const c=resolveToken(o.frameFill,colors);if(M.isHex(c))return c;}
 // Large original template color fields: these occupy the entire canvas or side.
 // The template's opaque accent panels sit *above* the page gradient.
 // Calculate contrast against the visible panel, not the obscured gradient.
 if(page.templateId===2&&o.x+o.w/2<555)return colors.accent;
 if(page.templateId===20&&!page.gradient?.enabled)return page.pageBgColor||colors.accent;
 if(page.templateId===3&&!page.gradient?.enabled)return page.pageBgColor||colors.soft;
 const overMedia=page.objects?.find(m=>m.role==='media-slot'&&m.id!==o.id&&o.x+o.w/2>=m.x&&o.x+o.w/2<=m.x+m.w&&o.y+o.h/2>=m.y&&o.y+o.h/2<=m.y+m.h);
 if(overMedia)return '#132941';
 if(page.gradient?.enabled){
  // CSS linear-gradient: 0deg points upward, 90deg rightward. Sample at
  // the actual text object's center, rather than the page midpoint.
  const angle=Number(page.gradient.angle||0)*Math.PI/180,dx=Math.sin(angle),dy=-Math.cos(angle);
  const cx=o.x+o.w/2-560,cy=o.y+o.h/2-395;
  const span=Math.max(1,Math.abs(dx)*560+Math.abs(dy)*395);
  const t=M.clamp(.5+(cx*dx+cy*dy)/(2*span),0,1);
  return mixColors(page.gradient.from,page.gradient.to,t);
 }
 if(page.templateId===20)return page.pageBgColor||colors.accent;
 if(page.templateId===3)return page.pageBgColor||colors.soft;
 if(page.templateId===2&&o.x+o.w/2<555)return colors.accent;
 const behind=page.objects?.find(m=>m.role==='media-slot'&&m.id!==o.id&&o.x+o.w/2>=m.x&&o.x+o.w/2<=m.x+m.w&&o.y+o.h/2>=m.y&&o.y+o.h/2<=m.y+m.h);
 if(behind)return '#132941';
 // Page color overrides the palette paper.
 return page.pageBgColor||colors.paper;
}
function mixColors(a,b,t){if(!M.isHex(a)||!M.isHex(b))return a||b||'#FFFFFF';return '#'+[1,3,5].map(i=>Math.round(parseInt(a.slice(i,i+2),16)*(1-t)+parseInt(b.slice(i,i+2),16)*t).toString(16).padStart(2,'0')).join('').toUpperCase();}
function gradientSample(g,x,y,rect){
 if(!g||!M.isHex(g.from)||!M.isHex(g.to))return null;
 const a=Number(g.angle??90)*Math.PI/180,dx=Math.sin(a),dy=-Math.cos(a);
 const cx=rect.x+rect.w/2,cy=rect.y+rect.h/2,span=Math.max(1,Math.abs(dx)*rect.w/2+Math.abs(dy)*rect.h/2);
 const t=M.clamp(.5+((x-cx)*dx+(y-cy)*dy)/(2*span),0,1);
 return mixColors(g.from,g.to,t);
}
function sampleTextBackdrop(o,page,palettes,x,y){
 const colors=bgObj(page,palettes),fill=pcThemeCard(o,page,palettes)?.fill||resolveToken(o.style?.fill,colors),opacity=Number(o.style?.bgTransparency||0);
 const ownRect={x:o.x,y:o.y,w:o.w,h:o.h};
 if(o.style?.gradient&&opacity<30){const value=gradientSample(o.style.gradient,x,y,ownRect);if(value)return value;}
 if(M.isHex(fill)&&opacity<30)return fill;
 // Search actual local coverage at this point, in descending z-order.
 const candidates=(page.objects||[]).filter(q=>q.id!==o.id&&!q.hidden&&!q.unplaced&&q.z<o.z&&q.kind!=='line'&&
  x>=q.x&&x<=q.x+q.w&&y>=q.y&&y<=q.y+q.h&&Number(q.style?.bgTransparency||0)<30)
  .sort((a,b)=>b.z-a.z);
 for(const q of candidates){
  const grad=q.style?.gradient?gradientSample(q.style.gradient,x,y,q):null;if(grad)return grad;
  const color=pcThemeCard(q,page,palettes)?.fill||resolveToken(q.style?.fill,colors)||resolveToken(q.frameFill,colors);
  if(M.isHex(color))return color;
 }
 const parent=page.objects?.find(q=>q.id===o.parentId);
 if(parent){const grad=gradientSample(parent.style?.gradient,x,y,parent);if(grad)return grad;
  const color=resolveToken(parent.style?.fill,colors)||resolveToken(parent.frameFill,colors);if(M.isHex(color))return color;}
 if(o.role==='template-frame'){const color=resolveToken(o.frameFill,colors);if(M.isHex(color))return color;}
 if(page.templateId===2&&x<555)return colors.accent;
 if(page.templateId===20&&!page.gradient?.enabled)return page.pageBgColor||colors.accent;
 if(page.templateId===3&&!page.gradient?.enabled)return page.pageBgColor||colors.soft;
 const media=page.objects?.find(m=>m.kind==='image'||m.kind==='video');
 if(media&&media.id!==o.id&&x>=media.x&&x<=media.x+media.w&&y>=media.y&&y<=media.y+media.h)return '#596477'; // Unknown imagery, readability safeguard only.
 if(page.gradient?.enabled){const value=gradientSample(page.gradient,x,y,{x:0,y:0,w:M.W,h:M.H});if(value)return value;}
 return page.pageBgColor||colors.paper;
}
function pcVividBg(hex){ /*pc-v12510 채도 높고 중간 밝기(빨강·파랑·보라 등) = 흰 글씨가 더 잘 보임*/
 if(!M.isHex(hex))return false;const v=String(hex).replace('#','');const f=v.length===3?v.split('').map(c=>c+c).join(''):v.slice(0,6);const [r,g,b]=[0,2,4].map(i=>parseInt(f.slice(i,i+2),16)/255);
 const mx=Math.max(r,g,b),mn=Math.min(r,g,b),L=(mx+mn)/2,S=mx===mn?0:(mx-mn)/(1-Math.abs(2*L-1));return S>=.55&&L>=.28&&L<=.62;}
function autoTextContrast(o,page,palettes){
 const x=o.x,y=o.y,w=o.w,h=o.h;
 const offsets=[[.08,.16],[.5,.16],[.92,.16],[.08,.5],[.5,.5],[.92,.5],[.08,.84],[.5,.84],[.92,.84]];
 const samples=offsets.map(([a,b])=>sampleTextBackdrop(o,page,palettes,x+w*a,y+h*b));
 const dark='#05090D',light='#FFFFFF';
 const score=color=>Math.min(...samples.map(bg=>ratio(color,bg)));
 const d=score(dark),l=score(light),vivid=l>=3&&samples.every(pcVividBg);/*pc-v12510*/const color=vivid?light:d>=l?dark:light;
 return {color,worst:vivid?Math.max(l,4.5):Math.max(d,l),middle:samples[4],sampleCount:samples.length,vivid};
}
function bestTextColor(bg){return contrastColor(bg);}
// Playback configuration belongs to each media object, never to the global player.
// The original media bytes and browser-native playback controls remain untouched.
function configurePlayback(el, settings, visual=false){
 const media=settings||{},begin=M.clamp(Number(media.clipStart)||0,0,86400),requestedEnd=Number(media.clipEnd)||0;
 const volume=M.clamp(Number(media.volume??100)||0,0,100)/100;
 el.__rvNominalVolume=volume;
 el.__rvFadeFactor=1;
 const fadeIn=M.clamp(Number(media.fadeIn)||0,0,10),fadeOut=M.clamp(Number(media.fadeOut)||0,0,10);
 el.muted=!!media.muted;el.loop=false;el.autoplay=!!media.autoplay;el.volume=volume;
 const end=()=>{const d=Number(el.duration);return Math.max(begin,requestedEnd>begin?Math.min(requestedEnd,Number.isFinite(d)?d:requestedEnd):(Number.isFinite(d)?d:begin));};
 let frame=0,completed=false,lastOpacity=1,restarting=false;
 const cancelTick=()=>{if(frame){cancelAnimationFrame(frame);frame=0;}};
 // No repeated currentTime seek / play / pause operations after a video reaches the end.
 const finish=()=>{
   if(completed)return;
   completed=true;cancelTick();el.autoplay=false;el.dataset.rvPlayback='finished';
   if(!el.paused)try{el.pause();}catch(_){}
 };
 const restartLoop=()=>{
  if(restarting||!el.isConnected)return;
  restarting=true;cancelTick();
  try{el.currentTime=begin;}catch(_){}
  const promise=el.play();if(promise?.catch)promise.catch(()=>{}).finally(()=>{restarting=false;});else restarting=false;
 };
 const paint=()=>{
  if(completed||!el.isConnected)return;
  const t=Math.max(begin,Number(el.currentTime)||0),limit=end(),remaining=Math.max(0,limit-t);
  const inFactor=fadeIn?Math.min(1,Math.max(0,(t-begin)/fadeIn)):1;
  const outFactor=fadeOut?Math.min(1,remaining/fadeOut):1;
  const factor=Math.max(0,Math.min(inFactor,outFactor,1));
  el.__rvFadeFactor=factor;
  const v=el.__rvNominalVolume*(el.__rvUserVolume??1)*factor;if(Math.abs(el.volume-v)>.012)el.volume=v;
  if(visual&&Math.abs(lastOpacity-factor)>.015){el.style.opacity=String(factor);lastOpacity=factor;}
  // Treat the clip limit as an end event, never repeatedly seek to that same limit.
  if(limit>begin&&t>=limit-.045){if(media.loop)restartLoop();else finish();}
 };
 const tick=()=>{frame=0;if(completed||el.paused||!el.isConnected)return;paint();if(!completed&&!el.paused)frame=requestAnimationFrame(tick);};
 el.addEventListener('loadedmetadata',()=>{
  if(begin>0&&el.currentTime<begin-.05)try{el.currentTime=Math.min(begin,Number.isFinite(el.duration)?Math.max(0,el.duration-.05):begin);}catch(_){}
  if(!completed)paint();
 });
 el.addEventListener('play',()=>{
  // A genuine manual replay after completion is allowed; autoplay never re-arms itself.
  if(completed){completed=false;el.dataset.rvPlayback='replayed';el.volume=volume*(el.__rvUserVolume??1);
    if(end()>begin&&el.currentTime>=end()-.06)try{el.currentTime=begin;}catch(_){}
  }
  paint();if(!frame&&!completed&&!el.paused)frame=requestAnimationFrame(tick);
 });
 el.addEventListener('timeupdate',()=>{if(!completed)paint();});
 el.addEventListener('ended',()=>{if(media.loop)restartLoop();else finish();});
 el.addEventListener('pause',()=>{cancelTick();});
 el.addEventListener('seeking',()=>{if(!completed&&el.currentTime<begin-.1)try{el.currentTime=begin;}catch(_){};});
 return el;
}
// A thin rectangle cannot inherit the geometry of a much taller rounded card.
// Paint a constant-width band along the card's two complete upper quarter-arcs.
function roundedTopAccent(width,radius,thickness=7){
 const w=Math.max(1,Number(width)||1),t=Math.min(w/2,Math.max(1,Number(thickness)||1));
 const r=Math.min(w/2,Math.max(0,Number(radius)||0)),h=Math.max(t,r);
 const f=n=>String(Math.round(n*1000)/1000);
 if(r===0)return {width:w,height:h,radius:r,thickness:t,path:`M0 0 H${f(w)} V${f(t)} H0 Z`};
 if(r<=t)return {width:w,height:h,radius:r,thickness:t,path:`M0 ${f(r)} A${f(r)} ${f(r)} 0 0 1 ${f(r)} 0 H${f(w-r)} A${f(r)} ${f(r)} 0 0 1 ${f(w)} ${f(r)} V${f(t)} H0 Z`};
 const inner=r-t;
 // v12.19: inner edge is an ellipse (rx=r, ry=r-t) so the band thins out to nothing at both ends.
 return {width:w,height:h,radius:r,thickness:t,tapered:true,path:`M0 ${f(r)} A${f(r)} ${f(r)} 0 0 1 ${f(r)} 0 H${f(w-r)} A${f(r)} ${f(r)} 0 0 1 ${f(w)} ${f(r)} A${f(r)} ${f(inner)} 0 0 0 ${f(w-r)} ${f(t)} H${f(r)} A${f(r)} ${f(inner)} 0 0 0 0 ${f(r)} Z`};
}
function topAccentCard(o,page){
 if(o.kind!=='shape'||o.role!=='manual-decoration'||o.h>9||o.w<130||String(o.text||'').trim())return null;
 return page.objects.find(c=>c.id!==o.id&&c.kind==='shape'&&c.shapeType!=='circle'&&c.linkTo&&c.w>=130&&c.h>=140&&Math.abs(c.x-o.x)<2&&Math.abs(c.y-o.y)<2&&Math.abs(c.w-o.w)<2)||null;
}
function topAccentSurface(card,width,thickness,className,template=false,inset=0){
 const radius=card.shapeType==='rect'?0:Math.max(0,Math.min(Number(card.style?.radius)||0,card.w/2,card.h/2)-inset);
 const geometry=roundedTopAccent(width-inset*2,radius,thickness),surface=elt('div',className+' rv-corner-accent-surface'),paint=elt('div','rv-corner-accent-paint');
 surface.setAttribute('aria-hidden','true');surface.dataset.cornerRadius=String(geometry.radius);surface.dataset.accentPath=geometry.path;
 surface.style.height=geometry.height+'px';surface.style.width='100%';
 paint.style.clipPath='path("'+geometry.path+'")';paint.style.background=template?'var(--accent)':'var(--rv-fill-bg,transparent)';
 paint.style.opacity=template?'1':'var(--rv-fill-opacity,1)';surface.append(paint);return surface;
}

function visualObject(o,page,palettes,mode,catalog){
 // Resolve embedded Malfoy asset IDs lazily instead of copying 13 large videos into project history.
 const mediaAsset=(typeof window!=='undefined'&&window.__MALFOY_MEDIA)||null;
 const mediaSrc=o.media?.src||(mediaAsset&&o.media?.assetRef&&mediaAsset[o.media.assetRef])||'';
 const mediaPoster=o.media?.poster||(mediaAsset&&o.media?.posterRef&&mediaAsset[o.media.posterRef])||'';
 const n=elt('div','rv-object rv-'+o.kind);n.dataset.objectId=o.id;n.dataset.kind=o.kind;if(o.kind==='shape'&&o.shapeType==='circle')n.dataset.shapeType='circle';else delete n.dataset.shapeType;if(o.kind==='shape'&&o.shapeType!=='circle'&&o.linkTo&&o.w>=130&&o.h>=140)n.classList.add('rv-court-nav-card');if(o.kind==='shape'&&o.role==='manual-decoration'&&o.h<=8&&page.objects.some(x=>x.kind==='shape'&&x.linkTo&&x.w===o.w&&Math.abs(x.x-o.x)<=2&&Math.abs(x.y-o.y)<=2))n.classList.add('rv-court-nav-top-rule');if(o.role)n.dataset.role=o.role;if(o.role==='cycle-step')n.classList.add('rv-cycle-step');if(['toc-entry','timeline-step'].includes(o.role)&&page.adaptiveLayout?.version){n.classList.add('rv-adaptive-entry');n.style.setProperty('--rv-layout-padding',(o.layoutPadding??6)+'px');}if(o.role==='template-card')n.classList.add('rv-template-card');if(o.role==='template-frame')n.classList.add('rv-template-frame');if(o.role==='timeline-step')n.classList.add('rv-timeline-step');
 n.style.left=o.x+'px';n.style.top=o.y+'px';n.style.width=o.w+'px';n.style.height=o.h+'px';n.style.zIndex=o.z||0;{const rot=Number(o.rotation)||0;if(rot&&['text','shape','image','line'].includes(o.kind)){n.style.rotate=rot+'deg';n.dataset.rotation=String(rot);}}
 // CSS theme outline uses editable document stroke, never a hard-coded immutable border.
 n.style.setProperty('--pc-object-stroke',(o.style||{}).stroke||'transparent');
 applyEraseMask(n,o);
 n.hidden=!!o.hidden;const s=o.style||{},p=paletteFor(page,palettes),base=(s.fill&&s.fill!=='transparent')?s.fill:(p.panel||'#FFF');
 const surface=s.gradient?`linear-gradient(${s.gradient.angle}deg,${s.gradient.from},${s.gradient.to})`:s.fill==='transparent'?(o.role==='template-frame'?(o.frameFill||'transparent'):'transparent'):(s.fill||'transparent');
 n.style.background='transparent';n.style.setProperty('--rv-fill-bg',surface);
 n.style.setProperty('--rv-fill-opacity',String(1-M.clamp(Number(s.bgTransparency)||0,0,100)/100));
 if(o.kind==='shape'&&['pentagon','hexagon'].includes(o.shapeType))n.classList.add('rv-polygon-shape','rv-'+o.shapeType);
 n.style.borderColor=s.stroke||'transparent';n.style.borderStyle=s.stroke==='transparent'?'none':'solid';n.style.borderWidth=s.stroke==='transparent'?'0':(o.role==='template-frame'?(s.strokeWidth||1.5):(String(o.id||'').includes('-court-')?Math.min(1,Number(s.strokeWidth)||1):1.5))+'px';n.style.borderRadius=o.kind==='shape'&&o.shapeType==='circle'?'50%':o.kind==='shape'&&o.shapeType==='rect'?'0px':(s.radius||0)+'px';if(s.borderWidth!=null&&!['line','table'].includes(o.kind)&&s.stroke&&s.stroke!=='transparent'){const bw=M.clamp(Number(s.borderWidth)||0,0,20);n.style.borderWidth=bw+'px';n.style.borderStyle=bw>0?'solid':'none';}if(o.kind==='table'){n.style.borderStyle='none';n.style.borderWidth='0';}if(o.kind==='line'){n.style.borderStyle='none';n.style.borderWidth='0';n.style.borderRadius='0';}if(o.role==='template-frame'&&o.shapeType!=='circle')n.classList.add('rv-full-card-band');
 {const tc=pcThemeCard(o,page,palettes);if(tc){n.classList.add('pc-theme-card');n.dataset.cardMode=tc.mode;n.style.setProperty('--rv-fill-bg',tc.fill);if(tc.radius!=null)n.style.borderRadius=tc.radius+'px';if(tc.border){n.style.borderStyle='solid';n.style.borderColor=tc.rule;n.style.borderWidth='1px';if(tc.mode==='border'){n.style.borderColor=tc.accent;n.style.borderWidth=tc.w+'px';}else if(tc.mode==='top'){n.style.borderTopColor=tc.accent;n.style.borderTopWidth=tc.w+'px';}else if(tc.mode==='left'){n.style.borderLeftColor=tc.accent;n.style.borderLeftWidth=tc.w+'px';}}}}
 if(o.kind==='shape'&&['pentagon','hexagon'].includes(o.shapeType)){
  n.style.border='0';
  const svg=document.createElementNS(NS,'svg');svg.classList.add('rv-polygon-outline');svg.setAttribute('viewBox','0 0 100 100');svg.setAttribute('preserveAspectRatio','none');svg.setAttribute('aria-hidden','true');
  const polygon=document.createElementNS(NS,'polygon');
  // v12.18.0: one geometry for fill (clip-path) and outline, inset by half the stroke so a thick border is never cut.
  const visibleStroke=s.stroke&&s.stroke!=='transparent',sw=visibleStroke?(s.borderWidth!=null?M.clamp(Number(s.borderWidth)||0,0,20):M.clamp(Number(s.strokeWidth)||2,1,12)):0,ins=sw/2+.75;
  const unit=o.shapeType==='pentagon'?[[50,0],[100,37.5],[80.5,100],[19.5,100],[0,37.5]]:[[24,0],[76,0],[100,50],[76,100],[24,100],[0,50]];
  const px=unit.map(([u,v])=>[(ins+u*(Math.max(1,o.w)-2*ins)/100)/Math.max(1,o.w)*100,(ins+v*(Math.max(1,o.h)-2*ins)/100)/Math.max(1,o.h)*100]);
  polygon.setAttribute('points',px.map(p=>p.map(v=>v.toFixed(3)).join(',')).join(' '));polygon.setAttribute('fill','none');
  n.style.setProperty('--rv-poly-clip','polygon('+px.map(([x,y])=>x.toFixed(3)+'% '+y.toFixed(3)+'%').join(',')+')');
  polygon.setAttribute('stroke',s.stroke&&s.stroke!=='transparent'?s.stroke:'transparent');polygon.setAttribute('stroke-width',String(sw||0));polygon.setAttribute('stroke-linejoin','round');polygon.setAttribute('vector-effect','non-scaling-stroke');
  svg.append(polygon);n.append(svg);
 }
 if(o.linkTo)n.dataset.linkTarget=o.linkTo;
 if(o.role==='template-frame'&&o.shapeType!=='circle'){n.append(topAccentSurface(o,o.w,7,'rv-card-top-band',true,parseFloat(n.style.borderWidth)||0));}const accentCard=topAccentCard(o,page);if(accentCard){n.classList.add('rv-curved-top-accent');n.dataset.accentCardId=accentCard.id;n.append(topAccentSurface(accentCard,o.w,o.h,'rv-card-top-accent'));} if(o.role==='template-frame'){const artwork=catalog?.find(t=>t.id===page.templateId)?.frames?.[o.frameIndex]?.artwork;if(artwork){const art=elt('div','rv-frame-art');art.innerHTML=artwork;n.append(art);}}
 const addPlaceholder=(label)=>{const hint=elt('div','rv-media-placeholder');const [icon,...rest]=String(label).split('\n');const ic=txt('span',icon,'pc-ph-icon');ic.dataset.icon=icon==='▶'?'play':icon==='♫'?'audio':'image';ic.setAttribute('aria-hidden','true');hint.append(ic,document.createTextNode('\n'),txt('span',rest.join(' '),'pc-ph-label'));n.append(hint)}; // v12.34 placeholder
 if(['text','shape'].includes(o.kind)){
  const content=elt('div','rv-text-content');if(o.role==='template-text'&&Number(s.fontSize||0)>=42)content.classList.add('rv-large-heading');if(o.textHtml)content.innerHTML=sanitizedRich(o.textHtml);else content.textContent=o.text||'';content.dataset.editableText='true';content.style.fontFamily=(n=>/,/.test(n)?n:'"'+n.replace(/"/g,'')+'", '+(/batang|myeongjo|garamond|georgia|serif|명조|바탕/i.test(n)&&!/sans/i.test(n)?'"Batang", "AppleMyungjo", "Noto Serif KR", serif':'"Malgun Gothic", "Apple SD Gothic Neo", "Noto Sans KR", sans-serif'))(s.fontFamily||'Malgun Gothic');content.style.fontSize=(s.fontSize||28)+'px';content.style.fontWeight=String(s.fontWeight||400);content.style.fontStyle=s.italic?'italic':'normal';content.style.textDecoration=s.underline?'underline':'none';content.style.textAlign=s.textAlign||'left';if(s.lineHeight)content.style.lineHeight=String(s.lineHeight);const contrast=autoTextContrast(o,page,palettes),effective=contrast.middle;let desired=s.textColor==='auto'||!s.textColor?contrast.color:(s.textColor||'#1C2C40');if(M.isHex(desired)&&M.isHex(effective)){const pc=bgObj(page,palettes);for(const key of ['accent','accent2'])if(M.isHex(pc[key])&&pc[key].toUpperCase()===desired.toUpperCase()){if(ratio(desired,effective)<3){desired=pcAccentInk(desired,effective,pc.ink)||desired;content.dataset.pcAccentInk='true';}else content.dataset.pcAccentOk='true';break;}}content.style.color=desired;if(content.classList.contains('rv-large-heading')&&M.isHex(desired))content.dataset.bgDark=ratio(desired,'#FFFFFF')<3?'true':'false';
  if((s.textColor==='auto'||!s.textColor)&&contrast.worst<4.5&&!s.textGradient){const dark=desired==='#FFFFFF';content.style.backgroundColor=dark?'rgba(5,9,13,.68)':'rgba(255,255,255,.72)';content.style.borderRadius='5px';content.style.textShadow=dark?'0 1px 2px #030507':'0 1px 2px #ffffff';content.dataset.contrastGuard='true';}content.dataset.contrastSamples=String(contrast.sampleCount);content.dataset.worstContrast=contrast.worst.toFixed(2);
  if(s.textGradient&&mode!=='thumb'){
   const grad=s.textGradient;
   content.style.backgroundImage=`linear-gradient(${grad.angle}deg,${grad.from},${grad.to})`;
   content.style.backgroundClip='text';content.style.webkitBackgroundClip='text';
   content.style.webkitTextFillColor='transparent';content.style.color='transparent';
  }else if(s.textGradient){content.style.color=mixColors(s.textGradient.from,s.textGradient.to,.5);}
  if(s.userTextColorOverride&&!s.textGradient){content.classList.add('rv-user-text-color');content.style.backgroundImage='none';content.style.webkitTextFillColor='currentColor';}if(o.role==='template-text'&&page.objects?.some(m=>m.role==='media-slot'&&m.id!==o.id&&o.x+o.w/2>=m.x&&o.x+o.w/2<=m.x+m.w&&o.y+o.h/2>=m.y&&o.y+o.h/2<=m.y+m.h)){content.classList.add('rv-over-media-text');}if(page.templateId===28&&o.role==='template-text'){const cx=o.x+o.w/2,cy=o.y+o.h/2;if(/^\d{1,2}$/.test(String(o.text||'').trim())){content.classList.remove('rv-over-media-text');content.classList.add('pc-pin-num');}else if(page.objects.some(f=>f.role==='template-frame'&&cx>=f.x&&cx<=f.x+f.w&&cy>=f.y&&cy<=f.y+f.h)){content.classList.remove('rv-over-media-text');content.classList.add('pc-on-card');}}if(o.role==='template-decor'&&String(o.text||'').trim()==='▶')n.classList.add('pc-play-decor-hidden');
  content.dataset.actualColor=desired;content.dataset.editColor=(o.style?.userTextColorOverride&&o.style.textColor!=='auto')||ratio(desired,effective)>=4.5?desired:contrastColor(effective);content.dataset.editBackground=effective;
  n.append(content);
 }else if(o.kind==='line'){
  const svg=document.createElementNS(NS,'svg');svg.classList.add('rv-line-svg');svg.setAttribute('viewBox',`0 0 ${o.w} ${o.h}`);svg.setAttribute('preserveAspectRatio','none');
  const line=document.createElementNS(NS,'line'),direction=o.lineDirection||'h';
  const pad=Math.min(8,o.w/4,o.h/4);
  const points=direction==='v'?[o.w/2,pad,o.w/2,o.h-pad]:direction==='d'?[pad,o.h-pad,o.w-pad,pad]:direction==='anti'?[pad,pad,o.w-pad,o.h-pad]:[pad,o.h/2,o.w-pad,o.h/2];
  ['x1','y1','x2','y2'].forEach((k,i)=>line.setAttribute(k,points[i]));line.setAttribute('stroke',pcThemeRail(o,page,palettes)||pcThemeSep(o,page,palettes)||(s.stroke&&s.stroke!=='transparent'?s.stroke:'#327CB4'));line.setAttribute('stroke-width',s.strokeWidth||5);line.setAttribute('stroke-linecap','round');svg.append(line);if(['end','start','both'].includes(o.lineArrow)){const sw=Number(s.strokeWidth)||5,L=Math.max(10,sw*2.6+5),Wd=L*.6,col=line.getAttribute('stroke');const head=(tip,from)=>{const dx=tip[0]-from[0],dy=tip[1]-from[1],len=Math.hypot(dx,dy)||1,ux=dx/len,uy=dy/len,bx=tip[0]-ux*L,by=tip[1]-uy*L;const poly=document.createElementNS(NS,'polygon');poly.setAttribute('points',[[tip[0],tip[1]],[bx-uy*Wd,by+ux*Wd],[bx+uy*Wd,by-ux*Wd]].map(p=>p.map(v=>v.toFixed(2)).join(',')).join(' '));poly.setAttribute('fill',col);poly.setAttribute('stroke',col);poly.setAttribute('stroke-width',String(Math.min(2,sw/2)));poly.setAttribute('stroke-linejoin','round');poly.setAttribute('class','pc-line-head');svg.append(poly);return [tip[0]-ux*L*.7,tip[1]-uy*L*.7];};const A=[points[0],points[1]],B=[points[2],points[3]];if(o.lineArrow!=='start'){const q=head(B,A);line.setAttribute('x2',q[0]);line.setAttribute('y2',q[1]);}if(o.lineArrow!=='end'){const q=head(A,B);line.setAttribute('x1',q[0]);line.setAttribute('y1',q[1]);}svg.style.overflow='visible';svg.dataset.lineArrow=o.lineArrow;}n.append(svg);
 }else if(o.kind==='image'){
  if(mediaSrc){const img=elt('img');img.src=mediaSrc;img.draggable=false;img.loading=mode==='thumb'?'lazy':'eager';img.style.objectFit=o.media.fit||'cover';n.append(img)}else addPlaceholder('▧\n이미지 / 사진 넣기');
 }else if(o.kind==='video'){
  if(mediaSrc&&mode==='present'){
    const video=elt('video');video.src=mediaSrc;video.controls=true;video.preload=o.media.autoplay?'metadata':'none';video.playsInline=true;video.muted=!!o.media.muted;video.loop=!!o.media.loop;video.autoplay=false;video.style.objectFit=o.media.fit||'cover';configurePlayback(video,o.media,true);
    // Delay any autoplay until renderPresentation has applied the user's sound
    // preference. Otherwise a source's default muted=true may win on navigation.
    if(o.media.autoplay){video.autoplay=false;video.dataset.rvAutoplayWanted='1';}
    n.append(video);
  }else if(mediaSrc){
    if(mediaPoster){const picture=elt('img','rv-video-poster');picture.src=mediaPoster;picture.alt='영상 미리보기';picture.style.objectFit=o.media.fit||'cover';n.append(picture);}
    else if(mode==='thumb'){addPlaceholder('▶\n영상 미리보기');}
    else{const v=elt('video');v.src=mediaSrc;v.muted=true;v.playsInline=true;v.preload='none';v.controls=false;v.poster='';v.style.objectFit=o.media.fit||'cover';n.append(v);}
    const label=elt('div','rv-video-cover-label');label.append(txt('span',o.media.name||'영상','rv-video-name'),txt('strong','▶'));n.append(label);
  }else addPlaceholder('▶\n영상을 넣어보세요');
 }else if(o.kind==='audio'){
  if(mediaSrc&&mode==='present'){const audio=elt('audio');audio.src=mediaSrc;audio.controls=true;audio.muted=!!o.media.muted;audio.autoplay=!!o.media.autoplay;configurePlayback(audio,o.media,false);n.append(audio)}else addPlaceholder('♫\n배경 음악');
 }else if(o.kind==='chart'){
  const chart=elt('div','rv-chart-surface');
  const hasFill=s.gradient||s.fill&&s.fill!=='transparent';
  if(!hasFill)n.style.setProperty('--rv-fill-bg','#FFFFFF');
  const under=effectiveBackdrop({...o,style:{...s,fill:'transparent',gradient:null}},page,palettes),back=s.gradient?mixColors(s.gradient.from,s.gradient.to,.5):s.fill&&s.fill!=='transparent'?s.fill:'#FFFFFF';
  const alpha=1-M.clamp(Number(s.bgTransparency)||0,0,100)/100,bg=mixColors(under,back,alpha),ink=contrastColor(bg);
  const gradientRisk=s.gradient&&Math.min(ratio(ink,s.gradient.from),ratio(ink,s.gradient.to))<4.5;
  chart.innerHTML=plotChart(o.chart,mode==='thumb',{width:Math.max(240,o.w-24),height:Math.max(180,o.h-24),ink,grid:mixColors(bg,ink,.35),halo:ink==='#FFFFFF'?'#05090D':'#FFFFFF',fontFamily:s.fontFamily});
  if(gradientRisk)chart.querySelectorAll('text').forEach(t=>{t.setAttribute('paint-order','stroke');t.setAttribute('stroke',ink==='#FFFFFF'?'#05090D':'#FFFFFF');t.setAttribute('stroke-width','4');t.setAttribute('stroke-linejoin','round');});
  n.append(chart);
 }else if(o.kind==='flow'){
  n.append(flowDOM(o,page,palettes,mode));
 }else if(o.kind==='table'){
  const table=tableDOM(o.table,mode==='thumb',mode==='editor');table.style.clipPath='inset(0 round '+(s.radius||0)+'px)';n.append(table);
  if(mode==='editor'){
   const grid=elt('div','rv-table-grips'),rows=o.table?.rowHeights||[],cols=o.table?.colWidths||[];
   let x=0;for(let i=0;i<cols.length-1;i++){x+=cols[i];const g=elt('div','rv-table-col-grip');g.dataset.tableColResize=i;g.style.left=x+'%';g.title='좌우로 드래그하여 열 너비 변경';grid.append(g);}
   let y=0;for(let i=0;i<rows.length-1;i++){y+=rows[i];const g=elt('div','rv-table-row-grip');g.dataset.tableRowResize=i;g.style.top=y+'%';g.title='상하로 드래그하여 행 높이 변경';grid.append(g);}
   n.append(grid);
  }
 }
 if(mode==='editor'){
   const marker=elt('div','rv-selection-outline');marker.setAttribute('aria-hidden','true');n.append(marker);
 }
 return n;
}
let flowRenderSerial=0;
function flowDOM(o,page,palettes,mode){
 const F=(typeof window!=='undefined'?window:globalThis).RFlowCore;const wrap=elt('div','rv-flow-surface');if(!F){wrap.textContent='업무 흐름도';return wrap;}
 const f=F.normalize(o.flow),s=o.style||{},family=s.fontFamily||'Noto Sans KR';
 const L=F.layout(f,{measure:(t,size)=>M.measureText(t,size,family,600)});
 const colors=bgObj(page,palettes);const resolve=v=>resolveToken(v,colors)||v;
 const scale=Math.max(.05,Math.min((o.w-8)/L.width,(o.h-8)/L.height,1.6)),ox=(o.w-L.width*scale)/2,oy=(o.h-L.height*scale)/2;
 const canvas=elt('div','rv-flow-canvas');canvas.style.width=L.width+'px';canvas.style.height=L.height+'px';canvas.style.transform=`translate(${ox}px,${oy}px) scale(${scale})`;
 canvas.style.fontFamily=family;canvas.dataset.flowScale=String(scale);canvas.dataset.flowOx=String(ox);canvas.dataset.flowOy=String(oy);
 const line=f.lineColor||colors.muted||'#4B5B6B',lw=f.lineWidth||2.5,uid='rv-flow-'+String(o.id).replace(/[^\w-]/g,'')+'-'+mode+'-'+(++flowRenderSerial);
 const fillFor=nd=>nd.fill||(nd.type==='decision'?(f.colors.decision||colors.tint):nd.type==='process'?(f.colors.process||colors.paper):(f.colors.terminal||colors.accent));
 const strokeFor=nd=>nd.type==='decision'?colors.accent2||colors.accent:nd.type==='process'?colors.accent:'transparent';
 let svg=`<svg xmlns="${NS}" class="rv-flow-svg" width="${L.width}" height="${L.height}" viewBox="0 0 ${L.width} ${L.height}" aria-hidden="true"><defs><marker id="${uid}" markerUnits="userSpaceOnUse" markerWidth="14" markerHeight="14" viewBox="0 0 12 12" refX="11" refY="6" orient="auto"><path d="M1,1.5 L11,6 L1,10.5 z" fill="${esc(line)}"/></marker></defs>`;
 for(const e of L.edges){svg+=`<polyline data-flow-edge="${esc(e.id)}" points="${e.points.map(p=>p.map(v=>v.toFixed(1)).join(',')).join(' ')}" fill="none" stroke="${esc(line)}" stroke-width="${lw}" stroke-linejoin="round" stroke-linecap="round"${f.arrow?` marker-end="url(#${uid})"`:''}/>`;}
 for(const nd of L.nodes){const fill=esc(resolve(fillFor(nd))),stroke=esc(resolve(strokeFor(nd)));
  if(nd.type==='decision')svg+=`<polygon data-flow-shape="${esc(nd.id)}" points="${nd.cx},${nd.y} ${nd.x+nd.w},${nd.cy} ${nd.cx},${nd.y+nd.h} ${nd.x},${nd.cy}" fill="${fill}" stroke="${stroke}" stroke-width="2.5" stroke-linejoin="round"/>`;
  else if(nd.type==='process')svg+=`<rect data-flow-shape="${esc(nd.id)}" x="${nd.x}" y="${nd.y}" width="${nd.w}" height="${nd.h}" rx="10" fill="${fill}" stroke="${stroke}" stroke-width="2"/>`;
  else svg+=`<rect data-flow-shape="${esc(nd.id)}" x="${nd.x}" y="${nd.y}" width="${nd.w}" height="${nd.h}" rx="${nd.h/2}" fill="${fill}"/>`;}
 for(const e of L.edges)if(e.labelPos){const yes=e.label==='yes';svg+=`<text class="rv-flow-edge-label" x="${e.labelPos.x}" y="${e.labelPos.y}" text-anchor="${e.labelPos.anchor}" font-size="${Math.round(L.fontSize*.82)}" font-weight="800" fill="${esc(yes?(pcAccentInk(colors.accent,colors.paper,colors.ink)||colors.accent):(pcAccentInk(colors.accent2||colors.ink,colors.paper,colors.ink)||colors.accent2||colors.ink))}" stroke="${esc(colors.paper)}" stroke-width="5" paint-order="stroke" stroke-linejoin="round">${esc(e.text)}</text>`;}
 svg+='</svg>';canvas.innerHTML=svg;
 for(const nd of L.nodes){const label=elt('div','rv-flow-node rv-flow-'+nd.type);label.dataset.flowNode=nd.id;label.dataset.flowType=nd.type;
  Object.assign(label.style,{left:nd.x+'px',top:nd.y+'px',width:nd.w+'px',height:nd.h+'px',fontSize:L.fontSize+'px',lineHeight:nd.lh+'px'});
  const bg=resolve(fillFor(nd));const own=nd.color||f.nodes?.find(x=>x.id===nd.id)?.color;label.style.color=M.isHex(own)?own:M.isHex(f.textColor)?f.textColor:M.isHex(bg)?contrastColor(bg):(nd.type==='process'?colors.ink:colors.onaccent);/*pc-v12510 글씨색*/
  const textNode=elt('span','rv-flow-text');textNode.textContent=nd.text;if(nd.type==='decision')textNode.style.maxWidth=Math.round(nd.w*.64)+'px';label.append(textNode);canvas.append(label);}
 wrap.append(canvas);wrap.dataset.flowNodes=String(L.nodes.length);wrap.dataset.flowEdges=String(L.edges.length);return wrap;
}
let cycleRenderSerial=0;
function renderPage(page,catalog,palettes,mode='editor'){
 const stage=elt('div','rv-stage');stage.dataset.pageId=page.id;stage.dataset.mode=mode;stage.dataset.templateId=String(page.templateId);const template=catalog.find(t=>t.id===page.templateId);
 const colors=styleStage(stage,page,palettes);stage.dataset.themeId=page.themeId;if(page.hideDecor)stage.classList.add('pc-nodecor');
 if(template){const bg=elt('div','rv-template-background');bg.innerHTML=template.background;
 // Decorative glyphs/arrowheads are real editable objects. Remove their
 // original SVG copy even after an object was deliberately deleted.
 const svgDecor=bg.querySelector('svg');
 if(svgDecor){
  if(page.templateId===17)svgDecor.querySelectorAll('path,circle,ellipse').forEach(el=>el.remove());
  if(page.templateId===5)svgDecor.querySelectorAll('g.sample-hotspot path,g.sample-hotspot line').forEach(el=>el.remove());
  if(page.templateId===6){svgDecor.querySelectorAll('g.sample-hotspot circle').forEach(el=>el.remove());svgDecor.querySelectorAll('line').forEach(el=>{if(el.getAttribute('x1')==='445'&&el.getAttribute('x2')==='445')el.remove();});}
  if([13,19,20,22,23,25].includes(page.templateId))svgDecor.querySelectorAll('path').forEach(el=>el.remove());
 // v12.28: '양식 장식선 숨기기' = lines + thin bars (≤10px). Panels, shades, circles and bullets stay.
  if(page.hideDecor){let n=0;svgDecor.querySelectorAll('line,polyline,rect').forEach(el=>{if(el.tagName!=='rect'){el.remove();n++;return;}const w=parseFloat(el.getAttribute('width')),hh=parseFloat(el.getAttribute('height'));if(Number.isFinite(w)&&Number.isFinite(hh)&&Math.min(w,hh)<=10){el.remove();n++;}});stage.dataset.decorHidden=String(n);}
 }
 if(page.templateId===16){const svg=bg.querySelector('svg');if(svg){
  svg.querySelectorAll('circle').forEach(c=>c.remove());svg.querySelectorAll('line').forEach(l=>{if(l.getAttribute('x1')==='490'&&l.getAttribute('x2')==='490')l.remove();});
  const steps=page.objects.filter(o=>o.role==='timeline-step'),columns=[...new Set(steps.map(o=>o.layoutColumn||0))];
  for(const col of columns){const group=steps.filter(o=>(o.layoutColumn||0)===col),first=group[0],last=group.at(-1),line=document.createElementNS(NS,'line');line.setAttribute('x1',first.x-32);line.setAttribute('x2',first.x-32);line.setAttribute('y1',first.y+first.h/2);line.setAttribute('y2',last.y+last.h/2);line.setAttribute('stroke','var(--accent)');line.setAttribute('stroke-width','2');svg.append(line);}
  steps.forEach(o=>{const c=document.createElementNS(NS,'circle');c.setAttribute('cx',o.x-32);c.setAttribute('cy',o.y+o.h/2);c.setAttribute('r','8');c.setAttribute('fill','var(--accent)');svg.append(c);});
 }} if((page.templateId===20||page.templateId===3)&&(page.pageBgColor||page.gradient?.enabled)){const back=bg.querySelector('rect[width="1120"][height="790"]');if(back)back.setAttribute('fill',page.gradient?.enabled?'none':page.pageBgColor); }else if(page.templateId===20){const back=bg.querySelector('rect[width="1120"][height="790"]');if(back)back.setAttribute('fill','#00764F');}if(page.mirrored)bg.style.transform='scaleX(-1)';bg.setAttribute('aria-hidden','true');bg.style.pointerEvents='none';if(page.pageBackgroundManual&&page.pageBgColor){
   for(const rect of bg.querySelectorAll('rect')){
    const width=Number(rect.getAttribute('width')),height=Number(rect.getAttribute('height'));
    if(width>=1100&&height>=780){rect.setAttribute('fill',page.pageBgColor);rect.removeAttribute('fill-opacity');}
   }
  }
  stage.append(bg);
  if(page.templateId===28){const src=bg.querySelector('svg');if(src){const ov=elt('div','rv-template-overlay');ov.setAttribute('aria-hidden','true');const sv=src.cloneNode(true);sv.querySelectorAll('line').forEach(l=>{if(l.getAttribute('y1')===l.getAttribute('y2'))l.remove();});ov.append(sv);stage.append(ov);src.querySelectorAll('circle,line[stroke="#ffffffd9"],rect[fill^="url("]').forEach(e=>e.remove());}} // v12.37 annotation layer above the image
 }else{const bg=elt('div','rv-blank-background');stage.append(bg)}
 if(page.templateId===17&&page.cycle){
  const net=document.createElementNS(NS,'svg');net.classList.add('rv-cycle-network');net.setAttribute('viewBox','0 0 1120 790');net.setAttribute('aria-label','순환 항목을 연결하는 곡선');
  const items=page.objects.filter(o=>o.role==='cycle-step');const arrowId='rv-cycle-arrow-'+String(page.id).replace(/[^a-zA-Z0-9_-]/g,'')+'-'+mode+'-'+(++cycleRenderSerial);
  const n=items.length,ecx=560,ecy=482,erx=320,ery=n>=7?174:164;
  const onEllipse=n>=3&&items.every(o=>Math.abs(((o.x+o.w/2-ecx)/erx)**2+((o.y+o.h/2-ecy)/ery)**2-1)<.04);
  if(onEllipse){
   const ang=o=>Math.atan2((o.y+o.h/2-ecy)/ery,(o.x+o.w/2-ecx)/erx),pt=t=>[ecx+erx*Math.cos(t),ecy+ery*Math.sin(t)];
   const outside=(o,t,gap)=>Math.hypot(pt(t)[0]-(o.x+o.w/2),pt(t)[1]-(o.y+o.h/2))>o.w/2+gap;
   items.forEach((a,i)=>{const b=items[(i+1)%n];let t0=ang(a),t1=ang(b);while(t1<=t0)t1+=Math.PI*2;
    let s=t0;while(s<t1&&!outside(a,s,7))s+=.004;let e=t1;while(e>s&&!outside(b,e,15))e-=.004;if(e-s<.02)return;
    const pts=[];for(let k=0;k<=28;k++)pts.push(pt(s+(e-s)*k/28).map(v=>v.toFixed(1)).join(' '));
    const path=document.createElementNS(NS,'path');path.setAttribute('d','M'+pts.join(' L'));path.setAttribute('stroke',page.cycle.color||'#287255');path.setAttribute('stroke-width','4');path.setAttribute('stroke-linecap','round');path.setAttribute('stroke-linejoin','round');path.setAttribute('fill','none');path.setAttribute('marker-end','url(#'+arrowId+')');path.dataset.cycleArc='ellipse';net.append(path);
   });
  }
  if(!onEllipse)items.forEach((a,i)=>{const b=items[(i+1)%items.length];if(!b)return;
   const ax=a.x+a.w/2,ay=a.y+a.h/2,bx=b.x+b.w/2,by=b.y+b.h/2;
   const dx=bx-ax,dy=by-ay,len=Math.hypot(dx,dy)||1,ux=dx/len,uy=dy/len;
   const edge=(o)=>1/Math.sqrt((ux/(o.w/2))**2+(uy/(o.h/2))**2);const ra=edge(a)+8,rb=edge(b)+17;const x1=ax+ux*ra,y1=ay+uy*ra,x2=bx-ux*rb,y2=by-uy*rb;
   const mx=(x1+x2)/2,my=(y1+y2)/2,bend=items.length===2?55:0,cx=mx+(mx-560)*.13-uy*bend,cy=my+(my-482)*.13+ux*bend;
   const path=document.createElementNS(NS,'path');path.setAttribute('d',`M${x1} ${y1} Q${cx} ${cy} ${x2} ${y2}`);
   path.setAttribute('stroke',page.cycle.color||'#287255');path.setAttribute('stroke-width','4');path.setAttribute('stroke-linecap','round');path.setAttribute('fill','none');path.setAttribute('marker-end','url(#'+arrowId+')');net.append(path);
  });
  const defs=document.createElementNS(NS,'defs');defs.innerHTML=`<marker id="${arrowId}" markerUnits="userSpaceOnUse" markerWidth="12" markerHeight="12" viewBox="0 0 12 12" refX="11" refY="6" orient="auto"><path d="M1,1 L11,6 L1,11 z" fill="${page.cycle.color||'#287255'}"/></marker>`;net.prepend(defs);
  stage.append(net);
 }
 for(const o of [...page.objects].sort((a,b)=>a.z-b.z))stage.append(visualObject(o,page,palettes,mode,catalog));
 return stage;
}
return {chartNumberFormat,niceScale,flowDOM,roundedTopAccent,topAccentCard,topAccentSurface,renderPage,visualObject,applyEraseMask,styleStage,paletteFor,bgObj,contrastColor,ratio,effectiveBackdrop,plotChart,esc};
});
