# Targeted development regressions

Run after `python tools/build.py` and installing Playwright Chromium. Set CHROMIUM_PATH if using a system Chromium. The scripts use the generated standalone by default. Capacity is a stress test and may be slow. The PDF test uses synthetic operator sequences, not private research files. The full existing smoke suite remains separate. These tests are provided for targeted verification; CI's full smoke result is authoritative.

## Release-gated regressions (v26.13.9.15–18)

Run after building the standalone and installing `playwright` and `Pillow`. The workflow runs arrowheads.py, viewport-editing.py, library-pages.py and multi-file-import.py against the current standalone. Test fixtures are synthetic and do not include private research data.
