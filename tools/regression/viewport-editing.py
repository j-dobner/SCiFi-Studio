"""Targeted viewport-aware paste, Escape, center resize and modal regressions."""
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
  p.evaluate('''()=>{setCanvasSize(1600,1200);objects=[makeShape('ellipse',85,125,30,40)];selectOnly(objects[0].id);render();nxFitAvailable();stage.focus({preventScroll:true})}''')
  p.keyboard.press('Control+c');assert p.evaluate('internalClipboard.elements.length')==1
  p.evaluate('appendPage(false);nxFitAvailable();stage.focus({preventScroll:true})');p.keyboard.press('Control+v');assert p.evaluate('objects.map(o=>[o.x,o.y])')==[[85,125]]
  p.keyboard.press('Control+v');assert p.evaluate('objects.map(o=>[o.x,o.y])')==[[85,125],[109,149]]
  # Pan to a different visible section at high zoom; copied objects are outside it.
  p.evaluate('''()=>{setZoom(2);const v=ui145Viewport(),q=new DOMPoint(1100,800).matrixTransform(stage.getScreenCTM());canvasShell.scrollLeft+=q.x-v.screenX;canvasShell.scrollTop+=q.y-v.screenY;stage.focus({preventScroll:true})}''')
  getview=lambda:p.evaluate('''()=>{const v=ui145Viewport();return [v.left,v.top,v.right,v.bottom,zoom]}''')
  v=getview();assert v[0]>200,v
  p.keyboard.press('Control+v');assert p.evaluate('objects.length')==3
  assert p.evaluate('''()=>{const b=nxBounds(selectedObjs()),v=ui145Viewport();return b.left>=v.left&&b.right<=v.right&&b.top>=v.top&&b.bottom<=v.bottom}'''),getview()
  # Pasted objects remain unscaled and preserve relative position.
  assert p.evaluate('selectedObj().w===30&&selectedObj().h===40')
  # Only a narrow page edge is visible: a fitting selection remains completely visible.
  result=p.evaluate('''()=>{const base=ui145Viewport;try{ui145Viewport=()=>({left:1595,top:200,right:1800,bottom:400});const box={left:0,top:0,right:40,bottom:60},r=ui145PastePosition(box,{x:20,y:30});const large=ui145PastePosition({left:0,top:0,right:400,bottom:600},{x:20,y:30});return [r.x>=1615&&r.x<=1780&&r.y>=230&&r.y<=370,large.x===1697.5&&large.y===300]}finally{ui145Viewport=base}}''')
  assert all(result),result
  # Copy a two-object selection: relative marker positions must not change.
  p.evaluate('''()=>{selection(objects.slice(0,2).map(o=>o.id));copySelected();stage.focus({preventScroll:true})}''');p.keyboard.press('Control+v')
  assert p.evaluate('''()=>{const a=selectedObjs();return a.length===2&&Math.abs(a[1].x-a[0].x-24)<1e-8&&Math.abs(a[1].y-a[0].y-24)<1e-8}''')
  p.evaluate('selectOnly(objects[2].id);render()')
  # Escape from a tool and from a cancelled group session must not change the view.
  def escape_stable():
   before=getview();p.keyboard.press('Escape');p.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))');after=getview();assert max(abs(a-b) for a,b in zip(before,after))<1.1,(before,after)
  p.evaluate('setTool("box")');escape_stable();assert p.evaluate('activeTool==="select"&&selectedIds.size===1')
  p.evaluate('''()=>{const g='group-'+uid();objects[0].groupId=g;objects[1].groupId=g;enterGroupEdit(g,objects[0].id)}''');escape_stable();assert p.evaluate('!activeGroupEditId')
  # Direct center resizing and preexisting centered percentage tool on one selection.
  p.evaluate('''()=>{objects=[makeShape('ellipse',100,200,40,60)];selectOnly(objects[0].id);render()}''')
  def change(id,value):p.locator('#'+id).evaluate('(el,v)=>{el.value=v;el.dispatchEvent(new Event("change",{bubbles:true}))}',str(value))
  p.locator('#ui145CenterResize').evaluate('el=>el.click()');change('propW',80)
  assert p.evaluate('''()=>{const o=selectedObj();return o.w===80&&o.h===120&&o.x===80&&o.y===170}'''),p.evaluate('selectedObj()')
  p.locator('#ui1392AspectLock').evaluate('el=>el.click()');change('propH',40)
  assert p.evaluate('''()=>{const o=selectedObj();return o.w===80&&o.h===40&&o.x===80&&o.y===210}''')
  p.locator('#ui1399Size').evaluate('(el)=>{el.value="50";el.dispatchEvent(new Event("input",{bubbles:true}))}');assert p.locator('#ui1399Apply').is_enabled();p.locator('#ui1399Apply').evaluate('el=>el.click()')
  assert p.evaluate('''()=>{const o=selectedObj();return o.w===40&&o.h===20&&o.x===100&&o.y===220}''')
  # Modal backdrop does not lose draft text, explicit Escape and close still work.
  p.evaluate('modal(`<h2>Studio draft</h2><input id="draft" value="initial">`)');p.locator('#draft').fill('keep this draft');p.locator('#modalOverlay').evaluate('el=>el.dispatchEvent(new MouseEvent("click",{bubbles:true}))');assert p.locator('#draft').input_value()=='keep this draft' and p.locator('#modalOverlay').is_visible()
  escape_stable();assert not p.locator('#modalOverlay').is_visible()
  p.evaluate('modal("<h2>Second draft</h2>")');p.locator('#closeModal').evaluate('el=>el.click()');assert not p.locator('#modalOverlay').is_visible()
  assert not errors,errors
  print(name+': PASS — clipboard, visible placement, Escape view stability, single-center sizing, modal protection',flush=True);p.close()
 browser.close()
