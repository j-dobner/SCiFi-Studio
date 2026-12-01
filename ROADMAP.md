# SCiFi Studio development roadmap

Current milestone: v26.9.2 — Biological Studio and 910 CC0 native illustration variants. MIT software; separate Lucide ISC / Feather MIT notices.

Develop and review one small increment at a time. Every increment must include an updated roadmap, acceptance checklist, cumulative new-chat handover, standalone HTML, actual editor previews, editable examples where applicable, provenance and test evidence. Public releases require explicit authorization.

| Version | Proposed increment | Acceptance focus |
| --- | --- | --- |
| 27.1 | Save any eligible selection directly as custom icon | Single/group/multi-selection; floating More, context menu and Create; no forced grouping; normalized bounds and intact native geometry, selection unchanged, Cancel/Escape |
| 27.2 | Custom library management | Rename, edit, duplicate, delete, collections, tags, search; stable IDs; built-ins read-only |
| 27.3 | Optional persistent local library | Restart/restore, collision handling, backups, storage failure, explicit removal; no silent data loss |
| 27.4 | Custom families and variants | Style selection, metadata, ordering and compatible older imports |
| 27.5 | Import/export and pack management | Preview, selective export, validation, provenance, copy/skip/replace |
| 27.6 | Custom icon workflow QA | Real editable figures, desktop/mobile regression and accessibility |
| 28.1–28.5 | Scientific templates | Browse/preview/insert; native workflow and graphical abstract templates; user templates, panel layouts, editable examples |
| 29.1–29.5 | Usability and publication workflow | Keyboard/touch/physical pen, performance, global formatting, export preflight and user review |
| 30.1–30.5 | Consolidation, QA and documentation | Code/schema audit, full regression CI, real browser/device tests, user documentation and release candidate |

## Constraints
- Improve existing tools rather than duplicate workflows. Preserve old projects, artwork IDs and native editability.
- Offline-first, self-contained application; no unnecessary dependencies or schema changes.
- Independently constructed generic native artwork, actual SCiFi previews, per-record provenance and explicit CC0 clearance. No raster substitution or unauthorized commercial artwork.
- No raw microscopy-processing expansion for now.
- Scientific diagrams are schematic, not validated experimental data or diagnostic models.
- Browser storage is best effort; always support portable project/pack backups.

## Acceptance checklist for every increment
- [ ] Verify baseline version/checksum and exact scope.
- [ ] Preserve old projects, native shapes, IDs and license metadata.
- [ ] Test Save/Cancel/Escape, undo/redo, invalid inputs, compatibility and import/export.
- [ ] Test desktop and emulated mobile; disclose physical-device and cross-browser gaps.
- [ ] Check syntax, inventory/provenance, and affected regression suites; retain logs and fix blockers.
- [ ] Deliver standalone, actual previews, editable demo where applicable, test report and cumulative handover ZIP.
- [ ] Update roadmap/checklist/handover with latest state and next proposed increment.
- [ ] Only after publication authorization: update source, validator, documentation and release; verify CI and public download before marking published.

Next: v27.1 — direct save selection as reusable icon.
