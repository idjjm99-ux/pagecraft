"""PageCraft v12.61.0 — 글자 편집 서식 바로잡기
기준: v12.60.0 Lite.
 1) 여러 줄·글머리에 걸쳐 고른 글자 서식(굵게·밑줄·글씨색·크기·그라데이션)
    전: 고른 범위를 span 하나로 통째 감쌈 → 줄(div)·목록 항목(li)이 span 안으로 들어가 구조 깨짐,
        그라데이션은 줄 안 글자가 사라지고(투명 칠만 남음) 빈 글머리 줄이 생김
    고침: 줄(블록)마다 따로 감쌈. 같은 줄 안은 한 덩어리(그라데이션이 이어짐)
 2) 굵게·밑줄 다시 누르면 풀림(전: 같은 span이 겹겹이 쌓이기만 함). 고른 글자가 모두 굵으면/밑줄이면 끔
 3) '자동' 색을 고른 글자에만(전: 글상자 안 모든 부분 색을 지움)
 4) 그라데이션 준 글자에 글씨색을 주면 색이 보임(전: 투명 칠이 남아 안 보임)
    · 고른 글자 그라데이션 → 그 부분 그라데이션을 떼고 색
    · 글상자 전체 그라데이션 + 일부 글씨색 → 그 글자 칠을 색으로(.rv-text-content 안 색 span)
 5) 같은 서식을 넓게 다시 주면 안쪽 옛 서식(같은 종류)을 걷어냄 → 두 번째 변경이 실제로 보임
 6) 들여쓰기(글머리 밖): 저장하면 사라지던 것 → 거르개 두 곳이 BLOCKQUOTE를 정해진 여백(40px)으로 남김
Usage: python3 -I patch/patch_v12610.py <PageCraft_v12.60.0_Lite.html> <out.html>"""
import sys
src, out = sys.argv[1], sys.argv[2]
html = open(src, encoding='utf-8').read()
def R(old, new, n=1):
    global html
    c = html.count(old); assert c == n, f'expected {n} got {c}: {old[:80]!r}'
    html = html.replace(old, new)
assert "BUILD_VERSION='PageCraft v12.60.0 · 그라데이션 바로잡기'" in html, 'needs v12.60.0'
assert 'pc-v12610' not in html, 'already patched'

