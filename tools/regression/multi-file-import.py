"""Multi-file picker, drop, library-only import, geometry, undo and stale context regression."""
from pathlib import Path
import sys, os, re, tempfile, subprocess, base64
from PIL import Image
from playwright.sync_api import sync_playwright
html=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[2] / 'SCiFi-Studio.html'
s=html.read_text()
with tempfile.TemporaryDirectory() as d:
 root=Path(d)
 scripts=re.findall(r'<script(?:\s[^>]*)?>([\s\S]*?)</script>',s)
 for i,js in enumerate(scripts):
  f=root/f'{i}.js';f.write_text(js);subprocess.run(['node','--check',str(f)],check=True)
 print(f'{len(scripts)} scripts syntax checked',flush=True)
 files=[]
 for name,size,fmt,color in [('wide.png',(180,60),'PNG','#cc6677'),('tall.jpg',(60,180),'JPEG','#4477aa'),('square.webp',(100,100),'WEBP','#228833'),('microscopy.tif',(80,60),'TIFF','#ddcc77')]:
  f=root/name;Image.new('RGB',size,color).save(f,fmt);files.append(f)
 bad=root/'broken.png';bad.write_bytes(b'not an image')
 svg=root/'vector.svg';svg.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 20"><rect width="40" height="20" fill="red"/></svg>')
 payload=[dict(name=f.name,mime=m,data=base64.b64encode(f.read_bytes()).decode()) for f,m in zip([*files,bad,svg],['image/png','image/jpeg','image/webp','image/tiff','image/png','image/svg+xml'])]
 with sync_playwright() as pw:
  browser=pw.chromium.launch(headless=True,executable_path=os.environ.get('CHROMIUM_PATH'),args=['--no-sandbox'])
  for name,size in [('desktop',dict(width=1440,height=1000)),('mobile',dict(width=390,height=844))]:
   p=browser.new_page(viewport=size,has_touch=name=='mobile');errors=[];p.on('pageerror',lambda e: errors.append(str(e)));p.set_content(s,wait_until='domcontentloaded',timeout=30000)
   assert p.evaluate('assets.length')==910,errors
   p.evaluate('''()=>{setZoom(1);nx207CenterPage();window.initialCount=objects.length;window.initialUndo=undos.length;window.initialCustom=customAssets.length;}''')
   # Exercise actual native file input via file chooser event (even for detached inputs).
   with p.expect_file_chooser() as fc:
    p.locator('#uiCropImportMobile' if name=='mobile' else '#uiCropImport').evaluate('el=>el.click()')
   chooser=fc.value;assert chooser.is_multiple()
   chooser.set_files([str(f) for f in [*files,bad]])
   p.wait_for_function('!ui147ImportBusy && objects.length===initialCount+4',timeout=30000)
   info=p.evaluate('''()=>{const a=objects.slice(initialCount),r=ui147ImageRegion();return {size:a.map(o=>[o.w/o.h,byId[o.type].width/byId[o.type].height]),selected:selectedIds.size,assets:customAssets.length-initialCustom,history:undos.length-initialUndo,overlap:a.some((o,i)=>a.slice(i+1).some(b=>o.x<b.x+b.w-1e-7&&o.x+o.w>b.x+1e-7&&o.y<b.y+b.h-1e-7&&o.y+o.h>b.y+1e-7)),inside:a.every(o=>o.x>=r.left-1e-6&&o.y>=r.top-1e-6&&o.x+o.w<=r.right+1e-6&&o.y+o.h<=r.bottom+1e-6)}}''')
   print(name,info,flush=True)
   assert info['assets']==4 and info['selected']==4 and info['history']==1 and not info['overlap'] and info['inside'],info
   assert all(abs(a-b)<1e-9 for a,b in info['size'])
   # Undo removes the entire placement (library assets remain reusable), then redo.
   p.evaluate('undo()');assert p.evaluate('objects.length===initialCount && customAssets.length===initialCustom+4')
   p.evaluate('redo()');assert p.evaluate('objects.length===initialCount+4')
   p.evaluate('''async()=>{const d=structuredClone(currentProjectData());await loadProjectData(d)}''')
   assert p.evaluate('objects.length===initialCount+4 && customAssets.length===initialCustom+4')
   # Stage drop inserts every valid file, including SVG, without replacing existing objects.
   p.evaluate('''async payload=>{const make=f=>new File([Uint8Array.from(atob(f.data),c=>c.charCodeAt(0))],f.name,{type:f.mime});window.make147Files=()=>payload.map(make);window.beforeDrop=objects.length;const dt=new DataTransfer();for(const f of [make(payload[0]),make(payload[5])])dt.items.add(f);const r=stage.getBoundingClientRect();stage.dispatchEvent(new DragEvent('drop',{bubbles:true,cancelable:true,dataTransfer:dt,clientX:r.left+r.width/2,clientY:r.top+r.height/2}));}''',payload)
   p.wait_for_function('!ui147ImportBusy && objects.length===beforeDrop+2')
   assert p.evaluate('selectedIds.size===2 && objects.slice(-2).some(o=>byId[o.type].kind==="svg")')
   # Library upload is still library-only, picker accepts SVG and raster via existing control.
   p.evaluate('window.beforeLibrary=objects.length;window.beforeAssets=customAssets.length')
   p.locator('#uploadIconFile').set_input_files([str(files[0]),str(svg)])
   p.wait_for_function('!ui147ImportBusy && customAssets.length===beforeAssets+2')
   assert p.evaluate('objects.length===beforeLibrary')
   # Single-file picker remains supported; a failed batch adds nothing.
   assert p.evaluate('''async()=>{const n=objects.length,r=await importIconFiles([make147Files()[1]],null,{place:true,rasterOnly:true});return r.imported===1&&objects.length===n+1&&selectedIds.size===1}''')
   assert p.evaluate('''async()=>{const n=objects.length,c=customAssets.length,r=await importIconFiles([make147Files()[4]],null,{place:true});return r.imported===0&&objects.length===n&&customAssets.length===c}''')
   # Reject import if the page changed while decoding; no assets or objects committed.
   assert p.evaluate('''async()=>{const n=customAssets.length,orig=readCustomIcon;let go;readCustomIcon=async f=>{await new Promise(r=>go=r);return orig(f)};try{const promise=importIconFiles([make147Files()[0]],null,{place:true});appendPage(false);const count=objects.length;go();const r=await promise;return r.imported===0&&customAssets.length===n&&objects.length===count}finally{readCustomIcon=orig}}''')
   # Geometry for dense batches and narrow viewports remains bounded and non-overlapping.
   assert p.evaluate('''()=>{const r={left:35,top:50,right:105,bottom:260},a=Array.from({length:30},(_,i)=>({width:i%2?200:40,height:i%2?40:200})),p=ui147ImageLayout(a,{x:999,y:-100},r);return p.every(o=>o.x>=r.left-1e-6&&o.y>=r.top-1e-6&&o.x+o.w<=r.right+1e-6&&o.y+o.h<=r.bottom+1e-6)&&!p.some((o,i)=>p.slice(i+1).some(b=>o.x<b.x+b.w-1e-7&&o.x+o.w>b.x+1e-7&&o.y<b.y+b.h-1e-7&&o.y+o.h>b.y+1e-7))}''')
   assert not errors,errors
   print(name+': PASS — native picker, PNG/JPEG/WebP/TIFF, invalid files, multi-drop, library-only import, geometry, undo/redo, save/reload and context safety',flush=True);p.close()
  browser.close()
