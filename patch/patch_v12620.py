"""PageCraft v12.62.0 — 색 → 그라데이션 순서 회귀 고침
기준: v12.61.0 Lite.
 v12.61 회귀: 글씨색 span 칠 규칙을 글상자 전체(.rv-text-content)로 넓혀서
   · 일부 글자 색 → 넓게 그라데이션: 색 준 글자가 그라데이션 안 되고 색으로 남음
   · 일부 글자 색 → 글상자 전체 그라데이션: 같음
   · 옛 문서(부분 색 + 전체 그라데이션): v12.60과 모양이 달라짐(색이 비쳐 보임)
 고침
   1) 규칙은 원래대로(큰 제목만) → 옛 문서 모양 v12.60 그대로
   2) 새로 칠하는 고른 글자 색 span에만 칠(-webkit-text-fill-color:currentcolor)을 직접 넣음
      → 그라데이션 위에 나중에 준 색은 보임(v12.61 고침 유지). 거르개 두 곳이 이 값(currentcolor)만 남김
   3) 고른 글자 그라데이션: 안쪽 옛 색·칠을 걷어냄 → 먼저 준 색 위에도 그라데이션
   4) 글상자 전체 글자 그라데이션: 저장된 부분 칠(currentcolor)만 걷어냄(색 값은 남김 → 그라데이션 해제하면 다시 보임, v12.60과 같음)
   5) '자동' 색: 색과 함께 칠도 걷어냄
   6) 같은 곳에 서식을 반복하면 빈 span·조각이 쌓여 저장 내용이 불어나던 것 → 빈 span 지우고 같은 서식 합침
   8) 편집 중 그라데이션 창을 X로 닫으면 글상자 포커스가 안 돌아와 바로 친 글자가 사라짐 → 되돌림
   7) (v12.59부터) 고른 글자 글꼴이 저장하면 사라짐(띄어쓰기 있는 글꼴 이름의 따옴표가 속성을 깸) → 작은따옴표로
Usage: python3 -I patch/patch_v12620.py <PageCraft_v12.61.0_Lite.html> <out.html>"""
import sys
src, out = sys.argv[1], sys.argv[2]
html = open(src, encoding='utf-8').read()
def R(old, new, n=1):
    global html
    c = html.count(old); assert c == n, f'expected {n} got {c}: {old[:80]!r}'
    html = html.replace(old, new)
assert "BUILD_VERSION='PageCraft v12.61.0 · 글자 편집 서식 바로잡기'" in html, 'needs v12.61.0'
assert 'pc-v12620' not in html, 'already patched'
FC = "'-webkit-text-fill-color'"

# 1) CSS 원래대로(큰 제목만)
R('.rv-text-content span[style*="color"]{-webkit-text-fill-color:currentColor}',
  '.rv-large-heading span[style*="color"]{-webkit-text-fill-color:currentColor}')

# 2-a) 고른 글자 색 span에 칠 직접, 안쪽 옛 칠도 걷음
R("segs=pcWrapSel(c,r,()=>{const s=span();s.style[key]=css;return s;});",
  "segs=pcWrapSel(c,r,()=>{const s=span();s.style[key]=css;if(key==='color')s.style.setProperty(" + FC + ",'currentcolor'); /*pc-v12620 그라데이션 위에서도 이 색이 보이게(이 span만)*/return s;});")
R("pcClearIn(s,e=>!!e.style.getPropertyValue(prop),[prop]);if(key==='color'){",
  "pcClearIn(s,e=>!!e.style.getPropertyValue(prop),key==='color'?[prop," + FC + "]:[prop]);if(key==='color'){")
# 2-b) 거르개 두 곳: 칠은 currentcolor 한 값만 남김
R("text-fill-color:transparent');}}if(node.tagName==='BLOCKQUOTE')",
  "text-fill-color:transparent');}if(/^currentcolor$/i.test(node.style.webkitTextFillColor||''))styles.push('-webkit-text-fill-color:currentcolor');}if(node.tagName==='BLOCKQUOTE')", 2)

# 3) 고른 글자 그라데이션: 안쪽 옛 색·칠 걷어냄
R("segs.forEach(s=>{pcClearIn(s,has,PC_GR);pcLiftUp(c,s,has,PC_GR);});",
  "segs.forEach(s=>{pcClearIn(s,has,PC_GR);pcLiftUp(c,s,has,PC_GR);if(!clear)pcClearIn(s,e=>!!(e.style.color||e.style.webkitTextFillColor),['color'," + FC + "]);});")

# 4) 글상자 전체 글자 그라데이션: 부분 칠만 걷음(색 값은 둠)
R("mutate(()=>deps.gradient.apply({project:st.project,page:current(),object:o,active:st.tableActive,range:selectedTableRange(o),target,patch:gradient,clear}));",
  "mutate(()=>{deps.gradient.apply({project:st.project,page:current(),object:o,active:st.tableActive,range:selectedTableRange(o),target,patch:gradient,clear});"
  "if(target==='text'&&!clear&&o?.textHtml&&/text-fill-color/.test(o.textHtml)){const t=document.createElement('div');t.innerHTML=o.textHtml;t.querySelectorAll('[style]').forEach(n=>{n.style.removeProperty(" + FC + ");if(!n.getAttribute('style'))n.removeAttribute('style');});o.textHtml=t.innerHTML;}}); /*pc-v12620 전체 그라데이션이 모든 글자에*/")

