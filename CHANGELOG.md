# Changelog

## v26.13.9.18-dev — 2026-12-15

Cumulative increments v26.13.9.15 through v26.13.9.18:

- Correct open arrowhead junction geometry, including thick and very short arrows and branching connectors.
- Paste copied objects into the visible viewport when the original placement is off-screen; preserve same-size cross-page positions when visible.
- Keep the viewport steady on Escape; allow single-object center-anchored resizing; prevent backdrop clicks from dismissing editing dialogs.
- Rename custom icons without changing their stable identifiers or existing artwork; add confirmed individual page deletion directly from thumbnails.
- Import multiple raster images through the image picker or canvas drag-and-drop (SVG also supported on drop), preserve image aspect ratios and stored resolution, arrange each batch in a non-overlapping grid within the visible area, select the inserted objects and undo placement as a single action. Existing limits: 30 files per batch, 5 MB per file.
- Retain earlier v26.13.9.14 improvements and all 910 CC0 illustrations. Native PDF editing still has explicit unsupported-operation fallbacks; physical-device testing remains outstanding.

## v26.13.9.14-dev — 2026-12-09

Cumulative increments v26.13.9 through v26.13.9.14:

- Bar plots: live preview, collapsed advanced settings, per-point size/color/opacity/jitter and beeswarm layout, independent bar styling and proportional Y-axis headroom.
- Text and geometry: preserve selected formatting when replacing text; batch text fitting; separate text-content and text-box alignment; independent width/height, corner radii and per-object centered resizing; preserve selection on Escape and nested icon edits.
- Export: optional artwork cropping with physical margins; corrected line/arrow alignment; independent fill and stroke opacity; preserve textures in Boolean combinations.
- PDF: support inactive soft masks, compatible transparency groups, open filled/stroked paths and compound contours with PDF fill rules. Strict import still rejects unsupported effects; raster fallback remains explicit.
- Workspace: reusable SVG rendering and thumbnail caching, paginated layers, custom-icon deletion, clipboard shortcuts with same-size cross-page placement, multi-page selection/deletion and bounded zoom interception.
- Capacity: 50,000 objects per page with warning at 5,000; retain nested editable geometry and reject excessive insertion without silently truncating.
- Branching connectors: smaller trunk, branch and head sizes, shared editing and grouped transformations with independent branch editing.
- All 910 CC0 illustrations unchanged; archived v26.9.2 and Zenodo DOI unchanged. Targeted desktop/mobile viewport tests; full CI and actual PDF.js/physical-device testing remain outstanding.

## v26.13.8-dev — 2026-12-08

Cumulative development preview (v26.12 through v26.13.8):

- Native text boxes, in-place range formatting, text fitting/wrapping, ordered alignment, repeatable transforms, panning and keyboard tools.
- Editable PDF import and append, with explicit raster fallback for unsupported content; preserve per-page dimensions and add configurable tiled raster quality and vector-oriented print export.
- Preserve supported rectangular clipping masks and dashed PDF strokes as native editable properties.
- Improve text baseline spacing, HEX color and typography inspector editing; remember successful native project file handles and add movable editing windows.
- Add group-scoped selection, configurable pasteboard margins, per-category/series/individual bar colors, custom-icon painted bounds repair and screen-space short-line endpoint handles.
- Keep the 15 audited artwork scripts unchanged (910 CC0 illustrations); retain the existing build pipeline and v26.9.2 archival release.
- Correct startup order for icon previews and page thumbnails; test precise A4 dimensions rather than integer-rounded design pixels.
- This remains a development build. Full regression and real-device validation are not yet established.

## v26.11 public preview — 2026-12-04

- Share object transforms with Bézier editing overlays; correct rotated resize anchor math.
- Extend canvas zoom to 1,600%, preserve fractional position and adapt default outlines when shrinking native shapes.
- Add editable vector texture fills with six patterns, export and native copy/paste support.
- Copy selected artwork as native SCiFi clipboard text and transparent PNG when supported; provide selection SVG download fallback.
- Preserve 910 CC0 artworks and the archived v26.9.2 release. Browser/OS clipboard compatibility varies; external app paste and physical mobile devices are not independently validated.

## v26.10 public preview — 2026-12-04

- Add Shift-constrained 1:1 geometric drawing and a persistent Draw toggle for desktop and touch; Circle stays circular.
- Lower native geometric shape minimum to 0.1 design px, support decimal dimensions, adaptive tiny outlines and screen-space selection handles.
- Add permanent canvas zoom, Fit, 100%, displayed/export size and clean publication-width preview with DPI estimates.
- Preserve project format, existing resize modifiers, and all 910 CC0 illustrations. Full release validation is gated by CI; no new Zenodo archive is claimed.

## v26.9.2 public release — 2026-12-01

- Consolidate the v26 Biological Studio generators and all three new native artwork collections.
- Complete authorized CC0 dedication for 135 Scientific Concepts & Workflows variants; 910 built-in variants total (471 original, 145 Visual Essentials, 159 Laboratory Essentials, 135 workflow).
- Preserve all v26.9.1 geometry, icon IDs, software MIT and third-party notices.
- Expand build, provenance and smoke-test inventory checks. Six targeted desktop/mobile regression suites and 18 script syntax checks passed locally; broader and real-device validation remains pending.

## v22.1 public preview — 2026-11-27

- Restore 414 independently constructed, developer-authorized CC0 illustrations; retain all 57 existing developmental records unchanged (471 total).
- Restore molecular families, subcategory filters, organoids and developmental cell categories.
- Bind the added per-icon provenance to audited source blobs; preserve native editable geometry and IDs.
- Rebuild the offline standalone; leave unresolved and branded artwork private.

## v22.0 public preview — 2026-11-27

- First clean public distribution of the SCiFi editor, based on the v21 workspace and vector tools.
- 34 embryogenesis and 23 Carnegie stage illustrations, with original editable geometry retained.
- Blank starting canvas, one developmental workflow template, editable paths, shapes, text, synthetic plots, icon editing, local projects and SVG/PNG export.
- Original private artwork collections and templates requiring rights review omitted, including manufacturer-specific artwork.
- MIT software license, CC0 developmental artwork and separate interface-glyph notices.
- Automated geometry, JavaScript syntax and Chromium smoke tests passed before publication. This is a preview, not a fully validated stable release.
