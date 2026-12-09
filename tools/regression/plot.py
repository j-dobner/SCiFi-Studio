"""Targeted Chromium regression of the SCiFi plot builder (local HTML)."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys, json, os
html=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[2] / 'SCiFi-Studio.html'
with sync_playwright() as p:
    exe=os.environ.get('CHROMIUM_PATH') or None
    browser=p.chromium.launch(headless=True,executable_path=exe,args=['--no-sandbox'])
    for name,viewport in [('desktop',{'width':1440,'height':1000}),('mobile-sized',{'width':390,'height':844})]:
        page=browser.new_page(viewport=viewport,has_touch=name=='mobile-sized')
        errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
        page.set_content(html.read_text(),wait_until='domcontentloaded',timeout=30000)
        assert page.evaluate('assets.length')==910
        # Open through the actual toolbar button, even if its category is collapsed.
        page.locator('#plotBtn').evaluate('(el)=>el.click()')
        preview=page.locator('#plotLivePreview svg')
        assert preview.count()==1
        assert not page.locator('#plotAdvanced').evaluate('(el)=>el.open')
        assert not page.locator('#ui138BarColors').evaluate('(el)=>el.open')
        first=preview.inner_html();page.locator('#plotRegenerate').click();assert preview.inner_html()!=first
        page.locator('#plotSamples').fill('1');page.locator('#plotPoints').fill('4');page.locator('#plotObservations').fill('12')
        for id in ['plotShowTitle','plotShowLegend','plotShowLabels']:
            page.locator('#'+id).uncheck()
        page.locator('#plotPointsVisible').check()
        assert preview.locator('circle.plot-observation').count()==48
        page.locator('#plotAdvanced summary').click();page.locator('#plotShowGrid').uncheck();page.locator('#plotTransparent').check()
        page.locator('#plotErrorBars').select_option('none')
        page.locator('#ui138BarColors summary').click()
        page.locator('#ui138ColorMode').select_option('category')
        for i,col in enumerate(['#a0a4a5','#e95358','#629fc9','#85bd70']):
            page.locator('#ui138BarSwatches input').nth(i).evaluate('(el,v)=>{el.value=v;el.dispatchEvent(new Event("input",{bubbles:true}))}',col)
        def change(id,value,attr=None):
            before=preview.inner_html();page.locator('#'+id).fill(str(value));assert preview.inner_html()!=before,id
            if attr:assert attr in preview.inner_html(),id
        change('ui139PointSize',3.3,'r="3.3"');change('ui139PointOpacity',65,'opacity="0.65"')
        change('ui139PointJitter',45);change('ui139BarWidth',65);change('ui139BarGap',2);change('ui139BarOpacity',70,'fill-opacity="0.7"');change('ui139BarStrokeWidth',1.8,'stroke-width="1.8"');change('ui139OutlineOpacity',80,'stroke-opacity="0.8"');change('ui139AxisWidth',2.4,'stroke-width="2.4"')
        page.locator('#ui139PointLayout').select_option('centered');xs=preview.locator('circle.plot-observation').evaluate_all('(els)=>els.map(e=>e.getAttribute("cx"))');assert len(set(xs))==4
        page.locator('#ui139PointLayout').select_option('beeswarm');xs=preview.locator('circle.plot-observation').evaluate_all('(els)=>els.map(e=>e.getAttribute("cx"))');assert len(set(xs))>4
        page.locator('#ui139PointLayout').select_option('jitter');xs=preview.locator('circle.plot-observation').evaluate_all('(els)=>els.map(e=>e.getAttribute("cx"))');assert len(set(xs))>4
        for id,color in [('ui139PointColor','#151515'),('ui139BarStrokeColor','#113355'),('ui139AxisColor','#000000')]:
            before=preview.inner_html();page.locator('#'+id).evaluate('(el,v)=>{el.value=v;el.dispatchEvent(new Event("change",{bubbles:true}))}',color);assert color in preview.inner_html() and before!=preview.inner_html(),id
        change('ui139YMargin',80);change('ui139YMargin',15)
        before=preview.inner_html();page.locator('#plotRegenerate').click();assert before!=preview.inner_html()
        # Styling does not change underlying random data.
        ys=preview.locator('circle.plot-observation').evaluate_all('(els)=>els.map(e=>e.getAttribute("cy"))');page.locator('#ui139PointOpacity').fill('95');assert ys==preview.locator('circle.plot-observation').evaluate_all('(els)=>els.map(e=>e.getAttribute("cy"))')
        # Every family previews on first switch, and bar styles survive switching.
        for kind in ['line','area','scatter','density','ridge','histogram','box','violin','pie','donut','heatmap','qpcr','melt','bar']:
            page.locator('#plotType').select_option(kind);assert preview.count()==1 and len(preview.inner_html())>100,kind
        assert page.locator('#ui139PointSize').input_value()=='3.3'
        assert not page.locator('#ui138BarColors').evaluate('(el)=>el.open')
        page.locator('#plotApply').click();assert page.locator('#modalOverlay').evaluate('(el)=>el.classList.contains("hidden")')
        assert page.evaluate('objects.filter(o=>o.type==="plot").length')==1
        obj=page.evaluate('structuredClone(objects.find(o=>o.type==="plot"))')
        assert obj['plot']['pointSize']==3.3 and obj['plot']['pointColor']=='#151515'
        assert 'plot-observation' in page.evaluate('svgDocument(true)')
        page.evaluate('id=>plotBuilder(id)',obj['id']);assert preview.count()==1
        page.locator('#ui138BarColors summary').click();page.locator('#ui139PointSize').fill('4.0');page.locator('#plotApply').click();assert page.evaluate('objects.find(o=>o.type==="plot").plot.pointSize')==4
        project=page.evaluate('currentProjectData()');page.evaluate('async d=>await loadProjectData(d)',project);assert page.evaluate('objects.find(o=>o.type==="plot").plot.pointSize')==4
        assert not errors,errors
        print(name+': PASS — startup, immediate preview, accordions, regenerate, all 14 chart families, bar and point styling controls, insert/update, SVG and JSON roundtrip, 910 assets')
        page.close()
    browser.close()