# ── 공용: 고른 범위를 줄(블록)별 덩어리로 감싸기 · 바깥 서식에서 그 덩어리만 떼어내기 ──
HELP = r"""/*pc-v12610 고른 글자 서식 공용. 줄(블록)마다 따로 감쌈 → div·li가 span 안에 안 들어감. 같은 줄 안은 한 덩어리*/
const PC_BLK=new Set(['DIV','P','LI','UL','OL','BLOCKQUOTE']),PC_GR=['background-image','-webkit-background-clip','background-clip','-webkit-text-fill-color'];
function pcBlockOf(n,c){let a=n.parentElement;while(a&&a!==c&&!PC_BLK.has(a.tagName))a=a.parentElement;return a||c;}
function pcWrapSel(c,r,mk){ // 반환: 감싼 span 목록(줄마다 1개, 줄 안에 블록이 끼면 글자 조각마다)
 const root=r.commonAncestorContainer.nodeType===3?r.commonAncestorContainer.parentNode:r.commonAncestorContainer,w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT),ts=[];let n;
 while((n=w.nextNode()))if(n.nodeValue&&r.intersectsNode(n)&&c.contains(n)&&!(!n.nodeValue.trim()&&/^(UL|OL)$/.test(n.parentNode.nodeName)))ts.push(n);
 const cut=[];for(let t of ts){const a=t===r.startContainer?r.startOffset:0,z=t===r.endContainer?r.endOffset:t.nodeValue.length;if(z<=a)continue;if(z<t.nodeValue.length)t.splitText(z);if(a>0)t=t.splitText(a);cut.push(t);}
 const groups=[];for(const t of cut){const b=pcBlockOf(t,c),g=groups[groups.length-1];if(g&&g.b===b)g.t.push(t);else groups.push({b,t:[t]});}
 const out=[];for(const g of groups){const q=document.createRange();q.setStartBefore(g.t[0]);q.setEndAfter(g.t[g.t.length-1]);
  if(q.cloneContents().querySelector?.('div,p,li,ul,ol,blockquote')){for(const t of g.t){const s=mk();t.before(s);s.append(t);out.push(s);}continue;}
  const s=mk();s.append(q.extractContents());q.insertNode(s);out.push(s);}
 return out;}
function pcPicked(c,r){ // 실제로 고른 글자가 있는 글자 마디만(범위 끝에 닿기만 한 마디 제외) → 켜짐·꺼짐 판정용
 const o=[],tw=document.createTreeWalker(c,NodeFilter.SHOW_TEXT);let n;while((n=tw.nextNode())){if(!r.intersectsNode(n))continue;const a=n===r.startContainer?r.startOffset:0,z=n===r.endContainer?r.endOffset:n.nodeValue.length;if(n.nodeValue.slice(a,z).trim())o.push(n);}return o;}
function pcLift(seg,A,props,unwrap){ // A(바깥 span·b·u 등)를 seg 앞·뒤로 나눠 seg 부분만 props를 뗌
 const r1=document.createRange();r1.setStart(A,0);r1.setEndBefore(seg);const f1=r1.extractContents();if(f1.textContent!==''||f1.querySelector?.('br')){const A1=A.cloneNode(false);A1.append(f1);A.before(A1);}
 const r2=document.createRange();r2.setStartAfter(seg);r2.setEnd(A,A.childNodes.length);const f2=r2.extractContents();if(f2.textContent!==''||f2.querySelector?.('br')){const A2=A.cloneNode(false);A2.append(f2);A.after(A2);}
 for(const k of props)A.style.removeProperty(k);if(unwrap||(A.tagName==='SPAN'&&!A.getAttribute('style')))A.replaceWith(...A.childNodes);}
function pcLiftUp(c,seg,test,props,tags=[]){let A=seg.parentElement;while(A&&A!==c&&c.contains(A)){const nx=A.parentElement;if(tags.includes(A.tagName))pcLift(seg,A,props,true);else if(A.tagName==='SPAN'&&test(A))pcLift(seg,A,props,false);A=nx;}}
function pcClearIn(seg,test,props,tags=[]){ // 덩어리 안쪽 같은 종류 옛 서식 걷어냄(넓게 다시 줄 때 두 번째 변경이 보이게)
 for(const e of [...seg.querySelectorAll('*')]){if(tags.includes(e.tagName)){e.replaceWith(...e.childNodes);continue;}if(e.tagName==='SPAN'&&test(e)){for(const k of props)e.style.removeProperty(k);if(!e.getAttribute('style'))e.replaceWith(...e.childNodes);}}}
function pcSelSegs(c,segs,sel){const live=segs.filter(s=>s.isConnected);if(!live.length)return;const n=document.createRange();n.setStartBefore(live[0]);n.setEndAfter(live[live.length-1]);
 for(const s of live)if(s.tagName==='SPAN'&&!s.getAttribute('style')){const f=s.firstChild,l=s.lastChild;s.replaceWith(...s.childNodes);if(s===live[0]&&f)n.setStartBefore(f);if(s===live[live.length-1]&&l)n.setEndAfter(l);}
 sel?.removeAllRanges();sel?.addRange(n);st.selectionRange=n.cloneRange();c.focus({preventScroll:true});}
function pcFmtSeg(c,r,key,value,sel){ /*굵게·밑줄은 켜고 끔, '자동' 색은 고른 글자만, 글씨색은 그 부분 그라데이션을 뗌*/
 const span=()=>document.createElement('span');
 let segs;
 if(key==='bold'){const w=e=>parseInt(getComputedStyle(e).fontWeight)||400;
  const probe=pcPicked(c,r),on=!probe.length||!probe.every(t=>w(t.parentElement)>=600);
  segs=pcWrapSel(c,r,span);segs.forEach(s=>{pcClearIn(s,e=>!!e.style.fontWeight,['font-weight'],['B','STRONG']);pcLiftUp(c,s,A=>!!A.style.fontWeight,['font-weight'],['B','STRONG']);
   const b=w(s.parentElement);if(on&&b<600)s.style.fontWeight='700';else if(!on&&b>=600)s.style.fontWeight='400';});}
 else if(key==='underline'){const ul=t=>{let a=t.parentElement;while(a&&a!==c.parentElement){if(/underline/.test(getComputedStyle(a).textDecorationLine))return true;a=a.parentElement;}return false;};
  const probe=pcPicked(c,r),on=!probe.length||!probe.every(ul);
  segs=pcWrapSel(c,r,span);segs.forEach(s=>{pcClearIn(s,e=>/underline/.test(e.style.textDecoration),['text-decoration'],['U']);pcLiftUp(c,s,A=>/underline/.test(A.style.textDecoration),['text-decoration'],['U']);if(on)s.style.textDecoration='underline';});}
 else if(key==='color'&&value==='auto'){segs=pcWrapSel(c,r,span);segs.forEach(s=>{pcClearIn(s,e=>!!e.style.color,['color']);pcLiftUp(c,s,A=>!!A.style.color,['color']);});}
 else {const css=key==='fontSize'?(M.clamp(Number(value),10,128)+'px'):value,prop={fontSize:'font-size',fontFamily:'font-family',color:'color'}[key]||key;
  segs=pcWrapSel(c,r,()=>{const s=span();s.style[key]=css;return s;});
  segs.forEach(s=>{pcClearIn(s,e=>!!e.style.getPropertyValue(prop),[prop]);if(key==='color'){pcClearIn(s,e=>!!e.style.backgroundImage,PC_GR);pcLiftUp(c,s,A=>!!A.style.backgroundImage,PC_GR);}});}
 pcSelSegs(c,segs,sel);}
"""
R("function formatText(key,value){", HELP + "function formatText(key,value){")
R("""if(editable&&$content){const sel=window.getSelection(),range=st.selectionRange?.cloneRange()||sel?.rangeCount&&sel.getRangeAt(0).cloneRange();if(value!=='auto'&&range&&!range.collapsed&&$content.contains(range.commonAncestorContainer)){
  const span=document.createElement('span');if(key==='bold')span.style.fontWeight='700';else if(key==='underline')span.style.textDecoration='underline';else span.style[key]=key==='fontSize'?(M.clamp(Number(value),10,128)+'px'):value;
  try{range.surroundContents(span)}catch(e){const nodes=range.extractContents();span.append(nodes);range.insertNode(span)}
  const next=document.createRange();next.selectNodeContents(span);sel?.removeAllRanges();sel?.addRange(next);st.selectionRange=next.cloneRange();$content.focus({preventScroll:true});return;
 }}""",
"""if(editable&&$content){const sel=window.getSelection(),range=st.selectionRange?.cloneRange()||sel?.rangeCount&&sel.getRangeAt(0).cloneRange();if(range&&!range.collapsed&&$content.contains(range.commonAncestorContainer)){
  pcFmtSeg($content,range,key,value,sel);return; /*pc-v12610 줄마다 감쌈·켜고 끔·자동은 고른 글자만*/
 }}""")

