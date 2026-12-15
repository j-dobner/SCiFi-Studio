from pathlib import Path
from playwright.sync_api import sync_playwright
import os
ROOT=Path(__file__).parent
HTML=(Path(__file__).resolve().parents[2]/'SCiFi-Studio.html').read_text()
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None,headless=True,args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(HTML,wait_until='domcontentloaded',timeout=60000)
    print('startup',page.evaluate('assets.length'),errors,flush=True)
    assert page.evaluate('assets.length')==910 and not errors
    print('large figure',page.evaluate('''()=>{const t=performance.now();objects=Array.from({length:6000},(_,i)=>({id:uid(),type:'path',x:10+(i%100)*8,y:10+Math.floor(i/100)*8,w:4,h:4,rotation:0,opacity:.6,color:'#555555',fillColor:'#555555',strokeColor:'none',strokeWidth:0,closed:true,nodes:[{x:0,y:0},{x:4,y:0},{x:4,y:4},{x:0,y:4}]}));selection([]);render();return {count:objects.length,roots:stage.querySelector('#nxArtwork').children.length,footer:$('#objectCount').textContent,ms:Math.round(performance.now()-t)}}'''),flush=True)
    assert page.evaluate('objects.length===6000&&stage.querySelector("#nxArtwork").children.length===6000')
    assert 'Large figure' in page.locator('#objectCount').inner_text()
    r=page.evaluate('''()=>{let t=performance.now();selection(objects.map(o=>o.id));render();let selectMs=Math.round(performance.now()-t);let first=objects[0].x;transact(()=>{for(const o of selectedObjs())o.x+=1});undo();let ok=objects.length===6000&&objects[0].x===first;return {selected:selectedIds.size,selectMs,undo:ok}}''');print('selection and undo',r,flush=True);assert r['undo'] and r['selected']==6000
    r=page.evaluate('''async()=>{const before=objects.map(o=>[o.x,o.y,o.nodes.length]);const data=JSON.parse(JSON.stringify(currentProjectData()));await loadProjectData(data);return {count:objects.length,match:objects.every((o,i)=>o.x===before[i][0]&&o.y===before[i][1]&&o.nodes.length===before[i][2])}}''');print('roundtrip',r,flush=True);assert r['count']==6000 and r['match']
    print('append',page.evaluate('''()=>{const data={app:'SCiFi',canvas:{width:1000,height:640},pages:[{name:'Large converted PDF',elements:structuredClone(objects)}],customIcons:[]};const validated=ui131PDFValidateJSON(data);ui131PDFAppend(validated);return {pages:pages.length,count:objects.length}}'''),flush=True)
    assert page.evaluate('objects.length')==6000
    r=page.evaluate('''()=>{selectAll();copySelected();const copied=internalClipboard.elements.length;appendPage(false);const ok=pasteSelected(internalClipboard);return {copied,ok,count:objects.length}}''');print('clipboard',r,flush=True);assert r['ok'] and r['count']==6000
    r=page.evaluate('''async()=>{const old=objects;const test=Array(SCIFI_PAGE_OBJECT_LIMIT+1).fill(objects[0]);let rejected=false;try{await loadProjectData({app:'SCiFi',canvas:{width:1000,height:640},pages:[{elements:test}]})}catch(e){rejected=e.message.includes('50,000')}let boundary=true;try{ui142CheckTree(test.slice(0,-1))}catch(e){boundary=false}return {rejected,boundary,unchanged:old===objects}}''');print('limit checks',r,flush=True);assert all(r.values())
    # Exercise the native PDF operator converter above the old limit, not just JSON append.
    r=page.evaluate('''async()=>{const OPS={rectangle:1,fill:2};const run=async seq=>{const fnArray=[],argsArray=[];for(const [k,...a] of seq){OPS[k]??=Object.keys(OPS).length+1;fnArray.push(OPS[k]);argsArray.push(a)}return ui13PDFEditable({getOperatorList:async()=>({fnArray,argsArray}),getAnnotations:async()=>[],getTextContent:async()=>({items:[],styles:{}})},{OPS},{width:1000,height:640,scale:1,transform:[1,0,0,1,0,0]})};const seq=[];for(let i=0;i<6000;i++)seq.push(['rectangle',10+i%100*8,10+Math.floor(i/100)*8,4,4],['fill']);const result=await run(seq);const grp={bbox:[0,0,1000,640],isolated:true,knockout:false};const group=await run([['setGState',[['ca',.4],['CA',.4]]],['beginGroup',grp],['paintFormXObjectBegin',null,null],...seq.slice(0,5000),['paintFormXObjectEnd'],['endGroup',grp]]);const o=group.elements[0];return {converted:result.elements.length,groupCount:group.elements.length,groupParts:o.children.length,cleanedParts:nxCleanChildren(o.children).length}}''');print('native PDF operators',r,flush=True);assert r=={'converted':6000,'groupCount':1,'groupParts':2500,'cleanedParts':2500}
    assert not errors,errors
    page.close()
    # Separate boundary test: lightweight native rectangles, not 50,000 complex PDF paths.
    page=browser.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(HTML,wait_until='domcontentloaded',timeout=60000)
    print('50k boundary',page.evaluate('''()=>{const t=performance.now();objects=Array.from({length:50000},(_,i)=>({id:'capacity-'+i,type:'rect',x:(i%250)*3,y:Math.floor(i/250)*3,w:2,h:2,fill:'#4777df',color:'#4777df',strokeColor:'none',strokeWidth:0,rotation:0,opacity:1}));selection([]);render();return {count:objects.length,roots:stage.querySelector('#nxArtwork').children.length,ms:Math.round(performance.now()-t),status:$('#objectCount').textContent}}'''),flush=True)
    assert page.evaluate('objects.length===50000&&stage.querySelector("#nxArtwork").children.length===50000')
    print('boundary duplicate',page.evaluate('''()=>{selectOnly(objects[0].id);duplicate();return objects.length}'''),flush=True)
    assert page.evaluate('objects.length')==50000
    assert not errors,errors
    page.close()
    page=browser.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(HTML,wait_until='domcontentloaded',timeout=60000)
    assert page.evaluate('assets.length')==910 and not errors
    print('mobile startup OK',flush=True)
    browser.close()
