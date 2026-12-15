# SCiFi Studio
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24829646.svg)](https://doi.org/10.5281/zenodo.24829646)

**Free, open-source scientific illustration and figure editor.**

**v26.13.9.18-dev · 15 December 2026 (development preview)**

[**Download the standalone editor (.html)**](https://github.com/j-dobner/SCiFi-Studio/releases/download/public-preview/SCiFi-Studio.html) · [Software license (MIT)](LICENSE) · [Artwork license (CC0)](artwork/LICENSE.md) · [Report an issue](https://github.com/j-dobner/SCiFi-Studio/issues)

SCiFi Studio (Stem Cell integrated Figure illustrator) is an offline-first, browser-based workspace for creating native editable scientific illustrations, cartoon-style biological diagrams, graphical abstracts, experimental workflows and publication figures. It uses the same native editing engine and project format on desktop, tablet and phone.

## Cite SCiFi Studio

If you use SCiFi Studio in your research, please cite the software release you used. Visit the [Zenodo archive](https://doi.org/10.5281/zenodo.24829646) for the published citation and version-specific DOI. For reproducibility, record the exact software version used. Machine-readable citation metadata is available in [CITATION.cff](CITATION.cff); the GitHub **Cite this repository** control can export it. Built-in cleared CC0 artwork does not require attribution; this software citation is a request for scholarly credit, not an additional license condition.

## Latest development increment (v26.13.9.18)

- Correct open arrowhead junction geometry, including thick and very short arrows and branching connectors.
- Paste copied objects into the visible viewport when the original placement is off-screen; preserve same-size cross-page positions when visible.
- Keep the viewport steady on Escape; allow single-object center-anchored resizing; prevent backdrop clicks from dismissing editing dialogs.
- Rename custom icons without changing their stable identifiers or existing artwork; add confirmed individual page deletion directly from thumbnails.
- Import multiple raster images through the image picker or canvas drag-and-drop (SVG also supported on drop), preserve image aspect ratios and stored resolution, arrange each batch in a non-overlapping grid within the visible area, select the inserted objects and undo placement as a single action. Existing limits: 30 files per batch, 5 MB per file.
- Retain earlier v26.13.9.14 improvements and all 910 CC0 illustrations. Native PDF editing still has explicit unsupported-operation fallbacks; physical-device testing remains outstanding.

### Earlier cumulative improvements (through v26.13.9.14)

- Bar plots: live preview, collapsed advanced settings, per-point size/color/opacity/jitter and beeswarm layout, independent bar styling and proportional Y-axis headroom.
- Text and geometry: preserve selected formatting when replacing text; batch text fitting; separate text-content and text-box alignment; independent width/height, corner radii and per-object centered resizing; preserve selection on Escape and nested icon edits.
- Export: optional artwork cropping with physical margins; corrected line/arrow alignment; independent fill and stroke opacity; preserve textures in Boolean combinations.
- PDF: support inactive soft masks, compatible transparency groups, open filled/stroked paths and compound contours with PDF fill rules. Strict import still rejects unsupported effects; raster fallback remains explicit.
- Workspace: reusable SVG rendering and thumbnail caching, paginated layers, custom-icon deletion, clipboard shortcuts with same-size cross-page placement, multi-page selection/deletion and bounded zoom interception.
- Capacity: 50,000 objects per page with warning at 5,000; retain nested editable geometry and reject excessive insertion without silently truncating.
- Branching connectors: smaller trunk, branch and head sizes, shared editing and grouped transformations with independent branch editing.
- All 910 CC0 illustrations unchanged; archived v26.9.2 and Zenodo DOI unchanged. Targeted desktop/mobile viewport tests; full CI and actual PDF.js/physical-device testing remain outstanding.

## Quick start

1. Download the standalone HTML using the link above. No GitHub account, installation or server is required. The file is the application, not an exported figure.
2. Open the downloaded file in a current desktop browser (Chromium-based browsers are the automated test baseline). On mobile, open the local HTML in a compatible browser rather than a file-preview app. Local-file behavior varies across operating systems and browsers.
3. Choose an illustration from the library, add text or draw a shape. Select elements to adjust their properties.
4. Save an editable project using **Save project** (Ctrl/Cmd+S on desktop). Use **Open project** to continue editing later; retain the project file separately from the HTML application.
5. Use **Export** to produce a figure for a manuscript, presentation or further vector editing. Save your project first.

All core editing runs locally. No account is needed to edit. Browser-local recovery, favorites and preferences are best effort; they may be lost if storage is cleared, the HTML is moved or a different browser is used. Always save important work as project files.

## Desktop workflow

The toolbar is organized by task: **Select**, **Draw**, **Create**, **Arrange**, **Style**, and **Page / View**. Select remains accessible; click a category to expand its tools. A movable contextual toolbar provides relevant editing, grouping, duplication and transformation actions.

| Task | How to use SCiFi |
| --- | --- |
| Insert illustrations | Search the left library by name or category. Choose a family/variant and insert it or drag it onto the canvas. Enable **Show individual variants** for the complete library. |
| Select and transform | Click an object, drag to move it, or use its resize/rotation handles. Ctrl/Cmd-click toggles selection; drag on empty canvas for rectangular selection. Right-click Select or open its selection-mode dropdown to choose lasso Replace, Add or Subtract. The Properties panel provides numeric position and size, alignment and distribution. |
| Edit native artwork | Double-click a native illustration to enter its editor, or select a group and edit its components. Use Layers or **Hierarchy…** to navigate nested components, reorder, lock or hide elements. Group and icon editing use explicit Save/Cancel; Escape discards the active uncommitted editing session. Group/ungroup, duplicate and delete selected objects. |
| Draw | Choose geometric shapes, arrows, connectors, branching connectors or the pen tools. For Bézier paths, click for a corner and drag for curve handles; use Finish open or Close + fill. Use Freehand for editable, smoothed paths. Double-click a path for its node controls; add nodes without changing the existing curve, or delete and convert nodes. Combine compatible shapes. |
| Add text | Choose Text, click the canvas, then double-click the label to open rich text. Select characters to format. Use **Text box · background & border** for background, border, padding and corner radius. Fixed boxes resize independently of the text. |
| Build diagrams | Use Biological Studio (configurable colonies, tissues, membranes, vesicles, vessels, plates, neurons, lattices and modular animal cells), molecular structure tools, connectors and reusable custom icons. The built-in plot builder creates illustrative/synthetic plots, not an analysis of imported experimental data. |
| Layout | Set page dimensions in px, mm, cm or in; use rulers, guides, smart snapping, alignment and distribution. Create additional pages with the page dock. Panel layout provides nonprinting frames and optional editable panel labels. |
| Harmonize formatting | Use Format painter, Figure colors, Typography and Line widths to preview and apply compatible native formatting changes. Locked/hidden or imported artwork may be excluded. **Style → Edit gradient…** provides draggable linear endpoints, radial centers/radii and color stops, stop opacity, presets and explicit Apply/Cancel. |
| Customize workspace | Collapse or resize panels, use Focus canvas, and open Preferences to configure common workspace settings. |

**Clipping and image imports:** Select artwork and a frontmost closed native shape, then choose **Arrange → Clipping mask…** to hide overflowing content non-destructively. Edit or release the mask later. Prepared raster images (PNG, JPEG, WebP and supported single-image TIFF) can be imported and cropped without altering the source. The 5 MB input limit keeps the editor lightweight. SCiFi is an illustration editor, not a raw microscopy or quantitative image-analysis package.

## Phone and tablet workflow

The adaptive workspace activates automatically on narrow screens and suitable coarse-pointer devices. Larger devices can retain the desktop layout.

- **Library / Edit / Layers / Pages / Tools** open the corresponding workspace panels; tap Done to return to the canvas. Tools uses the same categories as desktop; sections are independently collapsible and initially expanded.
- **Select**: tap an object to select; drag to move; double-tap to edit. For text, the floating Edit action opens the rich text editor directly.
- **Multi**: tap individual objects to add or remove them; return to Select to move the selection together. The Select dropdown also offers lasso modes. The floating selection menu offers editing, grouping, duplication, deletion, alignment and other contextual actions.
- **Pinch** with two fingers to zoom and pan while editing. Pan mode also allows single-finger navigation. Fit restores the page view.
- Drawing tools use compact floating controls; drag their grip to reposition them and expand Options for additional settings.
- Under **Tools → Page / View → Canvas input**, choose Hybrid (default), Stylus priority (finger navigation, pen editing; finger double-tap can still open text), or Finger mode (no special pen-button shortcut).
- The S Pen side-button multi-select shortcut is experimental and can be disabled. Tools → Page / View → S Pen test displays received browser pointer events. Samsung/Android and other devices may intercept the physical button.
- Newly inserted mobile text opens the rich editor. Save or Cancel explicitly; keyboard resizing should not dismiss the editor.

Desktop and mobile share editable project files. Phone/tablet workflows have automated Chromium touch tests and initial Samsung testing, but not comprehensive testing on all devices or advanced dialogs.

## Save, recover and export

**Save project** preserves editable figure pages, native objects and project resources. Browser storage is not a permanent backup. Recovery offers local checkpoints; use it to recover interrupted work, not as a replacement for saving. Keep the original editable project alongside any published figure.

| Export | Best for | Notes |
| --- | --- | --- |
| SVG | Vector figures and further editing | Physical dimensions; preserves vector artwork where applicable. Imported raster images remain raster. |
| PNG | Transparent or opaque raster figures | Configurable DPI and physical-resolution metadata. |
| TIFF | Lossless RGB raster submission | Baseline uncompressed RGB, white background, DPI metadata. |
| JPEG | Compact raster preview | Lossy RGB, white background, quality 95%, DPI metadata. |
| PDF | Raster document at physical page size | Single-page RGB raster PDF, not a vector PDF. |

Raster exports support 1–2400 DPI within 40 megapixels and 16,384 px per side. Export is for the current page; check journal-specific size, DPI, fonts and other requirements before submission. Nonprinting guides and locked reference overlays are excluded. SCiFi does not yet provide calibrated microscopy tools, experimental data import, true vector PDF or comprehensive publication preflight.

## Illustration library and reuse

The built-in library contains **910 CC0 native editable illustration variants**: 471 original scientific illustrations (329 molecular biology, 13 human organoids, 36 expanded cell atlas, 19 early progenitors, 17 original lineage illustrations, 34 embryogenesis illustrations and 23 Carnegie stages), 145 Visual Essentials, 159 generic Laboratory Essentials and 135 Scientific Concepts & Workflows. The new collections provide scientific-color, outline and monochrome variants, plus one user-original magnifier. Families are grouped by default. Import your own images/SVGs and save reusable custom icons or icon packs as needed; imported artwork may not be natively editable and its rights remain your responsibility. Unresolved private artwork, branded instruments and legacy drawings are excluded.

The software is MIT-licensed; cleared original built-in artwork is dedicated under CC0 1.0, including commercial reuse. User imports and third-party rights are not covered. Illustrations are schematic; verify scientific accuracy and suitability for your application.

## Development status and release history

SCiFi Studio is actively developed. Automated tests cover reproducible standalone builds, approved icon inventory, desktop Chromium and emulated mobile interactions. Real-device/browser compatibility, accessibility and scientific validation are not exhaustive. Contributions, bug reports and feature requests are welcome.

## v26.13.8-dev — Cumulative development preview

The v26.12–26.13.8 increments add direct text editing, wrapping/fitting, repeat transformations, ordered alignment, panning, image cropping, and editable PDF import/append. Page dimensions are now stored per page, with exact physical sizing. Supported PDF rectangular clipping and dash patterns are editable; unsupported PDF operations require the explicit raster fallback. PDF import requires the PDF.js engine (local files or explicitly enabled online loading); the core editor remains offline-first. Tiled raster import has configurable quality.

Additional improvements include compact line spacing, range-aware HEX and properties editing, best-effort last-file picker memory, movable editing windows, group-scoped selection, adjustable pasteboard margins, custom bar colors, custom-icon bounds repair and short-line endpoint handles. Full functional and physical-device validation remains pending.

## v26.11 — Editing feedback update

- Artwork and Bézier editing nodes share the same horizontal/vertical flip and rotation transform. Resizing keeps the opposite rotated anchor fixed.
- Zoom up to 1,600% for small native shapes; precise 0.1 design px dimensions, fractional positions, adaptive outlines and screen-sized selection handles.
- Style → Textures… provides six native vector patterns (hatch, crosshatch, dots, stipple, weave, waves), with adjustable spacing, color, weight, angle and opacity. Texture applies to closed native shapes and paths; it replaces a gradient, and removing it restores the solid fill.
- Ctrl/Cmd+C or Arrange → Copy selection copies editable SCiFi data and a transparent PNG on browsers supporting graphical clipboard writes. Paste into another SCiFi document as native objects, or into compatible external apps as an image. If permissions or app support prevent image paste, Arrange → Selection SVG downloads vector artwork. Imported assets may require the same library in the destination project. Native clipboard fallback remains available.
- No new artwork or Zenodo archive. The 910 CC0 illustrations and existing project schema remain intact.

## v26.10 — Precision drawing and export scale

- Hold **Shift while drawing** a geometric shape to constrain width and height to 1:1, or enable the **1:1 drawing** toggle in Draw (also on touch devices). The Circle tool always stays circular. Existing Shift/Alt free-resize behavior is unchanged.
- Native shapes can be as small as 0.1 design px through decimal Properties fields. Tiny shapes have adaptive default outlines and unobtrusive selection handles; short drags are protected from snapping collapse.
- Persistent canvas zoom controls: numeric percent, −/+, Fit, 100%, displayed CSS pixel size and physical export dimensions. Preview shows clean artwork at a chosen nominal publication width, with actual-document raster DPI estimates. Physical monitor size is not calibrated. Zoom and preview do not modify project data or export resolution.
- All 910 CC0 illustrations and project format retained. The archived v26.9.2 Zenodo DOI refers to that archived version, not this new preview.

## v26.9.2 — Biological Studio and CC0 illustration milestone

- Configurable native biological building blocks: cell colonies, epithelial sheets and rosettes, bilayers and vesicles, vessels and culture plates, neurons and molecular lattices, modular animal cells and organelles. Older saved geometry is retained unless explicitly regenerated.
- 439 additional original editable illustration variants, for a total of 910. All are dedicated under CC0 1.0 to the extent the represented rights holder controls the relevant rights. See the [per-icon provenance register](artwork/PROVENANCE.json). The software remains MIT; third-party UI notices are unchanged.
- The laboratory collection uses generic comic silhouettes. Selected consumables and plate dimensions are based on published factual measurements; other equipment remains schematic. The workflow illustrations are conceptual rather than validated protocols or measured data.
- Six targeted desktop and emulated mobile Chromium regression suites passed on the local v26.9.2 standalone. All 18 inline scripts passed syntax checks. The remaining twelve regression suites and comprehensive real-device/other-browser validation are not yet confirmed for this version.
- [Development roadmap and acceptance checklist](ROADMAP.md). Next: v27 custom icon workflow, then editable scientific templates and publication usability.

## v25.9 — Native illustration and editing milestone (historical)

This release consolidates the v25 series of desktop and mobile editing improvements. The built-in cleared artwork inventory remains unchanged (471 native icons).

| Increment | Changes |
| --- | --- |
| 25.1–25.2 | Prepared raster import, reversible cropping and offline TIFF decoding (supported single-image TIFF variants; 16-bit input requires confirmation of 8-bit display conversion). |
| 25.3–25.3.1 | Centre-based lasso selection, integrated into Select, with Replace/Add/Subtract and protected group handling. |
| 25.4 | Movable contextual editing toolbar on desktop and mobile. |
| 25.5 | Native Bézier node editor, exact curve subdivision, corner/smooth conversion and zoom-independent handles. |
| 25.5.1 | Workflow-based toolbar categories, shared desktop/mobile controls. |
| 25.6 | Freehand paths with adjustable smoothing, optional closure/fill, and transactional group/icon editing with Save/Cancel and Escape. |
| 25.7 | Non-destructive native clipping groups, editable mask and content, release/restore. |
| 25.8 | Multilevel hierarchy navigator and nested grouping/ungrouping, protected subgroup operations and edit-session breadcrumbs. |
| 25.9 | Interactive native linear and elliptical radial gradients, up to 12 editable color stops, individual opacity, precise geometry, presets and transactional Apply/Cancel. |

Existing flat-color illustrations remain the default. New clipping containers and extended gradient geometry require v25.9 or a compatible later version for faithful rendering. Freehand smoothing is chosen before drawing; stroke width is constant. Gradient editing operates on one closed native shape at a time. Lasso selects by object centre, not exact contour intersection. The hierarchy navigator is a drill-down dialog rather than a persistent tree. The local development build passed nine Chromium desktop/mobile-emulation regression suites; physical S Pen and comprehensive cross-browser validation remain pending.

The subsequent v26 development phase has implemented the Biological Studio and artwork expansion described above. No microscopy-processing expansion is planned.

## v24.5 — Mobile rich text editing review

Mobile rich text dialogs remain open during virtual-keyboard and viewport resizing and use explicit Save/Cancel. New text opens its editor after the insertion contact ends; the floating Edit action opens selected text directly. Text double-tap is also supported in Stylus priority mode without allowing finger dragging to edit objects. Native fixed-text-box background, border, padding, radius and layout settings are available in the rich editor with live preview and a single undoable commit. Existing desktop dismissal behavior is retained. Physical Android keyboard and stylus behavior require device verification.

## v24.4 — Mobile input ownership and double-tap review

Direct touch and pen contacts now have independent input ownership on the stable canvas shell, with cancellation and lost-capture cleanup. A pen contact takes priority over an unfinished finger gesture; fingers do not interrupt active pen editing. Object double-tap is recognized from screen-space motion and same-input tap pairs, independently of native drag movement and SVG redraws. Tools offers Hybrid (default), Stylus priority (finger navigation, pen editing), and Finger mode (pen shortcut off), plus a switch for the experimental barrel-button multi-select shortcut. No document-schema change. Real S Pen/Android behavior still requires device testing.

## v24.3 — Mobile multi-selection and stylus review

The mobile quick strip adds an explicit Multi-select toggle. Tap an object to add or remove it from the current selection, then switch to Select to move all selected objects together. A double-tap in normal Select opens the native editor rather than acting as an ambiguous additive gesture. The standard pen barrel-button signal (PointerEvent button 2 or buttons bit 2) temporarily toggles selection when using Select. S Pen test in Tools displays the last pen event on the status strip to help diagnose browser-specific button mappings. The physical S Pen button and hover behavior still require device verification; Samsung/Android can intercept or remap button events. Desktop layout and native artwork schema remain unchanged.

## v24.2 — Mobile touch editing review

Two-finger pinch and pan now work in normal touch editing mode. The first finger's unfinished native edit is rolled back when a second finger joins; the gesture remains navigation until all fingers lift. Explicit Pan remains available for single-finger navigation. Pen and branching controls start compact with draggable grips and expandable options. A compact movable selection toolbar provides duplicate, delete, properties and clear selection. On touch, double-tapping a different object adds it to the selection that preceded the first tap; double-tapping an already single-selected object opens its native editor (or Properties for other types). Desktop pointer handling is unchanged. S Pen pressure and palm rejection remain unvalidated; real-device feedback is important.

## v24.1 — Adaptive mobile workspace review

Experimental phone/tablet layout automatically activates below 600 CSS px or on coarse-pointer screens up to 1100 CSS px. The canvas uses the full width; Library, Edit, Layers, Pages and Tools open as on-demand panels with Done controls. Landscape uses side sheets for the library and inspector. The quick strip provides Select, Pan, Fit and undo/redo; Pan is an explicit mode supporting one-finger drag and two-finger pinch without drawing. Switch back to Select for editing, or open Tools to choose native drawing tools. File actions remain accessible in the top strip. The same document and editing engine are used, and desktop panel preferences remain separate from the temporary mobile sheet state. No PWA or pressure-sensitive stylus support yet. Emulated Chromium touch tests supplement desktop smoke tests; real Android/iPad testing is still needed. The standalone can be opened locally in a capable browser, subject to mobile file handling.

## v23.9 — Extended export formats review

The existing Export dialog adds current-page baseline TIFF (uncompressed lossless 8-bit RGB, DPI metadata), JPEG (lossy, quality 95%, JFIF density) and lossless raster PDF (RGB image at the selected DPI and physical page size in PDF points). All three flatten transparent artwork onto white, honor the existing 1–2400 DPI and 40-megapixel / 16,384 px limits, and omit nonprinting guides. PDF is a raster document, not a vector or editable-text export; use SVG for editable vectors. PNG transparency and existing SVG/project options remain unchanged. No external dependencies, server or project-schema changes. TIFF files can be large; CMYK, vector PDF, EPS and multipage PDF are not included in this increment.

## v23.8 — Publication panels review

Panel layout… adds a page-owned nonprinting planning layer. Generate an equal grid (up to 6 × 6), edit individual panel labels and rectangular frames in physical units, show/hide boundaries, and optionally snap to visible panel edges using Smart Snap. Existing artwork is never automatically moved, cropped or resized. Insert editable native text labels explicitly; they are independent objects, not linked to the guide frames. Layouts are saved with projects, duplicated with pages and undoable. Guides are excluded from exports; inserted text labels export normally. Page resizing does not rescale panels. Overlap is allowed for inset layouts. This initial increment uses numerical frame editing; direct drag handles and content assignment are deferred.

## v23.7 — Precise transform review

The existing Properties panel offers **Precise transform…** for selected native objects, symbols and supported groups. Set frame dimensions and anchor positions in px, mm, cm or inches (96 design pixels/inch), choose one of nine reference anchors, optionally unlock proportions for individual objects, and preview before applying. Groups preserve proportions; unattached single arrows use exact endpoints. Native paths scale all anchors, Bézier handles and compound contours. Fixed text-box frames resize independently of their fonts; auto-size labels scale font and glyph width within native limits. Native outline scaling is opt-in; internal symbol/plot strokes inherently scale with their frame. Frame sizes are not visible ink bounds. Locked/hidden objects and attached connector networks are protected; the latter still use existing connector tools. Undo restores the previous geometry. No project schema change.

## v23.6 — Figure line widths review

Line widths inventories positive visible native outline, path, arrow and fixed text-box border widths. Select replacements in nominal physical points and filter by stroke role. The selection, current page and all-page scopes have clone-only before/after previews; all-page undo is separate on each page. Uniformly scaled native symbols account for their cumulative scale; nonuniformly stretched symbols are flagged with approximate area-equivalent widths. Hidden/locked artwork, absent outlines, zero-width outlines, imported SVG/raster, plots and QC cards are excluded. Colors, dash styles, geometry and arrowhead types remain unchanged; arrowhead dimensions follow the existing width-dependent rendering rule. Native width limits are validated before applying. Existing project format and public library are unchanged.

## v23.5 — Figure typography review

The Typography tool lists base font-family/size entries and explicit rich-text overrides. Replace individual existing families or nominal vertical point sizes, with a clone-only before/after preview for the selection, current page or all pages. Nominal size accounts for cumulative vertical scaling inside editable symbols (96 design pixels per inch); superscript/subscript rendering retains its relative scaling. Replacements outside the native 6–160 design-pixel range are rejected before applying. Bold, italic, text colors and other rich-text attributes are preserved. Auto-size labels may reflow; fixed frames remain unchanged, with approximate overflow warnings. Shape labels support family replacement only; imported artwork, plots and hidden/locked parts are excluded. Font availability depends on the system. All-page undo is separate per page. Line-width standardization is available separately in v23.6.

## v23.4 — Combine shapes review

Combine accepts 2–16 native paths or simple geometric shapes, with a per-object compatibility report and explicit opt-in closure for filled open paths. Union, sequential subtraction from the backmost shape, common intersection and odd-coverage exclusion produce native editable compound contours. The backmost object supplies style. Complete surviving Bézier spans retain their handles; clipped intersections remain polygonal approximations. The engine is bounded by segment and contour limits and rejects unsafe/empty results without modifying originals. Embedded shape labels are not carried over; compound illustrations must be opened for component editing. Undo restores the original objects. The optional **Keep original objects** checkbox (unchecked by default) inserts an independent editable result directly above the frontmost selected input while retaining the source objects, their groups and stacking order. Undo removes just the new result. The preserved inputs remain visible; move the result or hide the inputs to inspect it separately.

## v23.3 — Figure colors review

Figure colors inventories editable native paint slots in the selected artwork, current page or all pages. It supports nested native icon parts, solid fills, outlines, line colors, gradient stops, text/rich-text colors and highlights, fixed text-box colors and opt-in page backgrounds. Replace selected HEX colors simultaneously, filter by role, search source HEX, and compare before/after on a cloned page preview without touching live artwork. Locked/hidden objects, imported raster/SVG, plot/QC palettes and shared library originals are excluded. All-page replacements use separate undo history per affected page. This increment is color-only; global typography and line-width standardization are deferred.

## v23.2 — Format painter review

Copy a native object's appearance using Format painter, choose individual attributes, then apply to a selection or click compatible objects repeatedly (Esc exits). Native text, shapes, rectangles, paths and arrows are supported. Fill/gradient, stroke, line width/dash, opacity, text attributes, fixed-box background/border and arrowheads are individually selectable; opacity, arrowheads and text-box styling are opt-in. Auto-size text can reflow. Fixed text-box geometry, path geometry, object positions, text content and connector attachments are preserved. Unrelated rich-text attributes survive; selected base attributes replace their overrides. Biological symbols, plots and uploaded SVG/raster objects are deliberately excluded. Each application is undoable. Recovery remains available from v23.1.

## v23.1 — Recovery review

This version restores the approved v23 UI baseline and adds only local recovery checkpoints. The Recovery button provides automatic checkpoint controls, manual checkpointing, recovery, JSON download and explicit deletion. IndexedDB stores up to eight editing-session drafts (60 MB per draft); previous drafts are not silently replaced or evicted. Checkpoints run after committed edits (three-second debounce and 15-second periodic check). Unfinished editing sessions are skipped. Project files and SVG/PNG export are unchanged. Browser-local recovery is best effort, not a substitute for manual project saving. Browser storage may be unavailable, cleared, or different after moving a standalone file.

## v23 UI review 7 — Workspace preferences

Workspace preferences remember normal panel collapse states, widths, minimized-width restore values, Properties section states, ruler and grid visibility, snapping options, tool behavior and library display options locally in the browser. The Preferences button in the Edit tools header offers common settings and a reset to defaults. Focus canvas does not overwrite the usual panel configuration. Reset preserves current document data, page guides, favorites and recent colors/illustrations. Storage is browser-dependent, especially for renamed or moved standalone HTML files; if unavailable, preferences work for the current session only.

## v23 UI review 6 — Rulers and guides

Optional rulers follow the current canvas unit (px, mm, cm, in), page origin, pan and zoom. Drag from a ruler to create a guide, then drag its blue marker to adjust it or double-click the marker to remove it. Guides… allows precise numeric positioning and removal. Visible guides participate in existing smart snapping; they are stored per page in project JSON, copied when duplicating a page, and omitted from figure exports. Rulers are off by default. Existing projects without guide records open normally.

## v23 UI review 5 — Color controls

A shared HEX palette is available beside native color pickers, including outline, background, text and gradient controls. It accepts three- and six-digit HEX, stores up to 16 recent colors locally where browser storage permits, and uses the browser-native screen eyedropper where supported. Original color change handlers remain responsible for editing and undo. Double-clicking sidebar handles now toggles minimum/previous width; Home resets to the responsive default.

## v23 UI review 4 — Resizable sidebars

Drag the inner edge of the illustration library or Properties panel to adjust its width. Double-click the resize handle to toggle minimum and previous width. Press Home when focused to restore the original responsive width. Arrow keys resize by 10 px, Shift by 40 px. Widths remain available across panel collapse and Focus canvas locally in the browser; narrow screens retain the original layout. No document dimensions or artwork are changed.

## v23 UI review 3 — Illustration library

Adds local favorites of individual variants, a newest-first recent-insertions view, three thumbnail sizes, exact-variant favorites inside the family chooser, and selected scientific search synonyms. All original categories, variant grouping, multi-selection and import/export tools remain available. Preferences are stored in the browser when local storage is available; they are not added to project files.

## v23 UI review 2 — Properties

The existing Properties panel now has individually collapsible, icon-labeled sections, all expanded by default, with browser-local collapse state. Text and layout, appearance and typography have separate headings. Existing controls, layer tab, artwork and project format remain unchanged.

## v23 UI review 1 — toolbar

Incremental review: consistent outline icons, clearer toolbar group labels and descriptive native tooltips with existing shortcuts. Original panel layout, bluish v23 theme and editor functions remain in place. No additional UI/UX work is included in this iteration.

## v23 — Workspace and export foundations

This development milestone introduced a cleaner workspace, whole-object text-color overrides, DIN A0–A6 page formats and px/mm/cm/in sizing. Design coordinates use 96 units per inch; physical sizes are rounded to the nearest design pixel. PNG exports support configurable DPI with embedded PNG physical-resolution metadata, up to 40 megapixels / 16,384 pixels per side. SVG remains vector with physical dimensions. These features are included in the current release.

## Source and build

Open `index.html` from a local checkout, keeping the `artwork/` folder beside it. Run `python tools/build.py` to recreate the single-file offline editor. The main-branch CI rebuilds and tests the standalone, commits the verified file and refreshes the public standalone download. During publication, the download can briefly lag behind source changes.

## Licensing and credit

Software: [MIT](LICENSE). Original scientific artwork listed in [the provenance manifest](artwork/PROVENANCE.json): [CC0 1.0 Universal](artwork/LICENSE.md). Interface glyphs retain their [third-party license notices](THIRD-PARTY-NOTICES.md). User-imported materials and other third-party rights are not covered by the artwork dedication.

Project creator, scientific direction and AI-assisted development: **Jochen Dobner**.

Rights holder: IUF - Leibniz-Institut für umweltmedizinische Forschung GmbH. See [CITATION.cff](CITATION.cff) for citation information.

## Feedback and contributions

SCiFi Studio is actively developed. Feedback, feature requests and contributions are welcome via [GitHub Issues](https://github.com/j-dobner/SCiFi-Studio/issues).

Scientific illustrations are schematic representations and should be checked for accuracy and suitability for their intended use.
