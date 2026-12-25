"""양식 전체 점검 및 재개방, PDF / PPTX. python3 -I tests/pages72.py URL 결과폴더"""
import sys,json
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.path.insert(0,str(Path(__file__).resolve().parent))
from pcenv import CHROME
url,out=sys.argv[1:];out=Path(out);out.mkdir(exist_ok=True,parents=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=CHROME,args=['--no-sandbox'])
 p=b.new_page(viewport={'width':1500,'height':950});p.set_default_timeout(90000)
 p.on('dialog',lambda d:d.accept());p.on('pageerror',lambda e:print('ERROR',e))
 p.goto(url);p.wait_for_timeout(1550);p.keyboard.press('Escape')
 p.add_style_tag(content='.rv-guide{display:none!important;pointer-events:none!important}')
 p.click('[data-action=new]')
 p.wait_for_selector('#templateGrid .template-option')
 p.evaluate("()=>{for (const b of document.querySelectorAll('#templateGrid [data-template]'))b.click()}")
 p.click('#confirmTemplate');p.wait_for_timeout(1250)
 doc=p.evaluate('Revival.getProject()')
 print('pages',len(doc['pages']));assert len(doc['pages'])==61
 (out/'all.json').write_text(json.dumps(doc,ensure_ascii=False))
 p.evaluate("async()=>{await document.fonts.ready; window.dispatchEvent(new Event('beforeprint'));document.querySelector('#rvPrintDeck').classList.add('pc-measure')}")
 result=p.evaluate("""()=>[...document.querySelectorAll('#rvPrintDeck .rv-stage')].map((s,i)=>{
  const ink=[],over=[],cut=[],off=[];
  for(const el of s.querySelectorAll('.rv-object')){
   const t=el.querySelector('.rv-text-content');if(!t||!t.innerText.trim()||!t.offsetWidth)continue;
   const name=t.innerText.slice(0,24),r=document.createRange();r.selectNodeContents(t);
   const z=s.getBoundingClientRect();
   if(t.scrollWidth>t.clientWidth+1||t.scrollHeight>t.clientHeight+1)cut.push(name);
   for(const q of r.getClientRects()){
    if(!q.width||!q.height)continue;
    if(q.left<z.left-1||q.right>z.right+1||q.top<z.top-1||q.bottom>z.bottom+1)off.push(name)
    for(const [e,k,n] of ink)if(e!==el&&Math.min(q.right,k.right)-Math.max(q.left,k.left)>3&&Math.min(q.bottom,k.bottom)-Math.max(q.top,k.top)>4)over.push(name+' / '+n)
    ink.push([el,q,name])
   }
  }
  return {p:i+1,id:s.dataset.templateId,cut,off,over:[...new Set(over)]}
 })""")
 (out/'measure.json').write_text(json.dumps(result,ensure_ascii=False))
 print('measure',len(result),[r for r in result if r['over'] or r['off'] or r['cut']])
 p.evaluate("document.querySelector('#rvPrintDeck').classList.remove('pc-measure')")
 p.pdf(path=str(out/'print.pdf'),print_background=True,prefer_css_page_size=True)
 print('pdf')
 with p.expect_download() as hi:p.keyboard.press('Control+s')
 hi.value.save_as(out/'all.html');print('html')
 with p.expect_download(timeout=240000) as dl:p.evaluate("()=>{RvPptx.exportPptx()}")
 dl.value.save_as(out/'all.pptx');print('pptx')
 p.route('**/reopen.html',lambda r:r.fulfill(path=out/'all.html',content_type='text/html'));p.goto(url.rsplit('/',1)[0]+'/reopen.html');p.wait_for_timeout(1800)
 reopened=p.evaluate('Revival.getProject()')
 print('reopened',len(reopened['pages']),'identical',doc['pages']==reopened['pages'])
 b.close()
# 수치가 맞더라도 PPT 차트의 단위만 잘못 기록되는 회귀를 막는다.
import zipfile, re
from xml.etree import ElementTree as ET
assert len(result)==len({p['templateId'] for p in doc['pages']})==61
assert not any(r['over'] or r['off'] or r['cut'] for r in result)
assert doc['pages']==reopened['pages']
numbers=0
for i,page in enumerate(doc['pages'],1):
 for o in page['objects']:
  if o.get('pcNumber'):
   assert o['text']==str(i).zfill(2)+(' / 61' if o['pcNumber']=='total' else '')
   numbers+=1
assert numbers==34
with zipfile.ZipFile(out/'all.pptx') as z:
 assert z.testzip() is None
 assert len([s for s in z.namelist() if re.fullmatch(r'ppt/slides/slide\d+\.xml',s)])==61
 charts=[ET.fromstring(z.read(s)) for s in z.namelist() if re.fullmatch(r'ppt/charts/chart\d+\.xml',s)]
 assert len(charts)==13
 def formats(chart,kind):
  return {el.get('formatCode') for el in chart.findall('.//{*}'+kind+'/{*}ser/{*}dLbls//{*}numFmt')}
 mix=next(c for c in charts if c.find('.//{*}lineChart') is not None and c.find('.//{*}barChart') is not None)
 doughnut=next(c for c in charts if c.find('.//{*}doughnutChart') is not None)
 pie=next(c for c in charts if c.find('.//{*}pieChart') is not None)
 assert any('억' in s for s in formats(mix,'barChart'))
 assert any('"%"' in s for s in formats(mix,'lineChart'))
 assert formats(doughnut,'doughnutChart')=={'0%'}
 assert any(e.get('val')!='FFFFFF' for e in pie.findall('.//{*}legend//{*}srgbClr'))
 print('verified',numbers,'page numbers, 61 slides, 13 charts, chart formats and pie legend')
