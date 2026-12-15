"""Independent fill/outline opacity; run with Python, Playwright and Chromium."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys, os, re, subprocess, tempfile
html=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[2] / 'SCiFi-Studio.html'
s=html.read_text()
with tempfile.TemporaryDirectory() as d:
 for i,script in enumerate(re.findall(r'<script(?:\s[^>]*)?>([\s\S]*?)</script>',s)):
  f=Path(d)/f'{i}.js';f.write_text(script);subprocess.run(['node','--check',str(f)],check=True)
with sync_playwright() as p:
 b=p.chromium.launch(headless=True,executable_path=os.environ.get('CHROMIUM_PATH') or None,args=['--no-sandbox'])
 for name,size in [('desktop',{'width':1440,'height':1000}),('mobile-sized',{'width':390,'height':844})]:
  page=b.new_page(viewport=size,has_touch=name=='mobile-sized');errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
  page.set_content(s,wait_until='domcontentloaded',timeout=30000)
  assert page.evaluate('assets.length')==910
  page.evaluate('''()=>{const o=makeShape('roundrect',30,30,160,80);o.shapeLabel='Test';objects=[o];selectOnly(o.id);render()}''')
  def change(id,v):page.locator('#'+id).evaluate('(el,v)=>{el.value=v;el.dispatchEvent(new Event("input",{bubbles:true}));el.dispatchEvent(new Event("change",{bubbles:true}))}',str(v))
  def check(f,st,whole):
   actual=page.evaluate('''()=>{const o=selectedObj(),d=new DOMParser().parseFromString('<svg xmlns="http://www.w3.org/2000/svg">'+renderObject(o,true)+'</svg>','image/svg+xml'),g=[...d.documentElement.children].find(e=>e.localName==='g'),r=[...g.children].find(e=>['rect','ellipse','path','polygon'].includes(e.localName));return [Number(r.getAttribute('fill-opacity')??1),Number(r.getAttribute('stroke-opacity')??1),Number(g.getAttribute('opacity')),d.querySelector('text')?.getAttribute('fill-opacity')??null]}''')
   assert actual==[f,st,whole,None],actual
  change('ui1398fillOpacity',30);check(.3,1,1)
  change('ui1398strokeOpacity',70);check(.3,.7,1)
  change('opacity',80);check(.3,.7,.8)
  page.evaluate('undo()');check(.3,.7,1)
  change('ui1398fillOpacity',0);check(0,.7,1)
  change('ui1398fillOpacity',30);check(.3,.7,1)
  # Texture stays applied, including after reload.
  page.evaluate('''()=>{selectedObj().fillTexture={kind:'hatch',color:'#9b4225',spacing:10,weight:1.5,angle:35,opacity:.8};render()}''');check(.3,.7,1)
  assert page.evaluate('renderObject(selectedObj(),true).includes("<pattern ")')
  data=page.evaluate('currentProjectData()');page.evaluate('async d=>await loadProjectData(d)',data);page.evaluate('selectOnly(objects[0].id);render()');check(.3,.7,1)
  # Gradient rendering and multi selection.
  page.evaluate('''()=>{const o=selectedObj();delete o.fillTexture;o.fillGradient={kind:'linear',angle:45,stops:[{offset:0,color:'#ffffff',opacity:1},{offset:1,color:'#123456',opacity:1}]};render()}''');check(.3,.7,1)
  assert page.evaluate('renderObject(selectedObj(),true).includes("<linearGradient ")')
  page.evaluate('''()=>{const o=makeShape('ellipse',200,30,80,80);objects.push(o);selection(objects.map(o=>o.id));render()}''')
  assert page.locator('#ui1398fillOpacityVal').inner_text()=='mixed'
  change('ui1398fillOpacity',45)
  assert page.evaluate('objects.map(o=>o.fillOpacity)')==[.45,.45]
  assert page.evaluate('objects.map(o=>o.strokeOpacity??1)')==[.7,1]
  # Text frame paint does not affect the glyphs; legacy projects retain overall alpha.
  page.evaluate('''()=>{const o=txt('Arial test',30,30,20);o.textBoxMode='fixed';o.textFitMode='wrap';o.textBoxBgEnabled=true;o.textBoxBgColor='#ffffff';o.textBoxBorderEnabled=true;o.textBoxBorderColor='#222222';o.opacity=.5;objects=[o];selectOnly(o.id);render()}''')
  check(1,1,.5);change('ui1398fillOpacity',20);change('ui1398strokeOpacity',0);check(.2,0,.5)
  assert not errors,errors
  print(name+': PASS (independent fill, outline, overall opacity; undo; zero alpha; textures, gradients, shared edit, text frame, reload)',flush=True);page.close()
 b.close()
