// 외부 링크·매크로·수식은 실행하지 않는다. 시트 XML의 저장된 결과만 사용한다.
async function pcWorkbook(file){
 if(file.size>12*1024*1024)throw Error('12MB 이하의 .xlsx 파일을 선택하세요.');
 const zip=await JSZip.loadAsync(await file.arrayBuffer());
 async function xml(name){
  const entry=zip.file(name);
  if(!entry||entry._data?.uncompressedSize>8*1024*1024)throw Error('시트가 없거나 너무 큽니다. 필요한 범위를 복사해서 붙여넣으세요.');
  const s=await entry.async('string');
  if(/<!DOCTYPE|<!ENTITY/i.test(s))throw Error('지원하지 않는 XML 형식입니다.');
  const root=new DOMParser().parseFromString(s,'application/xml');
  if(root.querySelector('parsererror'))throw Error('통합 문서 형식이 올바르지 않습니다.');
  return root;
 }
 const book=await xml('xl/workbook.xml'),rels=await xml('xl/_rels/workbook.xml.rels');
 const sheets=[...book.querySelectorAll('sheet')].filter(s=>!s.getAttribute('state')||s.getAttribute('state')==='visible');
 if(!sheets.length)throw Error('표시할 시트가 없습니다.');
 const strings=zip.file('xl/sharedStrings.xml')?[...(await xml('xl/sharedStrings.xml')).querySelectorAll('si')].map(s=>s.textContent):[];
 const styles=zip.file('xl/styles.xml')?await xml('xl/styles.xml'):null;
 const formats=[...styles?.querySelectorAll('cellXfs > xf')||[]].map(s=>Number(s.getAttribute('numFmtId')));
 const codes=new Map([...styles?.querySelectorAll('numFmt')||[]].map(s=>[Number(s.getAttribute('numFmtId')),s.getAttribute('formatCode')||'']));
 const epoch=/^(true|1)$/.test(book.querySelector('workbookPr')?.getAttribute('date1904'))?Date.UTC(1904,0,1):Date.UTC(1899,11,30);
 return {names:sheets.map(s=>s.getAttribute('name')),async read(index){
  const id=sheets[index].getAttribute('r:id'),link=[...rels.querySelectorAll('Relationship')].find(s=>s.getAttribute('Id')===id);
  const name=link?.getAttribute('Target')||'';
  if(!/^\/?(?:xl\/)?worksheets\/[\w.-]+\.xml$/.test(name))throw Error('지원하지 않는 시트 유형입니다.');
  const sheet=await xml('xl/'+name.replace(/^\/?xl\//,''));
  const matrix=[];
  for(const cell of sheet.querySelectorAll('sheetData row c')){
   const match=/^([A-Z]+)(\d+)$/.exec(cell.getAttribute('r'));if(!match)continue;
   const col=[...match[1]].reduce((n,v)=>26*n+v.charCodeAt(0)-64,0)-1,r=+match[2]-1;
   const t=cell.getAttribute('t'),raw=cell.querySelector('v')?.textContent;
   let val=t==='inlineStr'?cell.querySelector('is')?.textContent:t==='s'?strings[+raw]:raw;
   if(val==null&&cell.querySelector('f'))val='계산 결과 없음';
   if(!val)continue;
   if(col>=64||r>=1000)throw Error('A1부터 1,000행 × 64열 안의 표를 사용하거나 일부만 복사하세요.');
   if((!t||t==='n')&&Number.isFinite(+val)){
    const fmt=formats[Number(cell.getAttribute('s'))],pattern=codes.get(fmt)||'';
    if([9,10].includes(fmt)||pattern.includes('%'))val=Number((+val*100).toFixed(8))+'%';
    else if(fmt>=14&&fmt<=17||fmt===22||/y+[.\-\/년 ]*m+|m+[.\-\/월 ]*d+/i.test(pattern))val=new Date(epoch+Math.floor(+val)*86400000).toISOString().slice(0,10);
   }
   (matrix[r]??=[])[col]=val;
  }
  return Array.from({length:matrix.length},(_,i)=>matrix[i]||[]);
 }};
}
async function pcExcel(file,o){
 const page=current().id;
 try{
  const wb=await pcWorkbook(file);
  if(page!==current().id||o&&obj(o.id)!==o||document.querySelector('dialog[open]'))return status('현재 페이지에서 다시 파일을 선택하세요.');
  pcDataDialog(null,o,null,wb);
 }catch(e){status('엑셀 읽기 실패 · '+e.message);}
}
function pcLoadSheet(){
 const f=document.createElement('input');f.type='file';f.accept='.xlsx';
 const o=pcGridPasteTarget();f.onchange=()=>{if(f.files[0])pcExcel(f.files[0],o?.kind==='chart'?o:null);};f.click();
}
document.addEventListener('drop',e=>{
 const f=e.dataTransfer?.files?.[0];
 if(!e.target.closest?.('#stageHost')||!f||!(/\.xlsx$/i.test(f.name)))return;
 e.preventDefault();e.stopImmediatePropagation();$('#stageHost').style.outline='none';
 const id=e.target.closest('.rv-object')?.dataset.objectId,o=id&&obj(id);
 pcExcel(f,o?.kind==='chart'?o:null);
},true);
