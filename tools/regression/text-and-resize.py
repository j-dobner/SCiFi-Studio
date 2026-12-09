from pathlib import Path
from playwright.sync_api import sync_playwright
import sys, os
html=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[2] / 'SCiFi-Studio.html'
with sync_playwright() as p:
 b=p.chromium.launch(headless=True,executable_path=os.environ.get('CHROMIUM_PATH') or None,args=['--no-sandbox'])
 for name,size in [('desktop',{'width':1440,'height':1000}),('mobile-sized',{'width':390,'height':844})]:
  page=b.new_page(viewport=size,has_touch=name=='mobile-sized');errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
  page.set_content(html.read_text(),wait_until='domcontentloaded',timeout=30000)
  assert page.evaluate('assets.length')==910
  page.evaluate('plotBuilder()');preview=page.locator('#plotLivePreview svg');assert preview.count()==1
  page.locator('#plotSamples').fill('1');page.locator('#plotPoints').fill('4');page.locator('#plotObservations').fill('12');page.locator('#plotPointsVisible').check();page.locator('#ui138BarColors summary').click()
  gety=lambda:preview.locator('circle.plot-observation').evaluate_all('(es)=>es.map(e=>+e.getAttribute("cy"))')
  before=gety();page.locator('#ui139YMargin').fill('80');after=gety();assert len(after)==48 and all(a>b for a,b in zip(after,before))
  page.locator('#ui139YMargin').fill('0');assert len(gety())==48
  page.locator('#plotApply').click();assert page.evaluate('objects.some(o=>o.type==="plot"&&o.plot.yMargin===0)')
  # Native input events, replacing a formatted selection, including shared prefix.
  page.evaluate('''()=>{const o=txt('Hello world',30,30,12,'#000000',500);o.richRuns=[{start:0,end:11,style:{fontFamily:'Arial',fontSize:20,color:'#cc0000',italic:true}}];objects=[o];selectOnly(o.id);render();openTextEditor(o.id)}''')
  field=page.locator('.ui12-inline textarea');field.evaluate('(e)=>{e.focus();e.select()}');page.keyboard.insert_text('Hello new');page.locator('[data-12save]').evaluate('(e)=>e.click()')
  assert page.evaluate('''()=>{const o=selectedObj();return o.text==='Hello new'&&richChars(o).every(s=>s.fontSize===20&&s.fontFamily.includes('Arial')&&s.color==='#cc0000'&&s.italic)}''')
  page.evaluate('openTextEditor(selectedObj().id)');field.evaluate('(e)=>{e.focus();e.select()}');page.keyboard.press('Backspace');page.keyboard.insert_text('Again');page.locator('[data-12save]').evaluate('(e)=>e.click()');assert page.evaluate('richChars(selectedObj()).every(s=>s.fontSize===20&&s.color==="#cc0000")')
  # Test actual inspector change handlers and unlocked aspect persistence.
  page.evaluate('''()=>{const o={id:uid(),type:'rect',x:30,y:30,w:100,h:50,color:'#778899',fill:'#778899',opacity:1,rotation:0};objects=[o];selectOnly(o.id);render()}''')
  def change(id,v):page.locator('#'+id).evaluate('(el,v)=>{el.value=v;el.dispatchEvent(new Event("change",{bubbles:true}))}',str(v))
  change('propW',200);assert page.evaluate('selectedObj().w===200&&selectedObj().h===100')
  page.locator('#ui1392AspectLock').evaluate('(el)=>el.click()');change('propW',150);assert page.evaluate('selectedObj().w===150&&selectedObj().h===100');assert not page.locator('#ui1392AspectLock').is_checked()
  change('propH',75);assert page.evaluate('selectedObj().w===150&&selectedObj().h===75')
  page.evaluate('setTool("box")');page.keyboard.press('Escape');assert page.evaluate('activeTool==="select"&&selectedIds.size===1')
  page.evaluate('''()=>{const a={id:uid(),type:'rect',x:0,y:0,w:50,h:30,color:'#778899',fill:'#778899',groupId:'gtest',opacity:1},c={...a,id:uid(),x:60};const o={id:uid(),type:'symbol',name:'test icon',x:30,y:30,w:110,h:30,sourceW:110,sourceH:30,children:[a,c],opacity:1,rotation:0};objects=[o];selectOnly(o.id);render()}''')
  change('symbolWidth',160);assert page.evaluate('selectedObj().w===160&&selectedObj().h===30')
  page.evaluate('openIconWorkspace(selectedObj().id);enterGroupEdit("gtest",objects[0].id);transact(()=>{objects[0].color="#cc3300"})');page.keyboard.press('Escape');assert page.evaluate('!!iconWorkspace&&!activeGroupEditId&&objects[0].color==="#cc3300"')
  page.evaluate('closeIconWorkspace(true)');assert page.evaluate('!iconWorkspace&&selectedObj().children[0].color==="#cc3300"')
  assert not errors,errors
  print(name+': PASS',flush=True);page.close()
 b.close()
