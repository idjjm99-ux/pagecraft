"""PageCraft v12.54.0 — 안내 한 곳으로
기준: v12.53.0 Lite. (처음엔 v12.52.0 위 곁가지로 만듦 → 본류 합칠 때 v12.53.0 기준으로)
 1) status(): 저장 상태 글 → 머리줄 칸만, 그 밖 알림 → 토스트만(같은 글 두 곳 표시 없앰). 자동저장 실패는 둘 다
 2) pcAlert: 막는 창 alert 17곳 → 머무는 경고 토스트 [확인](오류 14) / 잠깐 경고 토스트(단순 안내 3). 발표 화면 중엔 예전 alert
    PPT 실패(상태+창 두 번) → 한 번, 글꼴 일부 실패 → 결과+실패 목록 한 번. 토스트 글 줄바꿈(pre-line)
 3) 상시 설명 줄임: 바닥 줄 조작 설명·'더블클릭 내용 수정'·빈 선택 문구, 페이지 목록 아래 설명, 상세 설정 머리 설명 뺌,
    정렬 안내선 긴 글 → '정렬 안내선'(자세히는 title), 회전 설명 문단 → 회전 칸 title
 4) 상세 설정 탭 파란 바탕: :has() 대신 data-seg(JS) → :has 안 되는 브라우저에서 고른 탭 글씨 안 보이고 바탕 안 움직이던 것 고침
Usage: python3 -I patch/patch_v12540.py <PageCraft_v12.53.0_Lite.html> <out.html>"""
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
assert "BUILD_VERSION='PageCraft v12.53.0 · 길잡이 안내 주황: 열기 단추·안내 줄·가야 할 탭'" in html, 'needs v12.53.0'
assert 'pc-v12540' not in html, 'already patched'

# ── 1) 변경 ──────────────────────────────────────────────
# CSS는 <style id="pc-ui-css"> 안 해당 구역 규칙을 직접 R()로 고칠 것. 맨 아래 덧붙이기·!important 덧칠 금지.
# 새 JS에는 주석 /*pc-v12540*/ 를 넣어 '이미 적용' 검사가 작동하게 할 것.

# ── 1) status(): 한 곳으로 ──
R("function status(text){$('#saveStatus').textContent=text;$('#saveStatus').title=text;if(typeof pcToast==='function')pcToast(text);/*pc-v12510*/}",
  "function status(text){/*pc-v12510*//*pc-v12540 안내 한 곳으로: 저장 상태 → 머리줄 칸, 그 밖 → 토스트*/\n"
  " text=String(text??'');const save=/^(자동 임시저장됨|대용량 임시저장 (완료|처리 중)|자동저장 실패)/.test(text);\n"
  " if(save){$('#saveStatus').textContent=text;$('#saveStatus').title=text;}\n"
  " if((!save||/실패/.test(text))&&typeof pcToast==='function')pcToast(text);}")

# ── 2) 토스트: 종류 강제·머무는 경고(pcAlert) ──
R("function pcToast(text){ /* #28 토스트 · #31 복사 피드백 */\n text=String(text??'').trim();if(!text||/^자동 임시저장됨/.test(text))return;",
  "function pcToast(text,force){ /* #28 토스트 · #31 복사 피드백 */\n text=String(text??'').trim();if(!text||/^자동 임시저장됨/.test(text))return;\n"
  " if(PC_TOAST?.el?.dataset.stay&&PC_TOAST.el.classList.contains('is-in'))return; /*pc-v12540 머무는 경고는 [확인]·Esc·바깥 클릭 전까지 안 덮음*/")
R("const kind=pcToastKind(text);el.dataset.kind=kind;", "const kind=PC_TOAST_IC[force]?force:pcToastKind(text);el.dataset.kind=kind;")
R("function pcToastHide(){if(!PC_TOAST)return;clearTimeout(PC_TOAST.timer);",
  "function pcToastHide(){if(!PC_TOAST)return;clearTimeout(PC_TOAST.timer);if(PC_TOAST.el)delete PC_TOAST.el.dataset.stay;")