# ── '자동' 색도 고른 글자가 있으면 그 글자만(전: 자동이면 범위 무시 → 상자 전체 부분색 지움) ──
R("if(range&&color!=='auto'&&pcTcEditNode(o)){const s=getSelection();s.removeAllRanges();s.addRange(range);st.selectionRange=range.cloneRange();formatText('color',color);status('고른 글자의 색을 바꿨습니다.');return;}",
  "if(range&&pcTcEditNode(o)){const s=getSelection();s.removeAllRanges();s.addRange(range);st.selectionRange=range.cloneRange();formatText('color',color);status(color==='auto'?'고른 글자 색: 자동(배경에 맞춤)':'고른 글자의 색을 바꿨습니다.');return;}")

# ── 고른 글자 그라데이션(v12.60 pcGradSel) → 같은 공용 감싸기로 ──
i = html.index("function pcGradSel(o,g,clear){"); j = html.index("function pcGradPage(){", i)
html = html[:i] + r"""function pcGradSel(o,g,clear){ /*pc-v12610 줄마다 감쌈(여러 줄·글머리도 글자 안 사라짐), 해제는 고른 글자만 떼어냄*/
 const x=pcGradRange(o);if(!x)return false;const {c,r}=x,sel=getSelection();
 const has=e=>e.tagName==='SPAN'&&!!e.style.backgroundImage;let had=false;
 {const tw=document.createTreeWalker(c,NodeFilter.SHOW_TEXT);let n;while((n=tw.nextNode()))if(r.intersectsNode(n)){let a=n.parentElement;while(a&&a!==c){if(has(a))had=true;a=a.parentElement;}}}
 const segs=pcWrapSel(c,r,()=>{const s=document.createElement('span');if(!clear){s.style.backgroundImage=`linear-gradient(${g.angle}deg,${g.from},${g.to})`;s.style.setProperty('-webkit-background-clip','text');s.style.setProperty('background-clip','text');s.style.setProperty('-webkit-text-fill-color','transparent');}return s;});
 segs.forEach(s=>{pcClearIn(s,has,PC_GR);pcLiftUp(c,s,has,PC_GR);});
 pcSelSegs(c,segs,sel);
 status(clear?(had?'그라데이션 해제 · 고른 글자':'고른 글자에 그라데이션 없음'):'그라데이션 적용 · 고른 글자');return true;}
""" + html[j:]

