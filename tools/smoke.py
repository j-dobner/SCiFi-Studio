"""Chromium smoke test of both public editor entry points."""
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[1]

def expose_tool(page, control):
    """Expose the native control in its workflow category."""
    target = page.locator("#" + control)
    section = target.evaluate("(el) => el.closest('[data-tools-category]')?.dataset.toolsCategory || ''")
    if section and section != "select" and not target.is_visible():
        tab = page.locator("#uiToolsTab-" + section)
        assert tab.get_attribute("aria-expanded") == "false"
        tab.click()
        assert tab.get_attribute("aria-expanded") == "true"
    return target

def click_tool(page, control):
    expose_tool(page, control).click()

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    for name in ("index.html", "SCiFi-Studio.html"):
        page = browser.new_page()
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto((ROOT / name).as_uri())
        page.wait_for_selector("[data-asset]")
        assert page.evaluate("assets.length") == 910
        assert page.evaluate('assets.every(a => a.license === "CC0-1.0")')
        assert page.evaluate("SCIFI_LAB_ESSENTIALS.length") == 159
        assert page.evaluate("SCIFI_VISUAL_ESSENTIALS.length") == 145
        assert page.evaluate("SCIFI_WORKFLOW_ESSENTIALS.length") == 135
        assert page.evaluate("SCIFI_BUILTIN_MOLECULAR_V71.length") == 329
        for category, count in (("Human Organoids", 13), ("Molecular Biology Essentials", 329), ("Visual Essentials", 145), ("Laboratory Essentials", 159), ("Scientific Concepts & Workflows", 135)):
            page.locator("#categoryFilter").select_option(category)
            assert page.evaluate("(c) => assets.filter(a=>categoryMatch(a,c)).length", category) == count
            assert page.locator("[data-asset]").count() > 0
        page.locator("#categoryFilter").select_option("All")
        page.locator("#assetSearch").fill("DNA double helix")
        assert page.locator("[data-asset]").count() > 0
        assert page.locator("#projectName").input_value() == "Untitled figure"
        assert page.evaluate("projectName") == "Untitled figure"
        for panel in ("left", "right", "pages", "tools"):
            button = page.locator("#nxToggle-" + panel)
            assert button.get_attribute("aria-expanded") == "true"
            assert "Collapse" in button.inner_text()
            button.click()
            assert button.get_attribute("aria-expanded") == "false"
            assert "Expand" in button.inner_text()
            button.click()
            assert button.get_attribute("aria-expanded") == "true"
        page.locator("#nxFocusCanvas").click()
        assert page.locator("#nxFocusCanvas").inner_text() == "Restore panels"
        page.locator("#nxFocusCanvas").click()
        assert page.locator("#nxFocusCanvas").inner_text() == "Focus canvas"
        page.evaluate("""() => {
            window.testSaved = null;
            window.showSaveFilePicker = async (options) => {
                window.testSuggested = options.suggestedName;
                return {name: 'Test figure.json', createWritable: async () => ({
                    write: async (content) => { window.testSaved = JSON.parse(content); },
                    close: async () => {}
                })};
            };
        }""")
        page.evaluate("saveProject()")
        assert page.evaluate("window.testSuggested") == "Untitled figure.json"
        assert page.evaluate("window.testSaved.name") == "Test figure"
        assert page.locator("#projectName").input_value() == "Test figure"
        page.evaluate("""() => {window.showSaveFilePicker = async () => {
            throw new DOMException('Cancelled', 'AbortError');
        }}""")
        page.evaluate("saveProject()")
        assert page.locator("#projectName").input_value() == "Test figure"
        page.evaluate("window.showSaveFilePicker = undefined")
        page.once("dialog", lambda dialog: dialog.accept("Fallback figure"))
        with page.expect_download() as download:
            page.evaluate("saveProject()")
        assert download.value.suggested_filename == "Fallback figure.json"
        assert page.locator("#projectName").input_value() == "Fallback figure"
        # Native controls retained under the workflow-organized toolbar; consistent icons and tooltips.
        assert page.locator('#uiToolsTab-draw').count() == 1
        assert page.locator('#uiToolsTab-create').count() == 1
        assert page.locator('#uiToolsTab-arrange').count() == 1
        assert page.locator('#uiToolsTab-style').count() == 1
        assert page.locator('#uiToolsTab-page').count() == 1
        assert page.locator(".toolbar #selectTool").count() == 1
        assert page.locator(".toolbar #nxStudioBtn svg").count() == 1
        assert "Ctrl/Cmd+G" in page.locator("#groupBtn").get_attribute("title")
        assert "Ctrl/Cmd+Shift+G" in page.locator("#ungroupBtn").get_attribute("title")
        click_tool(page, "textTool")
        assert page.evaluate("activeTool") == "text"
        page.locator("#selectTool").click()
        click_tool(page, "shapePaletteBtn")
        assert page.locator("#shapePalette").is_visible()
        page.locator("#shapePalette [data-shape-choice]").first.click()
        assert page.evaluate("activeTool") == "box"
        assert page.locator("#shapePaletteBtn svg").count() == 1
        click_tool(page, "scifiLinePaletteBtn")
        assert page.locator("#shapePalette").is_visible()
        click_tool(page, "scifiLinePaletteBtn")
        assert not page.locator("#shapePalette").is_visible()
        page.locator("#selectTool").click()
        page.evaluate("nxSnapBadge()")
        assert page.locator("#nxSnapBtn svg").count() == 1
        # v23: preserve rich styles while overriding text color via the inspector.
        page.evaluate("""() => {
            const o=txt('Mixed',10,10,20,'#000000',500);
            o.richRuns=[{start:0,end:2,style:{color:'#ff0000',italic:true}}];
            objects.push(o);selectOnly(o.id);render();
        }""")
        page.locator("#customColor").evaluate("(el) => {el.value='#007700';el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}));}")
        assert page.evaluate("selectedObj().color") == "#007700"
        assert page.evaluate("selectedObj().richRuns[0].style.italic")
        assert page.evaluate("!('color' in selectedObj().richRuns[0].style)")
        # UI review 4: drag widths, keyboard accessibility and collapse/restore.
        page.set_viewport_size({"width": 1440, "height": 900})
        initial_left=page.evaluate("uiResizePanelWidth('left')")
        initial_right=page.evaluate("uiResizePanelWidth('right')")
        left_grip=page.locator("#uiResize-left")
        right_grip=page.locator("#uiResize-right")
        box=left_grip.bounding_box()
        page.mouse.move(box["x"]+box["width"]/2,box["y"]+box["height"]/2)
        page.mouse.down()
        page.mouse.move(box["x"]+box["width"]/2+80,box["y"]+box["height"]/2,steps=6)
        page.mouse.up()
        assert page.evaluate("uiResizePanelWidth('left')") == initial_left+80
        right_grip.focus()
        right_grip.press("ArrowLeft")
        assert page.evaluate("uiResizePanelWidth('right')") == initial_right+10
        page.locator("#nxToggle-left").click()
        assert not left_grip.is_visible()
        page.locator("#nxToggle-left").click()
        assert page.evaluate("uiResizePanelWidth('left')") == initial_left+80
        page.locator("#nxFocusCanvas").click()
        assert not left_grip.is_visible() and not right_grip.is_visible()
        page.locator("#nxFocusCanvas").click()
        assert page.evaluate("uiResizePanelWidth('right')") == initial_right+10
        left_grip.dblclick()
        assert page.evaluate("uiResizePanelWidth('left')") == 180
        left_grip.dblclick()
        assert page.evaluate("uiResizePanelWidth('left')") == initial_left+80
        left_grip.focus()
        left_grip.press("Home")
        assert page.evaluate("uiResizePanelWidth('left')") == initial_left
        right_grip.focus()
        right_grip.press("Home")
        assert page.evaluate("uiResizePanelWidth('right')") == initial_right
        page.set_viewport_size({"width": 800, "height": 900})
        assert not left_grip.is_visible() and not right_grip.is_visible()
        page.set_viewport_size({"width": 1280, "height": 720})
        # UI review 3: favorite, filter, exact-variant insertion, thumbnail sizes.
        assert page.locator("#uiLibAll").get_attribute("aria-pressed") == "true"
        page.locator("#assetSearch").fill("")
        page.locator("#assets .ui-lib-star").first.click()
        assert page.locator("#assets .ui-lib-star").first.get_attribute("aria-pressed") == "true"
        page.locator("#uiLibFavorites").click()
        assert page.locator("#assets [data-asset]").count() == 1
        favorite_id=page.locator("#assets [data-asset]").first.get_attribute("data-asset")
        page.locator("#assets [data-asset]").first.click()
        page.locator("#uiLibRecent").click()
        assert page.locator("#assets [data-asset]").first.get_attribute("data-asset") == favorite_id
        page.locator("#uiLibSize").select_option("large")
        assert page.locator("#assets").get_attribute("data-thumbnail-size") == "large"
        page.locator("#uiLibSize").select_option("normal")
        page.locator("#uiLibFavorites").click()
        page.locator("#assets .ui-lib-star").first.click()
        assert page.locator("#assets [data-asset]").count() == 0
        page.locator("#uiLibAll").click()
        page.evaluate("selectOnly(objects.find(o=>o.type==='text').id);render()")
        # UI review 5: shared HEX palette, recent colors and mocked native eyedropper.
        page.locator("#customColor + .ui-color-more").click()
        page.locator("#uiColorHex").fill("bad!")
        assert page.locator("#uiColorApply").is_disabled()
        page.locator("#uiColorHex").fill("369")
        page.locator("#uiColorApply").click()
        assert page.evaluate("selectedObj().color.toLowerCase()") == "#336699"
        assert page.evaluate("uiColorRecent[0]") == "#336699"
        page.locator("#customColor + .ui-color-more").click()
        assert page.locator("#uiColorPopup [aria-label='Apply #336699']").count() == 1
        page.locator("#uiColorHex").fill("#ABCDEF")
        page.locator("#uiColorHex").press("Escape")
        assert page.evaluate("selectedObj().color.toLowerCase()") == "#336699"
        # Use a function body: a bare assignment evaluates to the class itself,
        # which Playwright may attempt to invoke as an evaluation callback.
        page.evaluate("() => { window.EyeDropper = class { async open(){return {sRGBHex:'#6699cc'}} }; }")
        page.locator("#customColor + .ui-color-more").click()
        page.locator("#uiColorEye").click()
        page.wait_for_function("() => selectedObj().color.toLowerCase() === '#6699cc'")
        assert page.evaluate("selectedObj().color.toLowerCase()") == "#6699cc"
        # UI review 2: sections open initially and keep their state across rendering.
        assert page.locator("#inspector .ui-props-toggle").count() >= 5
        assert page.locator("#inspector .ui-props-toggle[aria-expanded=false]").count() == 0
        assert page.locator("#inspector .ui-props-section").filter(has=page.locator("#singleFontFamily")).count() == 1
        assert page.locator("#inspector .ui-props-toggle").filter(has_text="Typography").count() == 1
        appearance = page.locator("#inspector .ui-props-toggle").filter(has_text="Appearance")
        appearance.click()
        assert appearance.get_attribute("aria-expanded") == "false"
        assert not page.locator("#customColor").is_visible()
        page.evaluate("render()")
        assert appearance.get_attribute("aria-expanded") == "false"
        appearance.click()
        assert page.locator("#customColor").is_visible()
        page.locator("#fontSize").fill("24")
        page.locator("#fontSize").press("Tab")
        assert page.evaluate("selectedObj().fontSize") == 24
        page.locator("#nxLayersTab").click()
        assert page.locator("#nxLayerPanel").is_visible()
        page.locator("#nxPropsTab").click()
        assert page.locator("#inspector").is_visible()
        page.evaluate("canvasSizeDialog()")
        page.locator("#pagePreset").select_option("A4")
        page.locator("#pageOrientation").select_option("portrait")
        page.locator("#pageUnit").select_option("cm")
        page.locator("#applyCanvasSize").click()
        # A4 retains exact physical size in v26.13.2 rather than rounded design pixels.
        a4 = page.evaluate("canvasSize()")
        assert a4["unit"] == "cm"
        assert abs(a4["width"] - 210 * 96 / 25.4) < 0.001
        assert abs(a4["height"] - 297 * 96 / 25.4) < 0.001
        assert page.evaluate("pngExportSize(300)") == {"width":2480,"height":3508,"dpi":300}
        # UI review 6: optional unit-aware rulers, actual ruler drag and non-exported page guides.
        assert not page.locator("#uiRulerTop").is_visible()
        click_tool(page, "uiRulerToggle")
        assert page.locator("#uiRulerTop").is_visible()
        page.evaluate("nxFitAvailable();uiRulerDraw()")
        assert page.locator("#uiRulerCorner").inner_text() == "cm"
        click_tool(page, "uiGuideButton")
        page.locator("#uiGuideAxis").select_option("x")
        page.locator("#uiGuideValue").fill("5")
        page.locator("#uiGuideAdd").click()
        page.evaluate("closeModal();uiRulerDraw()")
        assert abs(page.evaluate("uiGuideList()[0].v")-96*5/2.54) < .001
        assert page.evaluate("currentProjectData().pages[0].guides.length") == 1
        assert page.evaluate("window.scifiGuideTargets('x').length") == 1
        assert page.locator("#uiGuideOverlay line").count() == 1
        assert page.evaluate("!svgDocument(true).includes('uiGuideOverlay')")
        # Drag from top ruler into canvas, using actual screen coordinates.
        top=page.locator("#uiRulerTop").bounding_box()
        target=page.evaluate("""() => {const m=stage.getScreenCTM();return {x:m.e+canvasWidth*m.a/2,y:m.f+canvasHeight*m.d/2}}""")
        page.mouse.move(top["x"]+top["width"]/2,top["y"]+top["height"]/2)
        page.mouse.down()
        page.mouse.move(target["x"],target["y"],steps=8)
        page.mouse.up()
        assert page.evaluate("uiGuideList().some(g=>g.axis==='y')")
        click_tool(page, "uiRulerToggle")
        assert not page.locator("#uiRulerTop").is_visible()
        assert page.evaluate("window.scifiGuideTargets('x').length") == 0
        # Large-format pages must fit below the old 25% zoom minimum.
        page.evaluate("setCanvasSize(3179,4494); nxFitAvailable()")
        assert page.evaluate("zoom") < .25
        assert page.evaluate("""() => {
            const shell=$('#canvasShell'),m=stage.getScreenCTM();
            return canvasWidth*m.a <= shell.clientWidth && canvasHeight*m.d <= shell.clientHeight;
        }""")
        page.evaluate("setZoom(.05)")
        click_tool(page, "zoomOut")
        assert page.evaluate("zoom") == .04
        click_tool(page, "zoomIn")
        assert page.evaluate("zoom") == .05
        page.evaluate("setZoom(0)")
        assert page.evaluate("zoom") == .01
        assert page.locator("#zoomOut").is_disabled()
        page.evaluate("setZoom(20)")
        assert page.evaluate("zoom") == 16
        assert page.locator("#zoomIn").is_disabled()
        # Test real PNG metadata and dimensions with a smaller image.
        page.evaluate("setCanvasSize(96,96)")
        with page.expect_download() as exported:
            page.evaluate("exportPNG(300)")
        import struct, zlib
        raw = Path(exported.value.path()).read_bytes()
        assert struct.unpack_from(">II",raw,16) == (300,300)
        pos=8; chunks=[]
        while pos<len(raw):
            n,kind=struct.unpack_from(">I4s",raw,pos)
            data=raw[pos+8:pos+8+n]
            assert zlib.crc32(kind+data)==struct.unpack_from(">I",raw,pos+8+n)[0]
            if kind==b"pHYs": chunks.append(struct.unpack(">IIB",data))
            pos+=12+n
        assert chunks==[(11811,11811,1)]
        # v23.9: actual offline downloads, format structure and physical metadata.
        page.evaluate("showExport()")
        page.locator("#exportDpi").select_option("custom")
        page.locator("#customDpi").fill("0")
        for button in ("pngExport","tiffExport","jpegExport","rasterPdfExport"):
            assert page.locator("#"+button).is_disabled()
        assert page.locator("#svgExport").is_enabled()
        page.locator("#customDpi").fill("300")
        with page.expect_download() as exported:
            page.locator("#tiffExport").click()
        assert exported.value.suggested_filename.endswith("_300dpi.tiff")
        raw=Path(exported.value.path()).read_bytes()
        assert raw[:4]==b"II*\x00"
        ifd=struct.unpack_from("<I",raw,4)[0]
        n=struct.unpack_from("<H",raw,ifd)[0]
        tags={tag:(typ,count,val) for tag,typ,count,val in (struct.unpack_from("<HHII",raw,ifd+2+i*12) for i in range(n))}
        assert tags[256][2]==tags[257][2]==300
        assert tags[259][2]==1 and tags[262][2]==2 and tags[277][2]==3
        assert tags[296][2]==2 and tags[279][2]==300*300*3
        assert struct.unpack_from("<HHH",raw,tags[258][2])==(8,8,8)
        for tag in (282,283):
            assert struct.unpack_from("<II",raw,tags[tag][2])==(300,1)
        assert len(raw)==tags[273][2]+tags[279][2]
        with page.expect_download() as exported:
            page.evaluate("uiExtendedExport('jpeg',300)")
        assert exported.value.suggested_filename.endswith("_300dpi.jpg")
        raw=Path(exported.value.path()).read_bytes()
        assert raw[:2]==b"\xff\xd8" and raw[-2:]==b"\xff\xd9"
        jfif=raw.index(b"JFIF\x00")
        assert struct.unpack_from(">BHH",raw,jfif+7)==(1,300,300)
        with page.expect_download() as exported:
            page.evaluate("uiExtendedExport('pdf',300)")
        assert exported.value.suggested_filename.endswith("_300dpi.pdf")
        raw=Path(exported.value.path()).read_bytes()
        assert raw.startswith(b"%PDF-1.4") and raw.endswith(b"%%EOF\n")
        assert b"/MediaBox [0 0 72 72]" in raw
        assert b"/Width 300 /Height 300 /ColorSpace /DeviceRGB" in raw
        import re
        xref=int(re.search(rb"startxref\n(\d+)\n%%EOF",raw).group(1))
        assert raw[xref:xref+4]==b"xref"
        for i,line in enumerate(raw[xref:].splitlines()[3:8],1):
            offset=int(line[:10])
            assert raw[offset:].startswith(f"{i} 0 obj".encode())
        match=re.search(rb"/Filter /FlateDecode /Length (\d+) >>\nstream\n",raw)
        assert match and len(zlib.decompress(raw[match.end():match.end()+int(match.group(1))]))==300*300*3
        assert page.evaluate("!uiExtendedExportBusy")
        # A transparent, empty scene must flatten to white in new RGB outputs.
        assert page.evaluate("""async () => {
            const c=document.createElement('canvas');c.width=2;c.height=1;
            const ctx=c.getContext('2d',{alpha:false});ctx.fillStyle='#ffffff';ctx.fillRect(0,0,2,1);
            ctx.fillStyle='#ff0000';ctx.fillRect(1,0,1,1);
            const rgb=uiExportRGB(c);
            const blob=uiExportTiff({width:2,height:1,dpi:600},rgb);
            const b=new Uint8Array(await blob.arrayBuffer());
            return Array.from(b.slice(-6)).join(',')==='255,255,255,255,0,0';
        }""")
        # UI review 7: workspace persistence and reset without changing project data.
        assert page.evaluate("uiWorkspaceStorageAvailable()")
        page.evaluate("uiResizeSet('left',340);uiWorkspaceSave()")
        click_tool(page, "gridBtn")
        click_tool(page, "uiRulerToggle")
        expose_tool(page, "scifiRepeatMode").select_option("repeat")
        page.locator("#uiLibSize").select_option("large")
        page.locator("#nxToggle-pages").click()
        page.locator("#nxFocusCanvas").click()
        assert page.evaluate("uiWorkspaceRead().panels.left") is False
        assert page.evaluate("uiWorkspaceRead().panels.pages") is True
        page.locator("#nxFocusCanvas").click()
        page.reload()
        page.wait_for_selector("[data-asset]")
        assert page.evaluate("uiResizeDesired.left") == 340
        assert page.evaluate("grid") is True
        assert page.locator("#uiRulerTop").is_visible()
        assert page.locator("#scifiRepeatMode").input_value() == "repeat"
        assert page.locator("#uiLibSize").input_value() == "large"
        assert page.locator("#nxToggle-pages").get_attribute("aria-expanded") == "false"
        assert page.locator("#nxToggle-left").get_attribute("aria-expanded") == "true"
        page.evaluate("uiGuideAdd('x',10)")
        before=page.evaluate("JSON.stringify(currentProjectData())")
        page.locator("#uiWorkspacePrefs").click()
        page.locator("#uiPrefReset").click()
        assert page.evaluate("JSON.stringify(currentProjectData())") == before
        assert page.evaluate("uiResizeDesired.left") is None
        assert page.evaluate("grid") is False
        assert not page.locator("#uiRulerTop").is_visible()
        assert page.locator("#scifiRepeatMode").input_value() == "auto"
        assert page.locator("#uiLibSize").input_value() == "normal"
        assert page.locator("#nxToggle-pages").get_attribute("aria-expanded") == "true"
        # v23.2: selective native formatting, geometry preservation, and undo.
        page.evaluate("""() => {
            const source=rect(10,20,60,40,'#123456',5);
            source.strokeColor='#234567';source.strokeWidth=4;source.dashStyle='dashed';
            source.fillGradient={kind:'linear',angle:45,stops:[{offset:0,color:'#123456',opacity:1},{offset:1,color:'#ffffff',opacity:1}]};
            const target={...rect(120,50,80,30,'#abcdef',8),type:'shape',shapeKind:'ellipse',rotation:20,opacity:.6,strokeColor:'#654321',strokeWidth:1};
            objects=[source,target];selectOnly(source.id);render();
        }""")
        click_tool(page, "uiPainterBtn")
        page.locator("#uiPainterCopy").click()
        assert page.locator("[data-paint-attr=fill]").is_checked()
        page.locator("[data-paint-attr=stroke]").uncheck()
        page.locator("[data-paint-attr=line]").uncheck()
        page.evaluate("closeModal();selectOnly(objects[1].id);render()")
        click_tool(page, "uiPainterBtn")
        page.locator("#uiPainterApply").click()
        assert page.evaluate("objects[1].color") == "#123456"
        assert page.evaluate("objects[1].fillGradient.stops[0].color") == "#123456"
        assert page.evaluate("[objects[1].x,objects[1].y,objects[1].w,objects[1].h,objects[1].rotation,objects[1].opacity,objects[1].strokeWidth]") == [120,50,80,30,20,.6,1]
        assert page.evaluate("objects[1].strokeColor") == "#654321"
        page.evaluate("undo()")
        assert page.evaluate("objects[1].color") == "#abcdef"
        page.evaluate("""() => {
            const s=txt('Source',10,10,24,'#abcdef',700);
            const t=txt('H2O',150,70,12,'#112233',400);
            t.textBoxMode='fixed';t.w=100;t.h=60;
            t.richRuns=[{start:1,end:2,style:{script:'sub',color:'#ff0000',italic:true}}];
            objects=[s,t];selectOnly(s.id);render();uiPainterCapture(s);
            uiPainterApply([t],uiPainterSource,new Set(['textColor','size']));
        }""")
        assert page.evaluate("objects[1].text") == "H2O"
        assert page.evaluate("objects[1].fontSize") == 24
        assert page.evaluate("[objects[1].w,objects[1].h]") == [100,60]
        assert page.evaluate("objects[1].richRuns[0].style.script") == "sub"
        assert page.evaluate("objects[1].richRuns[0].style.italic") is True
        assert page.evaluate("!('color' in objects[1].richRuns[0].style)")
        page.evaluate("uiPainterStart()")
        assert page.locator("#uiPainterBtn").get_attribute("aria-pressed") == "true"
        page.keyboard.press("Escape")
        assert page.locator("#uiPainterBtn").get_attribute("aria-pressed") == "false"
        # v23.3: actual native color inventory, simultaneous replacement and clone-only preview.
        page.evaluate("""() => {
            const a=rect(30,40,50,40,'#112233',4);a.strokeColor='#445566';
            const b=rect(90,40,50,40,'#445566',4);b.strokeColor='#112233';
            const g=rect(150,40,50,40,'#778899',4);
            g.fillGradient={kind:'linear',angle:45,stops:[{offset:0,color:'#112233',opacity:1},{offset:1,color:'#445566',opacity:1}]};
            const tx=txt('H2O',20,90,20,'#445566');
            tx.richRuns=[{start:1,end:2,style:{script:'sub',color:'#112233',highlight:'#aabbcc'}}];
            const nested={id:uid(),type:'symbol',name:'Native test',x:10,y:10,w:100,h:100,sourceW:200,sourceH:160,children:[a,b,g,tx],color:'#deadde',opacity:1};
            const locked=rect(220,20,50,40,'#112233',4);locked.locked=true;
            objects=[nested,locked];selectOnly(nested.id);render();
            window.figColorBefore=JSON.stringify(objects);
        }""")
        click_tool(page, "uiFigureColorsBtn")
        assert page.locator("[data-source-color='#112233']").count() == 1
        assert page.locator("[data-source-color='#DEADDE']").count() == 0
        assert page.locator("[data-source-color='#778899']").count() == 0
        page.locator("#uiFigColor-112233").fill("#445566")
        page.locator("#uiFigColor-445566").fill("#112233")
        page.wait_for_function("() => document.querySelector('#uiFigColorPreview').innerHTML.includes('#445566')")
        assert page.evaluate("JSON.stringify(objects)===window.figColorBefore")
        page.locator("#uiFigColorBefore").click()
        page.locator("#uiFigColorAfter").click()
        page.locator("#uiFigColorCancel").click()
        assert page.evaluate("JSON.stringify(objects)===window.figColorBefore")
        click_tool(page, "uiFigureColorsBtn")
        page.locator("#uiFigColor-112233").fill("#445566")
        page.locator("#uiFigColor-445566").fill("#112233")
        page.locator("#uiFigColorApply").click()
        assert page.evaluate("objects[0].children[0].fill") == "#445566"
        assert page.evaluate("objects[0].children[1].fill") == "#112233"
        assert page.evaluate("objects[0].children[0].strokeColor") == "#112233"
        assert page.evaluate("objects[0].children[2].fillGradient.stops[0].color") == "#445566"
        assert page.evaluate("objects[0].children[3].richRuns[0].style.color") == "#445566"
        assert page.evaluate("objects[0].children[3].richRuns[0].style.script") == "sub"
        assert page.evaluate("objects[1].fill") == "#112233"
        page.evaluate("undo()")
        assert page.evaluate("JSON.stringify(objects)===window.figColorBefore")
        # All-page replacements preserve page-local undo and leave library assets untouched.
        page.evaluate("""() => {
            const asset=assets.find(a=>a.kind==='group'&&a.elements?.length);
            window.figLibraryBefore=JSON.stringify(asset.elements);
            window.figLibraryId=asset.id;
            makeCompoundIcon(asset,60,60);
            const row=uiFigureColorInventory('selection',new Set(['fill']))[0];
            if(!row)throw Error('Native icon has no editable fills');
            window.figRealColor=row.color;
            uiFigureColorApply('selection',new Set(['fill']),new Map([[row.color,'#ABCDEF']]));
            if(JSON.stringify(byId[asset.id].elements)!==window.figLibraryBefore)throw Error('Library artwork was modified');
            undo();
            appendPage(false);objects=[rect(20,20,30,30,'#112233',0)];render();
            uiFigureColorApply('all',new Set(['fill']),new Map([['#112233','#FEDCBA']]));
        }""")
        assert page.evaluate("objects[0].fill") == "#FEDCBA"
        assert page.evaluate("pages[0].elements[0].children[0].fill") == "#FEDCBA"
        page.evaluate("activatePage(pages[0].id);undo()")
        assert page.evaluate("objects[0].children[0].fill") == "#112233"
        # Reset the test fixture to a single page without invoking the delete-page dialog.
        page.evaluate("pages=pages.filter(p=>p.id===activePageId);render()")
        # v23.4: Combine diagnostics, filled open closure, multi-shape union, preserved cubic spans.
        page.evaluate("""() => {
            const a=pathElem([{x:10,y:20,outX:25,outY:0},{x:70,y:20,inX:55,inY:0},{x:70,y:70},{x:10,y:70}],'#b88aad',2,'#e6c1d8',false);
            const b=rect(60,40,45,20,'#e6c1d8',0);b.strokeColor='#b88aad';
            const c=rect(95,40,25,20,'#e6c1d8',0);
            objects=[a,b,c];selection(objects.map(o=>o.id));render();window.boolOriginal=JSON.stringify(objects);
        }""")
        click_tool(page, "nxBooleanBtn")
        assert page.locator("[data-bool=union]").is_disabled()
        assert "Filled open path" in page.locator("#nxBoolSelection").inner_text()
        page.locator("#nxBoolCloseOpen").check()
        assert page.locator("[data-bool=union]").is_enabled()
        page.locator("[data-bool=union]").click()
        assert page.evaluate("objects.length") == 1
        assert page.evaluate("objects[0].closed") is True
        assert page.evaluate("objects[0].nodes.some(n=>Number.isFinite(n.outX))")
        assert page.evaluate("nxInside({x:115,y:50},nxBoolNativeContours(objects[0],false).loops)")
        page.evaluate("undo()")
        assert page.evaluate("JSON.stringify(objects)===window.boolOriginal")
        # Keep originals is opt-in and creates one independent, editable result.
        page.evaluate("selection(objects.map(o=>o.id));render()")
        click_tool(page, "nxBooleanBtn")
        assert not page.locator("#nxBoolKeepOriginals").is_checked()
        page.locator("#nxBoolCloseOpen").check()
        page.locator("#nxBoolKeepOriginals").check()
        page.locator("[data-bool=union]").click()
        assert page.evaluate("objects.length") == 4
        assert page.evaluate("JSON.stringify(objects.slice(0,3))===window.boolOriginal")
        assert page.evaluate("selectedObj().id===objects[3].id && objects[3].closed && !objects[3].groupId")
        page.evaluate("undo()")
        assert page.evaluate("JSON.stringify(objects)===window.boolOriginal")
        page.evaluate("selection(objects.map(o=>o.id));render()")
        click_tool(page, "nxBooleanBtn")
        assert not page.locator("#nxBoolKeepOriginals").is_checked()
        page.evaluate("closeModal()")
        # Incompatible objects are named and no operation is permitted.
        page.evaluate("objects.push(txt('Label',5,5));selection(objects.map(o=>o.id));render()")
        click_tool(page, "nxBooleanBtn")
        assert "Not a native closed shape" in page.locator("#nxBoolSelection").inner_text()
        assert page.locator("[data-bool=union]").is_disabled()
        page.evaluate("closeModal()")
        # Multiple subtractors, disjoint results and intersection use the same validated engine.
        page.evaluate("""() => {
            const a=rect(0,0,100,100,'#abcdef',0);
            const b=rect(20,20,20,20,'#abcdef',0);
            const c=rect(60,60,20,20,'#abcdef',0);
            const out=nxBoolCombine('subtract',[a,b,c]);
            const l=nxBoolNativeContours(out,false).loops;
            if(!nxInside({x:10,y:10},l)||nxInside({x:30,y:30},l)||nxInside({x:70,y:70},l))throw Error('Subtract holes incorrect');
            const inter=nxBoolCombine('intersect',[a,rect(10,10,80,80,'#abcdef',0),rect(20,20,20,20,'#abcdef',0)]);
            if(!nxInside({x:30,y:30},nxBoolNativeContours(inter,false).loops))throw Error('Intersection missing');
        }""")
        # v23.5: typography uses actual base/run font sizes and nested page scaling.
        page.evaluate("""() => {
            const a=txt('H2O',10,20,20,'#123456',700);
            a.fontFamily='Georgia,serif';a.richRuns=[{start:1,end:2,style:{script:'sub',fontSize:12,color:'#abcdef',italic:true}}];
            const b=txt('Fixed box',100,20,20,'#345678',400);
            b.fontFamily='Arial,Helvetica,sans-serif';b.textBoxMode='fixed';b.w=200;b.h=100;b.textBoxPadding=5;
            const c=txt('Nested',5,5,40,'#123456',500);c.fontFamily='Georgia,serif';
            const sym={id:uid(),type:'symbol',name:'Typography test',x:10,y:160,w:100,h:50,sourceW:200,sourceH:100,children:[c],opacity:1,rotation:0};
            const locked=txt('Protected',20,200,20,'#123456');locked.fontFamily='Georgia,serif';locked.locked=true;
            objects=[a,b,sym,locked];selectOnly(null);render();window.typeOriginal=JSON.stringify(objects)
        }""")
        click_tool(page, "uiFigureTypographyBtn")
        assert page.locator("[data-type-kind=size][data-type-source='15']").count() == 1
        assert "3 style entries" in page.locator("[data-type-kind=size][data-type-source='15']").inner_text()
        assert page.locator("[data-type-kind=size][data-type-source='9']").count() == 1
        page.locator("[data-type-kind=font][data-type-source='Georgia,serif'] select").select_option("Arial,Helvetica,sans-serif")
        page.locator("[data-type-kind=size][data-type-source='15'] input").fill("12")
        page.wait_for_function("() => !document.querySelector('#uiTypeApply').disabled")
        assert page.evaluate("JSON.stringify(objects)===window.typeOriginal")
        page.locator("#uiTypeBefore").click()
        page.locator("#uiTypeAfter").click()
        page.locator("#uiTypeCancel").click()
        assert page.evaluate("JSON.stringify(objects)===window.typeOriginal")
        click_tool(page, "uiFigureTypographyBtn")
        page.locator("[data-type-kind=font][data-type-source='Georgia,serif'] select").select_option("Arial,Helvetica,sans-serif")
        page.locator("[data-type-kind=size][data-type-source='15'] input").fill("12")
        page.wait_for_function("() => !document.querySelector('#uiTypeApply').disabled")
        page.locator("#uiTypeApply").click()
        assert page.evaluate("objects[0].fontSize") == 16
        assert page.evaluate("objects[0].fontFamily") == "Arial,Helvetica,sans-serif"
        assert page.evaluate("objects[0].fontWeight") == 700
        assert page.evaluate("objects[0].richRuns[0].style.script") == "sub"
        assert page.evaluate("objects[0].richRuns[0].style.fontSize") == 12
        assert page.evaluate("objects[0].richRuns[0].style.color") == "#abcdef"
        assert page.evaluate("[objects[1].w,objects[1].h]") == [200,100]
        assert page.evaluate("objects[2].children[0].fontSize") == 32
        assert page.evaluate("objects[3].fontFamily") == "Georgia,serif"
        page.evaluate("undo()")
        assert page.evaluate("JSON.stringify(objects)===window.typeOriginal")
        # A size outside the native limits must not partially apply.
        assert page.evaluate("""() => {try{uiTypePlan('page',{font:new Map(),size:new Map([['15',1000]])});return false}catch{return JSON.stringify(objects)===window.typeOriginal}}""")
        # Cross-page changes are independently undoable.
        page.evaluate("""() => {
            appendPage(false);objects=[txt('Other page',10,10,20)];render();
            uiTypeCommit(uiTypePlan('all',{font:new Map(),size:new Map([['15',12]])}))
        }""")
        assert page.evaluate("objects[0].fontSize") == 16
        assert page.evaluate("pages[0].elements[0].fontSize") == 16
        page.evaluate("activatePage(pages[0].id);undo()")
        assert page.evaluate("JSON.stringify(objects)===window.typeOriginal")
        page.evaluate("pages=pages.filter(p=>p.id===activePageId);render()")
        # v23.6: selective line widths, nested scaling, exclusions, preview and undo.
        page.evaluate("""() => {
            const a=rect(10,10,50,40,'#123456',4);a.strokeColor='#234567';a.strokeWidth=2;a.dashStyle='dashed';
            const b=line(70,20,110,40,'#345678',2);b.endHead='triangle';
            const c=rect(5,5,50,40,'#abcdef',0);c.strokeWidth=4;
            const sym={id:uid(),type:'symbol',name:'Width test',x:10,y:100,w:100,h:50,sourceW:200,sourceH:100,children:[c],opacity:1,rotation:0};
            const no=rect(150,10,30,30,'#abcdef',0);no.strokeColor='none';no.strokeWidth=2;
            const zero=rect(190,10,30,30,'#abcdef',0);zero.strokeWidth=0;
            const lock=rect(230,10,30,30,'#abcdef',0);lock.strokeWidth=2;lock.locked=true;
            const box=txt('Box',20,200,20);box.textBoxMode='fixed';box.textBoxBorderEnabled=true;box.textBoxBorderColor='#123456';box.textBoxBorderWidth=2;
            objects=[a,b,sym,no,zero,lock,box];selectOnly(null);render();window.widthOriginal=JSON.stringify(objects)
        }""")
        click_tool(page, "uiFigureWidthsBtn")
        assert "4 ·" in page.locator("[data-width-source='1.5']").inner_text()
        page.locator("[data-width-role=arrow]").uncheck()
        assert "3 ·" in page.locator("[data-width-source='1.5']").inner_text()
        page.locator("[data-width-source='1.5'] input").fill("0.75")
        page.wait_for_function("() => !document.querySelector('#uiWidthApply').disabled")
        assert page.evaluate("JSON.stringify(objects)===window.widthOriginal")
        page.locator("#uiWidthBefore").click()
        page.locator("#uiWidthAfter").click()
        page.locator("#uiWidthCancel").click()
        assert page.evaluate("JSON.stringify(objects)===window.widthOriginal")
        click_tool(page, "uiFigureWidthsBtn")
        page.locator("[data-width-role=arrow]").uncheck()
        page.locator("[data-width-source='1.5'] input").fill("0.75")
        page.wait_for_function("() => !document.querySelector('#uiWidthApply').disabled")
        page.locator("#uiWidthApply").click()
        assert page.evaluate("objects[0].strokeWidth") == 1
        assert page.evaluate("objects[0].dashStyle") == "dashed"
        assert page.evaluate("objects[0].strokeColor") == "#234567"
        assert page.evaluate("objects[1].strokeWidth") == 2
        assert page.evaluate("objects[2].children[0].strokeWidth") == 2
        assert page.evaluate("objects[3].strokeWidth") == 2
        assert page.evaluate("objects[4].strokeWidth") == 0
        assert page.evaluate("objects[5].strokeWidth") == 2
        assert page.evaluate("objects[6].textBoxBorderWidth") == 1
        page.evaluate("undo()")
        assert page.evaluate("JSON.stringify(objects)===window.widthOriginal")
        # Reject unsupported width values before modifying any page.
        assert page.evaluate("""() => {try{uiWidthPlan('page',new Set(['shape','box']),new Map([['1.5',1000]]));return false}catch{return JSON.stringify(objects)===window.widthOriginal}}""")
        # Stretched symbols are identified and reported as approximate.
        assert page.evaluate("""() => {
            const s=structuredClone(objects[2]);s.w=200;
            const p={name:'Stretch test',items:[s],allowed:null};
            const rows=[];uiWidthVisit(p.items,v=>rows.push(v));
            return rows.length===1 && rows[0].distorted
        }""")
        page.evaluate("""() => {
            appendPage(false);const a=rect(10,10,30,30,'#abcdef',0);a.strokeWidth=2;objects=[a];render();
            uiTypeCommit(uiWidthPlan('all',new Set(['shape']),new Map([['1.5',.75]])))
        }""")
        assert page.evaluate("objects[0].strokeWidth") == 1
        assert page.evaluate("pages[0].elements[0].strokeWidth") == 1
        page.evaluate("activatePage(pages[0].id);undo()")
        assert page.evaluate("JSON.stringify(objects)===window.widthOriginal")
        page.evaluate("pages=pages.filter(p=>p.id===activePageId);render()")
        # v23.7: exact physical units, reference anchors, path controls and undo.
        page.evaluate("""() => {
            const a=rect(20,30,96,48,'#abcdef',4);a.strokeWidth=2;objects=[a];selectOnly(a.id);render();window.preciseOriginal=JSON.stringify(objects)
        }""")
        page.locator("#uiPreciseBtn").click()
        page.locator("#uiPreciseUnit").select_option("in")
        assert abs(float(page.locator("#uiPrecise-w").input_value())-1)<1e-8
        page.locator("[data-precise-anchor=c]").click()
        page.locator("#uiPrecise-w").fill("2")
        assert abs(float(page.locator("#uiPrecise-h").input_value())-1)<1e-8
        page.wait_for_function("() => !document.querySelector('#uiPreciseApply').disabled")
        assert page.evaluate("JSON.stringify(objects)===window.preciseOriginal")
        page.locator("#uiPreciseApply").click()
        assert page.evaluate("[objects[0].x,objects[0].y,objects[0].w,objects[0].h,objects[0].strokeWidth]") == [-28,6,192,96,2]
        page.evaluate("undo()")
        assert page.evaluate("JSON.stringify(objects)===window.preciseOriginal")
        page.evaluate("""() => {
            const p=pathElem([{x:0,y:0,outX:10,outY:0},{x:30,y:20,inX:20,inY:20},{x:0,y:40}],'#123456',2,'#abcdef',true);
            p.otherContours=[[{x:5,y:5},{x:10,y:5},{x:5,y:10}]];
            objects=[p];selectOnly(p.id);render();
            const f=uiPreciseFrame(objects),n=uiPrecisePlan(objects,{x:10,y:15,w:f.w*2,h:f.h*3},'nw',true)[0];
            if(Math.abs(n.nodes[0].outX-p.nodes[0].outX*2)>1e-8||n.otherContours[0][0].y!==15||n.strokeWidth!==4)throw Error('Path control scaling failed');
        }""")
        page.evaluate("""() => {
            const a=rect(10,20,40,20),b=rect(80,40,40,20);b.rotation=30;
            objects=[a,b];selection(objects.map(o=>o.id));render();
            const f=uiPreciseFrame(objects),n=uiPrecisePlan(objects,{x:100,y:120,w:f.w*2,h:f.h*2},'nw');
            const nf=uiPreciseFrame(n);
            if(Math.abs(nf.x-100)>1e-7||Math.abs(nf.y-120)>1e-7||Math.abs(nf.w-f.w*2)>1e-7||Math.abs(nf.h-f.h*2)>1e-7)throw Error('Group transform failed');
        }""")
        page.evaluate("""() => {
            const a=line(10,20,50,60);objects=[a];selectOnly(a.id);render();
            const b=uiPrecisePlan(objects,{x:5,y:10,x2:100,y2:20})[0];
            if(b.x2!==100||b.y!==10)throw Error('Endpoint transform failed');
            const c=line(50,60,90,90);c.attachStart={id:a.id,t:1};objects.push(c);render();
        }""")
        assert page.locator("#uiPreciseBtn").is_disabled()
        # v23.8: panel layout is independent of artwork, nonprinting and undoable.
        page.evaluate("""() => {
            setCanvasSize(480,320);objects=[rect(20,30,50,40,'#abcdef',0)];selectOnly(null);render();
            window.panelArtwork=JSON.stringify(objects)
        }""")
        click_tool(page, "uiPanelBuilderBtn")
        page.locator("#uiPanelGenerate").click()
        assert page.locator("[data-panel-index]").count() == 4
        assert page.evaluate("JSON.stringify(objects)===window.panelArtwork")
        page.locator("#uiPanelSnap").check()
        page.locator("#uiPanelApply").click()
        assert page.evaluate("activePage().panelLayout.panels.length") == 4
        assert page.evaluate("JSON.stringify(objects)===window.panelArtwork")
        assert page.locator("#stage [data-panel-guide]").count() == 1
        assert page.evaluate("!svgDocument(true).includes('data-panel-guide')")
        assert page.evaluate("currentProjectData().pages[0].panelLayout.panels.length") == 4
        assert page.evaluate("window.scifiGuideTargets('x').includes(activePage().panelLayout.panels[0].x)")
        page.evaluate("undo()")
        assert page.evaluate("!activePage().panelLayout")
        page.evaluate("redo()")
        assert page.evaluate("activePage().panelLayout.panels.length") == 4
        click_tool(page, "uiPanelBuilderBtn")
        page.locator("#uiPanelLabels").check()
        page.locator("#uiPanelApply").click()
        assert page.evaluate("objects.filter(o=>o.publicationPanelLabel).map(o=>o.text)") == ["A","B","C","D"]
        assert page.evaluate("JSON.stringify(objects.slice(0,1))===window.panelArtwork")
        page.evaluate("undo()")
        assert page.evaluate("JSON.stringify(objects)===window.panelArtwork")
        page.evaluate("appendPage(true)")
        assert page.evaluate("activePage().panelLayout.panels.length") == 4
        page.evaluate("activatePage(pages[0].id);pages=pages.filter(p=>p.id===activePageId);render()")
        page.evaluate("uiPanelCommit(null)")
        # v23.1: recovery preserves multiple pages, guides and native objects across reloads.
        page.wait_for_function("() => uiRecReady && !uiRecBusy")
        page.evaluate("""() => {
            objects=[txt('Recovery test',20,30,18,'#123456')];selectOnly(null);
            projectName='Recovery test project';$('#projectName').value=projectName;
            uiGuideList().splice(0);uiGuideAdd('x',10);
            uiPanelCommit({panels:[{x:10,y:15,w:100,h:80,label:'A'}],visible:true,snap:true});
            appendPage(false);
            objects=[txt('Second page',15,15,16,'#654321')];render();
        }""")
        page.wait_for_function("() => !uiRecBusy")
        draft_id=page.evaluate("uiRecId")
        assert page.evaluate("uiRecSave(true)")
        assert page.evaluate("async id => (await uiRecRead(id)).project.pages.length",draft_id) == 2
        page.reload()
        page.wait_for_function("() => uiRecReady")
        assert page.evaluate("id => uiRecList.some(d=>d.id===id)",draft_id)
        assert page.evaluate("projectName") != "Recovery test project"
        page.locator("#uiRecButton").click()
        row=page.locator("[data-recovery-id='"+draft_id+"']")
        page.once("dialog", lambda dialog: dialog.accept())
        row.locator(".ui-rec-restore").click()
        page.wait_for_function("() => projectName==='Recovery test project'")
        assert page.evaluate("pages.length") == 2
        assert page.evaluate("objects[0].text") == "Second page"
        assert page.evaluate("pages[0].guides[0].v") == 10
        assert page.evaluate("pages[0].panelLayout.panels[0]") == {"x":10,"y":15,"w":100,"h":80,"label":"A"}
        assert page.evaluate("!activePage().panelLayout")
        assert page.evaluate("async id => !!(await uiRecRead(id))",draft_id)
        # Deleting a checkpoint never changes document data.
        page.locator("#uiRecButton").click()
        page.once("dialog", lambda dialog: dialog.accept())
        row.locator(".ui-rec-delete").click()
        page.wait_for_function("id => !uiRecList.some(d=>d.id===id)",arg=draft_id)
        assert page.evaluate("objects[0].text") == "Second page"
        assert not errors, errors
        page.close()
    # Mobile first-pass: touch viewport, shared panels and native document invariants.
    for name in ("index.html", "SCiFi-Studio.html"):
        context=browser.new_context(viewport={"width":412,"height":892},device_scale_factor=3,has_touch=True,is_mobile=True)
        page=context.new_page()
        errors=[]
        page.on("pageerror",lambda e: errors.append(str(e)))
        page.goto((ROOT/name).as_uri())
        page.wait_for_function("() => uiMobileActive")
        assert page.locator("#uiMobile-library").is_visible()
        assert page.locator("#uiMobile-tools").is_visible()
        assert not page.locator(".body>.left").is_visible()
        assert not page.locator(".body>.right").is_visible()
        assert page.locator("#canvasShell").bounding_box()["width"]>=400
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1")
        before=page.evaluate("JSON.stringify(currentProjectData())")
        page.locator("#uiMobile-library").tap()
        assert page.locator("#assetSearch").is_visible()
        page.locator("#assetSearch").fill("DNA")
        assert page.locator("[data-asset]").count()>0
        page.locator("#uiMobileClose-left").tap()
        page.locator("#uiMobile-properties").tap()
        assert page.locator("#inspector").is_visible()
        page.locator("#uiMobile-layers").tap()
        assert page.locator("#nxLayerPanel").is_visible()
        page.locator("#uiMobileClose-right").tap()
        page.locator("#uiMobile-pages").tap()
        assert page.locator("#addPageBtn").is_visible()
        page.locator("#uiMobileClose-page-dock").tap()
        page.locator("#uiMobile-tools").tap()
        assert page.locator("#textTool").is_visible()
        page.locator("#textTool").tap()
        assert page.evaluate("activeTool==='text' && uiMobilePanel===''")
        page.locator("#uiMobileSelect").tap()
        assert page.evaluate("JSON.stringify(currentProjectData())")==before
        page.locator("#uiMobilePan").tap()
        assert page.locator("#uiMobilePan").get_attribute("aria-pressed")=="true"
        # Synthetic two-contact pointer stream: zoom without entering drawing handlers.
        assert page.evaluate("""() => {
            const b=canvasShell.getBoundingClientRect(),x=b.left+b.width/2,y=b.top+b.height/2,z=zoom;
            function send(type,id,dx){canvasShell.dispatchEvent(new PointerEvent(type,{bubbles:true,cancelable:true,pointerType:'touch',pointerId:id,clientX:x+dx,clientY:y,button:0,buttons:type==='pointerup'?0:1}))}
            send('pointerdown',11,-30);send('pointerdown',12,30);
            send('pointermove',12,80);send('pointerup',12,80);send('pointerup',11,-30);
            return zoom>z && uiMobileFingers.size===0 && !pointer;
        }""")
        assert page.evaluate("JSON.stringify(currentProjectData())")==before
        page.locator("#uiMobileSelect").tap()
        assert page.locator("#uiMobilePan").get_attribute("aria-pressed")=="false"
        # v24.2: pinch from normal edit mode; no artwork/history mutation.
        assert page.evaluate("""() => {
            const b=canvasShell.getBoundingClientRect(),x=b.left+b.width/2,y=b.top+b.height/2,z=zoom;
            function send(type,id,dx){canvasShell.dispatchEvent(new PointerEvent(type,{bubbles:true,cancelable:true,pointerType:'touch',pointerId:id,clientX:x+dx,clientY:y,button:0,buttons:type==='pointerup'?0:1}))}
            send('pointerdown',21,-30);send('pointerdown',22,30);
            send('pointermove',22,80);send('pointerup',22,80);send('pointerup',21,-30);
            return zoom>z && !uiMobilePinch && !uiMobilePan && !pointer;
        }""")
        assert page.evaluate("JSON.stringify(currentProjectData())")==before
        page.evaluate("setTool('pen')")
        assert page.locator("#scifiPenPanel").is_visible()
        assert not page.locator("#scifiPenPanel .pen-paint-controls").is_visible()
        page.locator("#uiMobileOptions-scifiPenPanel").tap()
        assert page.locator("#scifiPenPanel .pen-paint-controls").is_visible()
        page.locator("#uiMobileOptions-scifiPenPanel").tap()
        page.locator("#uiMobileSelect").tap()
        # Verify the selection toolbar and additive double tap via native selection state.
        page.evaluate("""() => {
            window.mobileOriginal=snapshot();
            const a=makeShape('ellipse',100,100,80,80),b=makeShape('ellipse',220,100,80,80);
            objects.push(a,b);window.mobileA=a.id;window.mobileB=b.id;selectOnly(a.id);render();
        }""")
        assert page.locator("#uiMobileSelection").is_visible()
        # v24.3: dedicated touch multi-select, independent of tap timing.
        page.locator("#uiMobileMulti").tap()
        assert page.locator("#uiMobileMulti").get_attribute("aria-pressed")=="true"
        assert page.evaluate("""() => {
            function tap(id,seq,type='touch',button=0,buttons=1){
                const el=stage.querySelector('[data-id="'+id+'"]'),r=el.getBoundingClientRect();
                const opts={bubbles:true,cancelable:true,pointerType:type,pointerId:seq,clientX:r.left+r.width/2,clientY:r.top+r.height/2,button,buttons};
                el.dispatchEvent(new PointerEvent('pointerdown',opts));
                canvasShell.dispatchEvent(new PointerEvent('pointerup',{...opts,buttons:0}));
            }
            window.mobileTestTap=tap;
            tap(mobileB,31);if(!selectedIds.has(mobileA)||!selectedIds.has(mobileB))return false;
            tap(mobileA,32);if(selectedIds.has(mobileA)||!selectedIds.has(mobileB))return false;
            tap(mobileA,33);return selectedIds.size===2;
        }""")
        page.locator("#uiMobileSelect").tap()
        assert page.evaluate("selectedIds.size===2 && !uiMobileMulti")
        assert page.evaluate("""() => {
            mobileTestTap(mobileA,34,'pen',2,2);
            if(selectedIds.has(mobileA)||!selectedIds.has(mobileB))return false;
            mobileTestTap(mobileA,35,'pen',0,3);
            return selectedIds.size===2 && objects.length===2 && !uiMobileMulti;
        }""")
        page.locator("#uiMobileSelDuplicate").tap()
        assert page.evaluate("objects.length===4")
        page.locator("#uiMobileSelDelete").tap()
        assert page.evaluate("objects.length===2")
        # v24.4: real touch taps on an SVG object, not a direct recognizer call.
        page.locator("#uiMobileFit").tap()
        page.evaluate("selectOnly(null);render()")
        target=page.locator("[data-id]").filter(has=page.locator("ellipse")).first
        # Determine center from the actual shape rather than fixed page coordinates.
        xy=page.evaluate("""() => {
            const r=stage.querySelector('[data-id="'+mobileA+'"]').getBoundingClientRect();
            return [r.left+r.width/2,r.top+r.height/2]
        }""")
        page.touchscreen.tap(*xy)
        assert page.evaluate("selectedIds.has(mobileA) && uiMobileEditPointer===null")
        page.touchscreen.tap(*xy)
        assert page.evaluate("uiMobilePanel==='properties'")
        page.locator("#uiMobileClose-right").tap()
        # Alternate touch -> pen -> touch; no cross-input double tap or stuck ownership.
        assert page.evaluate("""() => {
            function tap(id,seq,type){
                const el=stage.querySelector('[data-id="'+id+'"]'),r=el.getBoundingClientRect();
                const o={bubbles:true,cancelable:true,pointerType:type,pointerId:seq,clientX:r.left+r.width/2,clientY:r.top+r.height/2,button:0,buttons:1};
                el.dispatchEvent(new PointerEvent('pointerdown',o));
                canvasShell.dispatchEvent(new PointerEvent('pointerup',{...o,buttons:0}));
            }
            tap(mobileB,51,'touch');tap(mobileA,52,'pen');tap(mobileB,53,'touch');
            if(!selectedIds.has(mobileB)||selectedIds.size!==1||uiMobileEditPointer!==null||uiMobilePanel)return false;
            uiMobileSetInputMode('stylus');const before=JSON.stringify(objects);
            tap(mobileA,54,'touch');
            if(!selectedIds.has(mobileB)||uiMobileNavigation||JSON.stringify(objects)!==before)return false;
            tap(mobileA,55,'pen');
            const ok=selectedIds.has(mobileA)&&selectedIds.size===1&&uiMobileEditPointer===null;
            uiMobileSetInputMode('hybrid');return ok;
        }""")
        # v24.5: mobile rich editor survives viewport/keyboard resize, and box styling is native.
        page.evaluate("""() => {
            const o=txt('Touch editing',300,250,32);objects.push(o);window.mobileText=o.id;selectOnly(o.id);render();openTextEditor(o.id)
        }""")
        assert page.locator(".ui12-inline textarea").is_visible()
        page.locator(".ui12-inline textarea").tap()
        page.evaluate("window.dispatchEvent(new Event('resize'))")
        assert page.locator(".ui12-inline textarea").is_visible()
        page.locator(".ui12-inline textarea").fill("Updated text")
        page.locator("[data-12advanced]").tap()
        if not page.locator(".rich-box-settings").evaluate("(el) => el.open"):
            page.locator(".rich-box-settings summary").tap()
        page.locator("[data-box-mode]").select_option("clip")
        page.locator("[data-box-bg]").check()
        page.locator("[data-box-color]").fill("#cceeff")
        page.locator("[data-box-border]").check()
        page.locator("[data-txt-save]").tap()
        assert page.evaluate("""() => {
            const o=objects.find(o=>o.id===mobileText);
            return !textEditor && o.text==='Updated text' && o.textBoxMode==='fixed' && o.textBoxBgEnabled && o.textBoxBgColor.toLowerCase()==='#cceeff' && o.textBoxBorderEnabled
        }""")
        page.evaluate("selectOnly(null);render();uiMobileSetInputMode('hybrid')")
        xy=page.evaluate("""() => {
            const r=stage.querySelector('[data-id="'+mobileText+'"]').getBoundingClientRect();
            return [r.left+r.width/2,r.top+r.height/2]
        }""")
        page.touchscreen.tap(*xy)
        page.touchscreen.tap(*xy)
        assert page.locator(".ui12-inline textarea").is_visible()
        page.locator("[data-12cancel]").tap()
        page.evaluate("selectOnly(null);render();uiMobileSetInputMode('stylus')")
        page.touchscreen.tap(*xy)
        page.touchscreen.tap(*xy)
        assert page.locator(".ui12-inline textarea").is_visible()
        page.locator("[data-12cancel]").tap()
        page.evaluate("uiMobileSetInputMode('hybrid')")
        page.evaluate("restoreSnapshot(mobileOriginal);selectOnly(null);render()")
        assert page.evaluate("JSON.stringify(currentProjectData())")==before
        page.locator("#uiMobileFit").tap()
        page.set_viewport_size({"width":892,"height":412})
        page.wait_for_function("() => innerWidth>innerHeight && uiMobileActive")
        page.locator("#uiMobile-library").tap()
        assert page.locator("#assetSearch").is_visible()
        page.locator("#uiMobileClose-left").tap()
        page.set_viewport_size({"width":1440,"height":900})
        page.wait_for_function("() => !uiMobileActive")
        assert not page.locator("#uiMobile-library").is_visible()
        assert page.locator(".body>.left").is_visible()
        assert page.locator(".body>.right").is_visible()
        assert page.evaluate("JSON.stringify(currentProjectData())")==before
        assert not errors,errors
        context.close()

    # v26.10 — independent real-editor regression on both entry points.
    for name in ("index.html", "SCiFi-Studio.html"):
        for mobile in (False, True):
            context = browser.new_context(viewport={"width":412,"height":892} if mobile else {"width":1440,"height":900},has_touch=mobile,is_mobile=mobile,device_scale_factor=3 if mobile else 1)
            page = context.new_page()
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto((ROOT / name).as_uri())
            page.wait_for_selector("#scifiScaleBar")
            assert page.evaluate("assets.length") == 910
            assert page.locator("#scifiScaleInput").is_visible()
            page.evaluate("setCanvasSize(200,150);setZoom(1);nx207CenterPage();scifiNext.snap=false;scifiNext.gridSnap=false")
            assert page.locator("#scifiScaleInput").input_value() == "100"
            before = page.evaluate("JSON.stringify(currentProjectData())")
            page.locator("#scifiScaleInput").fill("200")
            page.locator("#scifiScaleInput").press("Enter")
            assert page.evaluate("zoom") == 2
            page.locator("#scifiScaleActual").click()
            assert page.evaluate("zoom") == 1
            assert page.evaluate("JSON.stringify(currentProjectData())") == before
            page.locator("#scifiScalePreview").click()
            page.wait_for_function("() => document.querySelector('#scifiScalePreviewImage')?.naturalWidth > 0")
            page.locator("#scifiScalePreviewWidth").fill("85")
            page.locator("#scifiScalePreviewActual").click()
            assert "85" in page.locator("#scifiScalePreviewSummary").inner_text()
            page.locator("#scifiScalePreviewDpi").fill("600")
            assert "1,250" in page.locator("#scifiScalePreviewExport").inner_text()
            page.evaluate("closeModal()")
            assert page.evaluate("JSON.stringify(currentProjectData())") == before
            # Verify same geometry is calculated for draft and final in all drag quadrants.
            assert page.evaluate("""() => {
                drawKind='rectangle';uiEqualDraw=false;
                const m=stage.getScreenCTM(),start={x:70,y:50};
                const a=new DOMPoint(start.x,start.y).matrixTransform(m);
                for(const [dx,dy] of [[20,7],[-20,7],[20,-7],[-20,-7],[20,0],[0,20]]){
                    const b={x:start.x+dx,y:start.y+dy},p=new DOMPoint(b.x,b.y).matrixTransform(m);
                    const q=uiMicroDrag({start,rawStart:start,clientX:a.x,clientY:a.y},b,{clientX:p.x,clientY:p.y,pointerType:'mouse',shiftKey:true});
                    if(!q.valid||Math.abs(q.w-20)>1e-6||Math.abs(q.h-20)>1e-6||q.x>start.x||q.y>start.y)return false;
                }
                return true;
            }""")
            if mobile:
                page.evaluate("uiMobileSetPanel('tools')")
                page.locator("#uiEqualDrawBtn").tap()
                assert page.locator("#uiEqualDrawBtn").get_attribute("aria-pressed") == "true"
                page.evaluate("uiMobileSetPanel('')")
            else:
                click_tool(page,"uiEqualDrawBtn")
                assert page.locator("#uiEqualDrawBtn").get_attribute("aria-pressed") == "true"
            page.evaluate("drawKind='rectangle';setTool('box');setZoom(1);nx207CenterPage()")
            coords = page.evaluate("""() => {const m=stage.getScreenCTM(),a=new DOMPoint(80,60).matrixTransform(m),b=new DOMPoint(95,65).matrixTransform(m);return [a.x,a.y,b.x,b.y]}""")
            # Real mouse input exercises handleDown/Move/Up on both viewport configurations.
            page.mouse.move(coords[0],coords[1]);page.mouse.down();page.mouse.move(coords[2],coords[3],steps=4);page.mouse.up()
            assert page.evaluate("objects.length===1 && objects[0].w===15 && objects[0].h===15")
            page.evaluate("setTool('select');selectOnly(objects[0].id);render()")
            if not mobile:
                page.locator("#propW").fill("0.1")
                page.locator("#propW").press("Tab")
                assert page.evaluate("selectedObj().w===.1 && selectedObj().h===.1")
            assert not errors, errors
            context.close()


    # v26.11: feedback regressions, real export renderer, OS clipboard adapter.
    for name in ("index.html", "SCiFi-Studio.html"):
        context=browser.new_context(viewport={"width":1440,"height":900})
        page=context.new_page()
        errors=[]
        page.on("pageerror",lambda e: errors.append(str(e)))
        page.goto((ROOT/name).as_uri())
        page.wait_for_selector("#scifiScaleBar")
        page.evaluate("""() => {
            setCanvasSize(200,150);setZoom(2);nx207CenterPage();
            scifiNext.snap=false;scifiNext.gridSnap=false;
            const o=pathElem([{x:45,y:40,outX:60,outY:25},{x:105,y:55,inX:90,inY:60},{x:65,y:105}], '#527e97',2,'#b6e4e4',true);
            o.rotation=27;objects=[o];setTool('select');selectIndividual(o.id);activePathEditId=o.id;scifiSelectedNodeIndex=0;render();
        }""")
        assert page.evaluate("""() => {
            const check=()=>{
                const o=selectedObj(),art=stage.querySelector('[data-id="'+o.id+'"]'),overlay=stage.querySelector('[data-ui-node-overlay]');
                if(!art||!overlay)return false;
                for(let i=0;i<o.nodes.length;i++){
                    const p=o.nodes[i],n=overlay.querySelector('[data-path-node="'+i+'"]');
                    const a=new DOMPoint(p.x,p.y).matrixTransform(art.getScreenCTM()),b=new DOMPoint(+n.getAttribute('cx'),+n.getAttribute('cy')).matrixTransform(n.getScreenCTM());
                    if(Math.hypot(a.x-b.x,a.y-b.y)>1e-5)return false;
                }
                return true;
            };
            if(!check())return false;
            for(const axis of ['v','h','v','h']){flipSelection(axis);if(!check())return false;}
            flipSelection('v');return check();
        }""")
        # Pointer drag on a rotated and vertically flipped node follows screen motion.
        xy=page.evaluate("""() => {const n=stage.querySelector('[data-path-node="0"]'),m=n.getScreenCTM(),p=new DOMPoint(+n.getAttribute('cx'),+n.getAttribute('cy')).matrixTransform(m);return [p.x,p.y]}""")
        page.mouse.move(*xy);page.mouse.down();page.mouse.move(xy[0]+12,xy[1]+9,steps=4);page.mouse.up()
        after=page.evaluate("""() => {const n=stage.querySelector('[data-path-node="0"]'),p=new DOMPoint(+n.getAttribute('cx'),+n.getAttribute('cy')).matrixTransform(n.getScreenCTM());return [p.x,p.y]}""")
        assert abs(after[0]-xy[0]-12)<1.5 and abs(after[1]-xy[1]-9)<1.5
        page.evaluate("""() => {
            activePathEditId=null;const o=uiMicroNewShape('circle',100,75,30,30);
            objects=[o];selectOnly(o.id);setZoom(16);nx207CenterPage();render();
        }""")
        assert page.evaluate("zoom") == 16
        assert page.locator("#scifiScaleInput").input_value()=="1600"
        page.locator("#propW").fill("0.1");page.locator("#propW").press("Tab")
        assert page.evaluate("selectedObj().w===.1 && selectedObj().h===.1 && selectedObj().strokeWidth<=.021")
        assert page.evaluate("""() => {
            const h=stage.querySelector('[data-handle="se"]');return h&&h.getBoundingClientRect().width<12;
        }""")
        page.evaluate("""() => {
            setZoom(2);nx207CenterPage();const o=uiMicroNewShape('rectangle',65,40,70,55);objects=[o];selectOnly(o.id);render();
        }""")
        click_tool(page,"uiTextureBtn")
        page.locator("#uiTextureKind").select_option("crosshatch")
        page.locator("#uiTextureSpacing").fill("6")
        page.locator("#uiTextureApply").click()
        assert page.evaluate("selectedObj().fillTexture.kind==='crosshatch' && selectedObj().fillTexture.spacing===6")
        assert page.evaluate("""() => {
            const o=selectedObj();
            for(const kind of ['hatch','crosshatch','dots','stipple','weave','waves']){
                const s=renderObject({...o,fillTexture:{...o.fillTexture,kind}},true);
                if(!s.includes('<pattern')||!s.includes('patternUnits="userSpaceOnUse"')||!s.includes('fill="url(#scifiTexture'))return false;
            }
            const copy=readClipboardPayload(clipboardPrefix+JSON.stringify(clipboardPayload()));
            return copy.elements[0].fillTexture.kind==='crosshatch'&&svgDocument(true).includes('<pattern');
        }""")
        assert page.evaluate("""async () => {
            const g=uiSelectionGraphic(selectedObjs()),blob=await uiSelectionPNG(g),im=await createImageBitmap(blob);
            const c=document.createElement('canvas');c.width=im.width;c.height=im.height;
            const x=c.getContext('2d');x.drawImage(im,0,0);
            const corner=x.getImageData(0,0,1,1).data[3],center=x.getImageData(Math.floor(im.width/2),Math.floor(im.height/2),1,1).data[3];
            im.close();return blob.type==='image/png'&&corner===0&&center>0&&!g.svg.includes('nxSelection')&&g.svg.includes('<pattern');
        }""")
        # Test the clipboard payload via a mocked OS write (the actual PNG is rendered above).
        assert page.evaluate("""async () => {
            let item;const mock={write:async a=>{item=a[0]},writeText:async()=>{}};
            Object.defineProperty(navigator,'clipboard',{value:mock,configurable:true});
            if(typeof ClipboardItem!=='function')return false;
            stage.focus();copySelected(true);
            if(!item||!item.types.includes('image/png')||!item.types.includes('text/plain'))return false;
            const native=await (await item.getType('text/plain')).text(),image=await item.getType('image/png');
            return !!readClipboardPayload(native)&&image.type==='image/png';
        }""")
        assert not errors,errors
        context.close()

    browser.close()
print("Chromium startup, library categories and search passed.")