R("function pcToastActions(list){const el=PC_TOAST?.el;", "function pcToastActions(list,stay){const el=PC_TOAST?.el;")
R(" const arm=ms=>{clearTimeout(PC_TOAST.timer);PC_TOAST.timer=setTimeout(pcToastHide,ms);};arm(5000);\n el.onpointerenter=()=>clearTimeout(PC_TOAST.timer);el.onpointerleave=()=>{if(el.classList.contains('has-act'))arm(2500);};}",
  " const arm=ms=>{clearTimeout(PC_TOAST.timer);if(!stay)PC_TOAST.timer=setTimeout(pcToastHide,ms);};if(stay)el.dataset.stay='1';arm(5000);\n"
  " el.onpointerenter=()=>clearTimeout(PC_TOAST.timer);el.onpointerleave=()=>{if(el.classList.contains('has-act'))arm(2500);};}\n"
  "/*pc-v12540 막는 창(alert) 대신: 경고 토스트. 오류는 [확인]까지 머묾, sticky:false = 잠깐. 발표 화면 중엔 예전 창*/\n"
  "function pcAlert(text,{sticky=true}={}){text=String(text??'').trim();if(!text)return;\n"
  " const pres=document.getElementById('presentation');if(pres&&!pres.hidden){alert(text);return;}\n"
  " pcToastHide();pcToast(text,'warn');if(sticky)pcToastActions([{label:'확인',fn:()=>{}}],true);}\n"
  "window.pcAlert=pcAlert;")
# 토스트 글 줄바꿈(글꼴 실패 목록 등)
R("transition:opacity .18s ease,transform .22s cubic-bezier(.2,.8,.2,1);word-break:keep-all;overflow-wrap:anywhere}\n.pc-toast.is-in",
  "transition:opacity .18s ease,transform .22s cubic-bezier(.2,.8,.2,1);word-break:keep-all;overflow-wrap:anywhere;white-space:pre-line}\n.pc-toast.is-in")

# alert 17곳
A = "(window.pcAlert||alert)("
for old in ["alert('미디어 불러오기 실패: '+error.message)",
            "alert('기존 v2.3 자료를 부분 변환했습니다. 원본을 반드시 보관하고 양식과 링크를 확인하세요.')",
            "alert('자료를 불러올 수 없습니다: '+err.message)",
            "alert('미디어를 불러오지 못했습니다: '+error.message)",
            "alert('복구에 필요한 영상·이미지 '+missing.length+'개를 찾지 못했습니다. 이전 HTML 백업을 먼저 확인하세요.')",
            "alert('임시저장 미디어를 읽지 못했습니다: '+err.message)",
            "alert('변경할 수 없습니다: '+e.message)",
            "alert(inspection.error)",
            "alert('미디어 영역을 찾을 수 없습니다.')",
            "alert('HTML 저장 중단: 다음 미디어 자산이 없습니다. '",
            "alert('PIP 실행 실패: '+e.message)",
            "alert('그림을 붙여넣지 못했습니다: '+(err?.message||err))"]:
    R(old, A + old[len('alert('):])
for old in ["alert('2개 이상 선택해야 그룹으로 묶을 수 있습니다.')",
            "alert('크기를 같게 하려면 먼저 배치 잠금을 해제하세요.')",
            "alert('PIP를 지원하는 브라우저에서 영상이 실제로 재생 중이어야 합니다.')"]:
    R(old, A + old[len('alert('):-1] + ",{sticky:false})")
R("status('PPT 저장 실패: '+e.message);alert('PowerPoint 저장에 실패했습니다.\\n'+e.message);",
  "(window.pcAlert||alert)('PowerPoint 저장에 실패했습니다.\\n'+e.message);")
R("  status(done.length?`글꼴 ${done.length}개 추가 (${[...new Set(done.map(f=>f.family))].join(', ')} · 파일 +${kb}KB) · HTML 저장 시 함께 저장`:'글꼴을 추가하지 못했습니다.');\n  if(fail.length)alert('추가하지 못한 글꼴\\n\\n'+fail.join('\\n'));",
  "  const ufMsg=done.length?`글꼴 ${done.length}개 추가 (${[...new Set(done.map(f=>f.family))].join(', ')} · 파일 +${kb}KB) · HTML 저장 시 함께 저장`:'글꼴을 추가하지 못했습니다.';\n"
  "  if(fail.length)(window.pcAlert||alert)(ufMsg+'\\n\\n추가하지 못한 글꼴\\n'+fail.join('\\n'));else status(ufMsg);")
assert 'alert(' not in html.replace('(window.pcAlert||alert)(','').replace('{alert(text);return;}',''), '남은 alert'

# ── 3) 상시 설명 줄임 ──
R('<div class="status-line"><span>기본 양식은 배치 잠금 · 더블클릭하면 텍스트 수정 · 방향키 1px(Shift 10px) 이동 · Shift 끌기 = 한 방향</span><span id="selectedStatus">개체를 선택하면 편집 도구가 활성화됩니다.</span>',
  '<div class="status-line"><span id="selectedStatus"></span>')