# ── 거르개 두 곳: BLOCKQUOTE(들여쓰기) 남김, 여백은 정해진 값 ──
R("const allow=new Set(['SPAN','B','STRONG','I','EM','U','BR','DIV','P','UL','OL','LI']);",
  "const allow=new Set(['SPAN','B','STRONG','I','EM','U','BR','DIV','P','UL','OL','LI','BLOCKQUOTE']);")
R("const allowed=new Set(['B','STRONG','I','EM','U','SPAN','BR','DIV','P','UL','OL','LI']);",
  "const allowed=new Set(['B','STRONG','I','EM','U','SPAN','BR','DIV','P','UL','OL','LI','BLOCKQUOTE']);")
R("const tag=node.tagName.toLowerCase();return '<'+tag",
  "if(node.tagName==='BLOCKQUOTE')styles.push('margin:0 0 0 40px;border:none;padding:0'); /*pc-v12610 들여쓰기 보존*/const tag=node.tagName.toLowerCase();return '<'+tag")
R("const tag=node.tagName.toLowerCase();return `<${tag}",
  "if(node.tagName==='BLOCKQUOTE')styles.push('margin:0 0 0 40px;border:none;padding:0');const tag=node.tagName.toLowerCase();return `<${tag}")

# ── CSS: 글상자 전체 그라데이션 위 일부 글씨색도 보이게(큰 제목만 되던 규칙을 글상자 전체로) ──
R('.rv-large-heading span[style*="color"]{-webkit-text-fill-color:currentColor}',
  '.rv-text-content span[style*="color"]{-webkit-text-fill-color:currentColor}')

# ── 버전 문자열 ──
R("const BUILD_VERSION='PageCraft v12.60.0 · 그라데이션 바로잡기';", "const BUILD_VERSION='PageCraft v12.61.0 · 글자 편집 서식 바로잡기';")
R('Jungmin Jo · PageCraft v12.60.0</span>', 'Jungmin Jo · PageCraft v12.61.0</span>')
open(out, 'w', encoding='utf-8').write(html); print('patched', out, len(html))
