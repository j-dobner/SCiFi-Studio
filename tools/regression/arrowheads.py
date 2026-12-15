from pathlib import Path
from playwright.sync_api import sync_playwright
import os,sys,math,json
ROOT=Path(__file__).parent
HTML=Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).resolve().parents[2]/'SCiFi-Studio.html').read_text()
OLD=ROOT/'SCiFi-Studio-v26.13.9.14-dev.html'
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),headless=True,args=['--no-sandbox'])
    for name,size in [('desktop',{'width':1440,'height':1000}),('mobile-sized',{'width':390,'height':844})]:
        page=browser.new_page(viewport=size,has_touch=name=='mobile-sized');errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.set_content(HTML,wait_until='domcontentloaded',timeout=60000)
        assert page.evaluate('assets.length')==910,errors
        result=page.evaluate('''()=>{
            const arrow=(len,sw,headSize,start='none',end='open')=>({...line(100,50,100+len,50,'#30445f',sw),startHead:start,endHead:end,...(headSize==null?{}:{headSize})});
            const checks=[];
            for(const len of [.1,1,5,20,100,200])for(const sw of [.1,1,3,12,35])for(const hs of [null,.1,1,9,40])for(const start of ['none','open','triangle','diamond','circle']){
              const o=arrow(len,sw,hs,start),m=scifiMarkerMetrics(o,'end'),a=scifiMarkerMetrics(o,'start'),before=JSON.stringify(o);
              const d=scifiVisibleArrowShaft(o),p=d.match(/[-+]?(?:\\d*\\.)?\\d+(?:e[-+]?\\d+)?/gi).map(Number);
              if(!(p.length===4&&p.every(Number.isFinite)&&p[0]<=p[2]+1e-8&&p[2]<o.x2&&m.sw>0&&m.wing>0&&m.trim>0))throw Error(JSON.stringify({o,m,d}));
              const el=document.createElementNS('http://www.w3.org/2000/svg','svg');el.innerHTML=renderObject(o,true);const shaft=el.querySelector('g > path'),head=el.querySelector('g > g:last-child > path');
              if(!head||shaft.getAttribute('stroke-linecap')!=='butt'||+shaft.getAttribute('stroke-width')!==+head.getAttribute('stroke-width')||head.getAttribute('stroke-linejoin')!=='miter'||JSON.stringify(o)!==before)throw Error('style or data mismatch');
              const outerTip=-m.apex+m.sw/(2*Math.sin(Math.atan2(.57,.9)));if(Math.abs(outerTip)>1e-8)throw Error('tip displaced');checks.push(1);
            }
            const plain=arrow(3,12,null,'none','none');if(scifiArrowStroke(plain)!==12||!renderObject(plain,true).includes('stroke-linecap="round"'))throw Error('plain line changed');
            return checks.length;
        }''')
        print(name,'geometry cases',result,flush=True)
        r=page.evaluate('''async()=>{const a=line(80,40,80,180,'#30445f',15);a.endHead='open';a.headSize=48;objects=[a];selectOnly(a.id);render();const saved=JSON.parse(JSON.stringify(currentProjectData()));await loadProjectData(saved);const o=objects[0];return {head:o.headSize,stroke:o.strokeWidth,x:o.x2,y:o.y2,markup:renderObject(o,true).includes('stroke-linejoin="miter"')}}''')
        assert r=={'head':48,'stroke':15,'x':80,'y':180,'markup':True},r
        assert not errors,errors
        if name=='desktop':
            def sample(p):return p.evaluate('''()=>{const make=(x,y,x2,y2,sw,headSize,start='none',end='open')=>({...line(x,y,x2,y2,'#30445f',sw),startHead:start,endHead:end,...(headSize==null?{}:{headSize})});return [make(90,15,90,145,22,80),make(190,25,190,145,12,null),make(255,60,345,60,8,null,'open'),make(265,120,315,120,12,16),make(365,120,405,120,5,15,'open','triangle')].map(o=>renderObject(o,true)).join('')}''')
            new=sample(page)
            if OLD.exists():
                prev=browser.new_page();prev.set_content(OLD.read_text(),wait_until='domcontentloaded',timeout=60000);old=sample(prev);prev.close()
                svg='<svg xmlns="http://www.w3.org/2000/svg" width="880" height="210" viewBox="0 0 880 210"><rect width="880" height="210" fill="white"/><g fill="#30445f" font-family="Arial" font-size="16" font-weight="bold"><text x="20" y="23">Before</text><text x="460" y="23">Corrected</text></g><path d="M440 10V200" stroke="#d6dbe0"/><g transform="translate(0 35)">'+old+'</g><g transform="translate(440 35)">'+new+'</g></svg>'
                (ROOT/'SCiFi-arrowhead-comparison.svg').write_text(svg)
                demo=browser.new_page(viewport={'width':880,'height':210});demo.set_content('<body style="margin:0">'+svg+'</body>');demo.locator('svg').screenshot(path=str(ROOT/'SCiFi-arrowhead-comparison.png'));demo.close()
        page.close()
    browser.close()