R("$('#selectedStatus').textContent=st.selected.size?`${st.selected.size}개 선택 · ${selected().every(o=>o.locked)?'배치 잠금': '이동 가능'} · 더블클릭 내용 수정`:'개체를 선택하면 편집 도구가 활성화됩니다.';",
  "$('#selectedStatus').textContent=st.selected.size?`${st.selected.size}개 선택 · ${selected().every(o=>o.locked)?'배치 잠금': '이동 가능'}`:'';")
R('<div class="page-list" id="pageList"></div><div class="pane-foot">클릭하여 이동 · 끌어서 순서 바꾸기</div></aside>',
  '<div class="page-list" id="pageList"></div></aside>')
R('<div><b>상세 설정</b><small>찾기 칸에 바꿀 것을 입력하면 해당 칸으로 이동합니다.</small></div>', '<div><b>상세 설정</b></div>')
R("<label class=\"rv-snap-toggle\"><input type=\"checkbox\" id=\"rvSnapEnabled\" ${st.snapEnabled?'checked':''}> 정렬 안내선 · 끝·가운데가 맞으면 붙고 얇은 선으로 표시 (옮길 때·크기 조절할 때 · Alt 누르면 잠시 해제)</label>",
  "<label class=\"rv-snap-toggle\" title=\"끝·가운데가 맞으면 붙고 얇은 선으로 표시 · 옮길 때·크기 조절할 때 · Alt 누르면 잠시 해제\"><input type=\"checkbox\" id=\"rvSnapEnabled\" ${st.snapEnabled?'checked':''}> 정렬 안내선</label>")
R("""<label class="pc-rot-field">회전<span>""", """<label class="pc-rot-field" title="고른 개체 아래 동그란 손잡이를 끌어도 돌아갑니다 · Shift: 15° 단위">회전<span>""")
R("""+'<p class="inspector-tip pc-rot-tip">고른 개체 아래 동그란 손잡이를 끌어도 돌아갑니다 · Shift: 15° 단위</p>';}""", """;}""")
R("\n.inspector-tip.pc-rot-tip{margin-top:4px}\n", "\n")

# ── 4) 상세 설정 탭: 파란 바탕 위치를 :has() 대신 JS가 정함 ──
# 원인: 바탕(::before) 자리가 CSS :has()에만 의존 → :has 안 되는/늦게 갱신하는 브라우저에서 바탕이 '페이지 설정'에 고정,
#       고른 탭 글씨(흰색)가 흰 바탕 위 → 안 보임. syncInspectorTabs(탭 고름의 유일한 곳)에서 data-seg 지정
R('#inspectorTabs:has(>[data-inspector-tab]:nth-child(1)[aria-selected="true"]){--pc-seg:0}', '#inspectorTabs[data-seg="0"]{--pc-seg:0}')
R('#inspectorTabs:has(>[data-inspector-tab]:nth-child(2)[aria-selected="true"]){--pc-seg:1}', '#inspectorTabs[data-seg="1"]{--pc-seg:1}')
R('#inspectorTabs:not(:has(>[aria-selected="true"]))::before{opacity:0}', '#inspectorTabs:not([data-seg])::before{opacity:0}')
R("""  const chosen=button.dataset.inspectorTab===tab;button.setAttribute('aria-selected',String(chosen));button.classList.toggle('is-active',chosen);
 }""", """  const chosen=button.dataset.inspectorTab===tab;button.setAttribute('aria-selected',String(chosen));button.classList.toggle('is-active',chosen);
 }
 {const tabs=$('#inspectorTabs'),i=tabs?[...tabs.children].findIndex(b=>b.getAttribute('aria-selected')==='true'):-1;if(tabs){if(i<0)delete tabs.dataset.seg;else tabs.dataset.seg=String(i);}} /*pc-v12540 탭 바탕 자리*/""")

# ── 버전 문자열(BUILD_VERSION·하단 서명. <title>은 v12.46부터 문서 제목이라 안 건드림) ──
R("const BUILD_VERSION='PageCraft v12.53.0 · 길잡이 안내 주황: 열기 단추·안내 줄·가야 할 탭';", "const BUILD_VERSION='PageCraft v12.54.0 · 안내 한 곳으로';")
R('Jungmin Jo · PageCraft v12.53.0</span>', 'Jungmin Jo · PageCraft v12.54.0</span>')
open(out, 'w', encoding='utf-8').write(html); print('patched', out, len(html))
