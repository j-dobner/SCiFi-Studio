from pathlib import Path
import re, subprocess, tempfile, os
from playwright.sync_api import sync_playwright
root=Path(__file__).parent
s=(Path(__file__).resolve().parents[2]/'SCiFi-Studio.html').read_text()
with tempfile.TemporaryDirectory() as d:
 for i,script in enumerate(re.findall(r'<script(?:\s[^>]*)?>([\s\S]*?)</script>',s)):
  f=Path(d)/f'{i}.js';f.write_text(script);subprocess.run(['node','--check',str(f)],check=True)
print('Syntax passed',flush=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(headless=True,executable_path=os.environ.get('CHROMIUM_PATH') or None,args=['--no-sandbox'])
 for name,size in [('desktop',dict(width=1440,height=1000)),('mobile',dict(width=390,height=844))]:
  p=b.new_page(viewport=size);errors=[];p.on('pageerror',lambda e: errors.append(str(e)));p.set_content(s,wait_until='domcontentloaded',timeout=30000)
  assert p.evaluate('assets.length')==910,errors
  p.evaluate('''()=>{objects=[];const o=makeShape('ellipse',85,125,30,40);objects.push(o);selectOnly(o.id);render();stage.focus()}''')
  p.keyboard.press('Control+c');assert p.evaluate('internalClipboard.elements.length')==1
  p.evaluate('appendPage(false);stage.focus()');p.keyboard.press('Control+v');assert p.evaluate('objects.map(o=>[o.x,o.y])')==[[85,125]],errors
  p.keyboard.press('Control+v');assert p.evaluate('objects.map(o=>[o.x,o.y])')==[[85,125],[109,149]]
  p.evaluate('appendPage(false);appendPage(false);stage.focus()');p.keyboard.press('Control+v');assert p.evaluate('objects[0].x===85&&objects[0].y===125')
  p.evaluate('''()=>{window.confirm=()=>true;const bs=[...document.querySelectorAll('#pageStrip [data-page]')];bs[0].dispatchEvent(new MouseEvent('click',{ctrlKey:true,bubbles:true}));bs[1].dispatchEvent(new MouseEvent('click',{shiftKey:true,bubbles:true}));}''')
  assert p.evaluate('ui141Pages.size')==2
  p.evaluate('document.querySelector("#deletePageBtn").click()');assert p.evaluate('pages.length')==2 and p.evaluate('objects.length')==1,(p.evaluate('[pages.length,objects.length,activePageId,[...ui141Pages]]'),errors)
  p.evaluate('''()=>{for(const q of pages)ui141Pages.add(q.id);ui141PagePaint();removeCurrentPage()}''');assert p.evaluate('pages.length')==2
  p.evaluate('ui141ClearPages();renderPages()')
  print(name,'clipboard and pages passed',flush=True)
  result=p.evaluate('''async()=>{const viewport={width:200,height:200,scale:1,transform:[1,0,0,1,0,0]},OPS={};const run=async seq=>{const fnArray=[],argsArray=[];for(const [k,...a] of seq){OPS[k]??=Object.keys(OPS).length+1;fnArray.push(OPS[k]);argsArray.push(a)}return ui13PDFEditable({getOperatorList:async()=>({fnArray,argsArray}),getAnnotations:async()=>[],getTextContent:async()=>({items:[],styles:{}})},{OPS},viewport)};const ring=[['rectangle',20,20,80,80],['rectangle',40,40,40,40]];const nonzero=(await run([...ring,['fill']])).elements[0],even=(await run([...ring,['eoFill']])).elements[0];const mixed=(await run([['moveTo',10,10],['lineTo',40,10],['lineTo',40,40],['moveTo',50,50],['lineTo',80,80],['fillStroke']])).elements[0];const grp={bbox:[0,0,200,200],isolated:true,knockout:false};const group=(await run([['setGState',[['ca',.4],['CA',.4]]],['beginGroup',grp],['paintFormXObjectBegin',null,null],['setFillRGBColor','#ff0000'],['rectangle',20,20,60,60],['fill'],['setFillRGBColor','#0000ff'],['rectangle',40,40,60,60],['fill'],['paintFormXObjectEnd'],['endGroup',grp]])).elements[0];const a={name:'test PDF',canvas:{width:200,height:200},pages:[{name:'page',sourceWidth:200,sourceHeight:200,background:'#ffffff',elements:[nonzero,even,mixed,group]}],customIcons:[]};ui131PDFAppend(a);return {nonzero:renderObject(nonzero,true),even:renderObject(even,true),mixed:mixed,group,markup:renderObject(group,true),count:objects.length}}''')
  assert 'fill-rule="nonzero"' in result['nonzero'],result['nonzero'][:500]
  assert 'fill-rule="evenodd"' in result['even']
  assert result['mixed']['pdfContourClosed']==[False] and not result['mixed']['closed']
  assert result['group']['type']=='symbol' and result['group']['opacity']==.4 and len(result['group']['children'])==2 and result['count']==4
  assert 'opacity="0.4"' in result['markup'],result['markup'][:300]
  p.evaluate('''async()=>{const d=currentProjectData();await loadProjectData(d)}''')
  assert p.evaluate('objects.some(o=>o.type==="symbol"&&o.children.length===2&&o.opacity===.4)')
  assert p.evaluate('objects.some(o=>o.pdfFillRule==="nonzero"&&o.otherContours.length===1)')
  assert not errors,errors
  print(name,'PDF compound and group opacity passed',flush=True);p.close()
 b.close()
