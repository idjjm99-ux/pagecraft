// 개인 설정은 배포 문서와 분리해서 브라우저에만 둔다.
function pcLibraryList(key){
 try{const a=JSON.parse(pxStore.get('pc-library-'+key)||'[]');return Array.isArray(a)?a.filter(Number.isInteger):[];}catch{return [];}
}
function pcRemember(ids){
 pxStore.set('pc-library-recent',JSON.stringify([...new Set([...ids].reverse().concat(pcLibraryList('recent')))].slice(0,12)));
}
function pcLibraryFilter(){
 const field=$('#pcTplSearch'),scope=$('#pcTplScope').value,star=$('#pcStar');
 const query=field.value.trim().toLowerCase().split(/\s+/),stars=pcLibraryList('stars'),recent=pcLibraryList('recent');
 const id=st.pendingTemplates.at(-1);
 star.disabled=id==null;star.textContent=stars.includes(id)?'★ 해제':'☆ 즐겨찾기';
 star.setAttribute('aria-pressed',String(stars.includes(id)));
 let shown=0;
 for(const b of $$('#templateGrid [data-template]')){
  const n=Number(b.dataset.template),liked=stars.includes(n),show=query.every(q=>b.dataset.keywords.includes(q))&&
   (scope==='all'||(scope==='stars'?liked:recent.includes(n)));
  b.style.display=show?'':'none';b.style.order=scope==='recent'?String(recent.indexOf(n)):'';
  b.classList.toggle('pc-liked',liked);if(show)shown++;
 }
 const grid=$('#templateGrid');
 grid.dataset.empty=shown?'':scope==='stars'&&!stars.length?'양식을 고르고 ☆ 즐겨찾기를 누르세요.':scope==='recent'&&!recent.length?'최근에 사용한 양식이 없습니다.':'다른 검색어나 분류를 선택하세요.';
}
function pcLibrarySearch(){
 pcLibraryFilter();$('#templateGrid').scrollTop=0;
 cancelAnimationFrame(pcLibrarySearch.frame);
 pcLibrarySearch.frame=requestAnimationFrame(()=>scaleTemplatePreviews($('#templateGrid')));
}
$('#pcStar').onclick=()=>{
 const id=st.pendingTemplates.at(-1);if(id==null)return;
 const stars=pcLibraryList('stars'),next=stars.includes(id)?stars.filter(i=>id!==i):stars.concat(id);
 pxStore.set('pc-library-stars',JSON.stringify(next));pcLibrarySearch();
};
$('#pcTplSearch').oninput=$('#pcTplScope').onchange=pcLibrarySearch;
