"""Build the offline standalone from the public editor and approved artwork scripts."""
import re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
NEW = {"laboratory-essentials": "scifi-lab-essentials-review", "scientific-workflows": "scifi-workflow-essentials-review", "visual-essentials": "scifi-visual-essentials-review"}
def build():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    def inline(match):
        path = ROOT / match.group(1)
        js = path.read_text(encoding="utf-8")
        if re.search(r"</script", js, re.I):
            raise ValueError("Unexpected closing script tag")
        if path.stem in NEW:
            return f'<script id="{NEW[path.stem]}">' + js + "</script>"
        return "<script>\n" + js + "</script>"
    html, count = re.subn(r'<script src="(artwork/[a-zA-Z0-9_-]+\.js)"></script>', inline, html)
    if count != 15 or re.search(r"<script\b[^>]*\bsrc\s*=", html):
        raise ValueError("Unexpected external script")
    return html
if __name__ == "__main__":
    (ROOT / "SCiFi-Studio.html").write_text(build(), encoding="utf-8")
    print("Built SCiFi-Studio.html")