# 5) '자동' 색: 칠도 걷음
R("segs.forEach(s=>{pcClearIn(s,e=>!!e.style.color,['color']);pcLiftUp(c,s,A=>!!A.style.color,['color']);});",
  "segs.forEach(s=>{pcClearIn(s,e=>!!(e.style.color||e.style.webkitTextFillColor),['color'," + FC + "]);pcLiftUp(c,s,A=>!!(A.style.color||A.style.webkitTextFillColor),['color'," + FC + "]);});")

# 6) 고른 글자 서식 반복 시 빈 span·조각 쌓임 → 끝날 때 빈 span 지우고 붙은 같은 서식 합침(선택은 글자 위치로 다시 잡음)
i = html.index("function pcSelSegs(c,segs,sel){"); j = html.index("function pcFmtSeg(", i)
html = html[:i] + r"""function pcOff(c,node,off){const q=document.createRange();q.setStart(c,0);q.setEnd(node,off);return q.toString().length;}
function pcAt(c,k,end){const w=document.createTreeWalker(c,NodeFilter.SHOW_TEXT);let n,s=0,last=null;while((n=w.nextNode())){const L=n.nodeValue.length;if(end?k<=s+L:k<s+L)return [n,k-s];s+=L;last=n;}return last?[last,last.nodeValue.length]:[c,0];}
function pcTidy(c){ /*pc-v12620 빈 span 지움 · 바로 붙은 같은 서식 span 합침 → 같은 곳에 서식을 반복해도 안 불어남*/
 for(const e of [...c.querySelectorAll('span')])if(!e.textContent&&!e.querySelector('br'))e.remove();
 for(const e of [...c.querySelectorAll('span')]){const v=e.previousSibling;if(v&&v.nodeType===1&&v.tagName==='SPAN'&&(v.getAttribute('style')||'')===(e.getAttribute('style')||'')){v.append(...e.childNodes);e.remove();}}
 c.normalize();}
function pcSelSegs(c,segs,sel){const live=segs.filter(s=>s.isConnected);if(!live.length)return;
 const a=pcOff(c,live[0],0),z=pcOff(c,live[live.length-1],live[live.length-1].childNodes.length);
 for(const s of live)if(s.tagName==='SPAN'&&!s.getAttribute('style'))s.replaceWith(...s.childNodes);
 pcTidy(c);const [sn,so]=pcAt(c,a,false),[en,eo]=pcAt(c,z,true),n=document.createRange();n.setStart(sn,so);n.setEnd(en,eo);
 sel?.removeAllRanges();sel?.addRange(n);st.selectionRange=n.cloneRange();c.focus({preventScroll:true});}
""" + html[j:]

# 7) (v12.59부터) 고른 글자 글꼴: 이름에 띄어쓰기 있으면 저장 때 따옴표가 style 속성을 깨서 글꼴이 사라짐 → 작은따옴표로
R("""if(/^[a-zA-Z가-힣0-9 ,"\\-]{1,80}$/.test(ff||''))styles.push('font-family:'+ff);""",
  """if(/^[a-zA-Z가-힣0-9 ,"\\-]{1,80}$/.test(ff||''))styles.push('font-family:'+ff.replace(/"/g,"'"));""")
R("""if(x.fontFamily&&/^[a-zA-Z가-힣0-9 ,"\\-]{1,80}$/.test(x.fontFamily))styles.push(`font-family:${x.fontFamily}`);""",
  """if(x.fontFamily&&/^[a-zA-Z가-힣0-9 ,"\\-]{1,80}$/.test(x.fontFamily))styles.push(`font-family:${x.fontFamily.replace(/"/g,"'")}`);""")

# 8) 편집 중 그라데이션 창을 X로 닫으면 포커스가 글상자로 안 돌아와 바로 친 글자가 사라짐 → 편집 칸·선택 되돌림
R("if(e.target.closest('[data-gradient-close]')){root.hidden=true;return;}",
  "if(e.target.closest('[data-gradient-close]')){root.hidden=true;const ed=st.editing&&$(`#stageHost [data-object-id=\"${CSS.escape(st.editing.id)}\"] .rv-text-content`);if(ed){ed.focus({preventScroll:true});if(st.selectionRange&&ed.contains(st.selectionRange.commonAncestorContainer)){const g=getSelection();g.removeAllRanges();g.addRange(st.selectionRange);}} /*pc-v12620 창 닫으면 글상자로*/return;}")

R("const BUILD_VERSION='PageCraft v12.61.0 · 글자 편집 서식 바로잡기';", "const BUILD_VERSION='PageCraft v12.62.0 · 색 → 그라데이션 순서 고침';")
R('Jungmin Jo · PageCraft v12.61.0</span>', 'Jungmin Jo · PageCraft v12.62.0</span>')
open(out, 'w', encoding='utf-8').write(html); print('patched', out, len(html))
