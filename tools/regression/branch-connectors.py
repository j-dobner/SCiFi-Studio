from pathlib import Path
from playwright.sync_api import sync_playwright
import os,sys,math
HTML=Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).resolve().parents[2] / 'SCiFi-Studio.html').read_text()
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None,headless=True,args=['--no-sandbox'])
    for name,size in [('desktop',{'width':1440,'height':1000}),('mobile-sized',{'width':390,'height':844})]:
        page=browser.new_page(viewport=size,has_touch=name=='mobile-sized');errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.set_content(HTML,wait_until='domcontentloaded',timeout=60000)
        assert page.evaluate('assets.length')==910,errors
        # Invoke actual drawing completion handler at 8 design px, below the previous 30 px minimum.
        r=page.evaluate('''()=>{objects=[];selectOnly(null);setTool('multiArrow');scifiBranchOptions={...scifiBranchOptions,length:3,headSize:1,stroke:.4,count:3};const start={x:100,y:100},end={x:108,y:100};const p=new DOMPoint(end.x,end.y).matrixTransform(stage.getScreenCTM());pointer={kind:'drawMultiArrow',start,moved:true,before:snapshot()};arrowDraft={x:100,y:100,x2:108,y2:100};handleUp({type:'pointerup',clientX:p.x,clientY:p.y,shiftKey:false,ctrlKey:true,metaKey:false,pointerId:1});setTool('select');render();return {count:objects.length,selected:selectedIds.size,len:objects[0]&&Math.hypot(objects[0].x2-objects[0].x,objects[0].y2-objects[0].y),grouped:objects.every(o=>o.groupId&&o.groupId===objects[0].groupId)}}''')
        print(name,'draw',r,errors,flush=True);assert r['count']==4 and r['selected']==4 and r['grouped'] and abs(r['len']-8)<.01
        def change(id,v):page.locator('#'+id).evaluate('(el,v)=>{el.value=v;el.dispatchEvent(new Event("change",{bubbles:true}))}',str(v))
        def click(id):page.locator('#'+id).evaluate('(el)=>el.click()')
        def check(count,trunk_len,branch_len):
            v=page.evaluate('''()=>{scifiSyncJunctions(objects);const t=objects.find(o=>o.branchCount),bs=objects.filter(o=>o.branchTrunkId===t.id);return {count:bs.length,selected:selectedIds.size,len:Math.hypot(t.x2-t.x,t.y2-t.y),lengths:bs.map(o=>Math.hypot(o.x2-o.x,o.y2-o.y)),starts:bs.map(o=>o.attachStart.t),joined:bs.every(o=>{const p=scifiTrunkPoint(t,o.attachStart.t);return Math.hypot(p.x-o.x,p.y-o.y)<.002})}}''');print(name,'geometry',v,flush=True);assert v['count']==count and abs(v['len']-trunk_len)<.01 and all(abs(x-branch_len)<.01 for x in v['lengths']) and v['joined'];return v
        check(3,8,3)
        change('ui143TrunkLen',4);change('ui143BranchLen',.5);change('ui143HeadSize',.2);change('ui143Stroke',.2);change('ui143Color','#cc3311');change('ui143Dash','dashed');change('ui143Count',5)
        check(5,4,.5)
        change('ui143From',20);change('ui143To',80);v=check(5,4,.5);assert abs(v['starts'][0]-.2)<1e-6 and abs(v['starts'][-1]-.8)<1e-6
        assert page.evaluate('objects.every(o=>o.color==="#cc3311"&&o.strokeWidth===.2&&o.dashStyle==="dashed")')
        change('ui143Scale',200);click('ui143ScaleApply');check(5,8,1)
        assert page.evaluate('objects.every(o=>o.strokeWidth===.4)&&objects.filter(o=>o.branchTrunkId).every(o=>o.headSize===.4)')
        # Whole network rotation must rotate branch tips and remain stable on redraw.
        assert page.evaluate('''()=>{const before=new Map(objects.map(o=>[o.id,structuredClone(o)])),cx=100,cy=100,a=Math.PI*.7;rotateSelectionSnapshot(before,cx,cy,a);const targets=objects.map(o=>[o.x2,o.y2]);scifiSyncJunctions(objects);render();return objects.every((o,i)=>Math.hypot(o.x2-targets[i][0],o.y2-targets[i][1])<.002)}''')
        # Independent selection and custom vector retained during shared changes; reset available.
        branch=page.evaluate('objects.find(o=>o.branchTrunkId).id');change('ui143Part',branch)
        assert page.evaluate('selectedIds.size===1&&!!activeGroupEditId')
        page.evaluate('''()=>{const o=selectedObj();o.userAdjusted=true;o.x2=o.x+1.5;o.y2=o.y+2;render()}''')
        change('ui143BranchLen',2);assert page.evaluate('Math.abs(Math.hypot(selectedObj().x2-selectedObj().x,selectedObj().y2-selectedObj().y)-2.5)<.01')
        click('ui143Reset');click('ui143Whole');check(5,8,2)
        # Exercise the actual group-resize pointer handler with a larger connector.
        change('ui143TrunkLen',80);change('ui143BranchLen',20)
        r=page.evaluate('''()=>{const old=objects.map(o=>structuredClone(o)),g=ui143GroupBounds(old),p={x:g.right,y:g.bottom};const target={x:p.x+(g.right-g.left)*.5,y:p.y+(g.bottom-g.top)*.5},screen=new DOMPoint(target.x,target.y).matrixTransform(stage.getScreenCTM());pointer={kind:'group-resize',handle:'se',start:p,before:snapshot(),originals:new Map(old.map(o=>[o.id,o])),group:g};handleMove({clientX:screen.x,clientY:screen.y,shiftKey:false,altKey:false,ctrlKey:true,metaKey:false,pointerType:'mouse'});const trunk=objects.find(o=>o.branchCount),lens=objects.filter(o=>o.branchTrunkId).map(o=>Math.hypot(o.x2-o.x,o.y2-o.y));pointer=null;render();return {len:Math.hypot(trunk.x2-trunk.x,trunk.y2-trunk.y),lens}}''');print(name,'group resize',r,flush=True);assert abs(r['len']-120)<.02 and all(abs(v-30)<.02 for v in r['lens'])
        # Previously ungrouped connectors can be grouped explicitly without modifying geometry.
        page.evaluate('''()=>{for(const o of objects)delete o.groupId;const t=objects.find(o=>o.branchCount);selectOnly(t.id);render()}''');click('ui143Group');assert page.evaluate('selectedIds.size===6&&objects.every(o=>o.groupId===objects[0].groupId)')
        # Copy/paste, saved project load and undo retain group membership and topology.
        r=page.evaluate('''async()=>{copySelected();const copied=internalClipboard.elements.length;const orig=objects.length;pasteSelected(internalClipboard);const p=objects.length;const groups=new Set(objects.map(o=>o.groupId)).size;undo();const u=objects.length;const data=JSON.parse(JSON.stringify(currentProjectData()));await loadProjectData(data);const t=objects.find(o=>o.branchCount);return {copied,p,groups,u,loaded:objects.length,head:t.branchHeadSize,from:t.branchFrom,valid:objects.filter(o=>o.branchTrunkId).every(o=>o.branchTrunkId===t.id&&o.groupId===t.groupId)}}''')
        print(name,'roundtrip',r,errors,flush=True);assert r['copied']==6 and r['p']==12 and r['groups']==2 and r['u']==6 and r['loaded']==6 and r['valid'] and r['head']==.4 and r['from']==.2
        assert not errors,errors
        page.close()
    browser.close()
