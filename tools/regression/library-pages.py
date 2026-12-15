"""Regression: custom icon rename and direct thumbnail page deletion."""
from pathlib import Path
import sys, os, re, tempfile, subprocess
from playwright.sync_api import sync_playwright
html=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[2] / 'SCiFi-Studio.html'
s=html.read_text()
with tempfile.TemporaryDirectory() as d:
 for i,js in enumerate(re.findall(r'<script(?:\s[^>]*)?>([\s\S]*?)</script>',s)):
  f=Path(d)/f'{i}.js';f.write_text(js);subprocess.run(['node','--check',str(f)],check=True)
with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True,executable_path=os.environ.get('CHROMIUM_PATH'),args=['--no-sandbox'])
 for name,size in [('desktop',dict(width=1440,height=1000)),('mobile',dict(width=390,height=844))]:
  p=browser.new_page(viewport=size,has_touch=name=='mobile');errors=[];p.on('pageerror',lambda e: errors.append(str(e)));p.set_content(s,wait_until='domcontentloaded',timeout=30000)
  assert p.evaluate('assets.length')==910,errors
  p.evaluate('''()=>{registerCustomAsset({id:'upload-test-rename',name:'Phenotype typo',uploaded:true,kind:'group',category:'My icons',width:20,height:20,elements:[makeShape('ellipse',0,0,20,20)]});setIconCategory('My icons');addAsset('upload-test-rename',200,200,false);window.originalArtwork=JSON.stringify(objects);window.prompt=()=> '  Phenotype corrected  ';}''')
  assert p.locator('.ui146-rename-icon').count()==1
  p.locator('.ui146-rename-icon').evaluate('el=>el.click()')
  assert p.evaluate('''()=>byId['upload-test-rename'].name==='Phenotype corrected'&&byId['upload-test-rename'].familyName==='Phenotype corrected'&&JSON.stringify(objects)===originalArtwork''')
  assert p.locator('[data-asset="upload-test-rename"] .nm').inner_text()=='Phenotype corrected'
  for v in ['null','"   "']:
   p.evaluate('window.prompt=()=>'+v);p.locator('.ui146-rename-icon').evaluate('el=>el.click()');assert p.evaluate('byId["upload-test-rename"].name')=='Phenotype corrected'
  p.evaluate('''async()=>{const data=structuredClone(currentProjectData());await loadProjectData(data);setIconCategory('My icons');}''')
  assert p.evaluate('byId["upload-test-rename"].name')=='Phenotype corrected'
  assert p.locator('.ui146-rename-icon').count()==1
  p.evaluate('''()=>{setIconCategory('All');window.prompt=()=> 'Not allowed';window.firstBuiltin=assets.find(a=>!a.uploaded).id;window.oldBuiltin=byId[firstBuiltin].name;}''')
  assert not p.evaluate('ui146RenameIcon(firstBuiltin)');assert p.evaluate('byId[firstBuiltin].name===oldBuiltin')
  p.evaluate('''()=>{activePage().name='Keep';appendPage(false);activePage().name='Remove';appendPage(false);activePage().name='Current';objects=[makeShape('ellipse',15,25,30,40)];selectOnly(objects[0].id);render();window.beforeCurrent=JSON.stringify(objects);window.activeBefore=activePageId;window.confirm=()=>false;}''')
  assert p.locator('.ui146-delete-page').count()==3
  p.locator('.ui146-delete-page').nth(1).evaluate('el=>el.click()');assert p.evaluate('pages.length')==3
  p.evaluate('window.confirm=()=>true');p.locator('.ui146-delete-page').nth(1).evaluate('el=>el.click()')
  assert p.evaluate('''()=>pages.map(p=>p.name).join('|')==='Keep|Current'&&activePageId===activeBefore&&JSON.stringify(objects)===beforeCurrent''')
  assert p.locator('.ui146-delete-page').count()==2
  p.locator('.ui146-delete-page').nth(1).evaluate('el=>el.click()');assert p.evaluate('pages.length===1&&activePage().name==="Keep"&&objects.length===1')
  assert p.locator('.ui146-delete-page').is_disabled()
  # Multi-select and single thumbnail actions remain independent.
  p.evaluate('''()=>{appendPage(false);appendPage(false);appendPage(false);render();const ids=pages.map(p=>p.id);ui141Pages.add(ids[0]);ui141Pages.add(ids[1]);ui141PagePaint();window.keepIds=[ids[0],ids[1],ids[3]];}''')
  p.locator('.ui146-delete-page').nth(2).evaluate('el=>el.click()');assert p.evaluate('pages.map(p=>p.id).join()===keepIds.join()')
  p.evaluate('ui141Pages.add(pages[0].id);ui141Pages.add(pages[1].id);ui141PagePaint();removeCurrentPage()');assert p.evaluate('pages.length===1')
  assert not errors,errors
  print(name+': PASS — icon rename, stable IDs, save/reload, protected built-ins, direct page deletion, confirmation, last-page protection and bulk deletion',flush=True);p.close()
 browser.close()
