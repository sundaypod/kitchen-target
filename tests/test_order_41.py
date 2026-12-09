from pathlib import Path
import re
import xml.etree.ElementTree as ET


PROJECT_DIR = Path(__file__).resolve().parent.parent / "projects" / "scratchpad"
LOGO_PATH = PROJECT_DIR / "logo.svg"
README_PATH = PROJECT_DIR / "README.md"


def test_logo_svg_exists_and_is_valid_xml():
    assert LOGO_PATH.exists(), f"Expected logo at {LOGO_PATH}"
    content = LOGO_PATH.read_text(encoding="utf-8").strip()
    assert len(content) > 100, "logo.svg should not be empty or trivial"

    root = ET.fromstring(content)
    tag = root.tag.split("}")[-1]
    assert tag == "svg", f"Expected root tag 'svg', got '{tag}'"
    assert "viewBox" in root.attrib, "logo.svg must define a viewBox attribute"

    graphic_tags = {"rect", "path", "circle", "ellipse", "line", "polygon", "polyline"}
    found_graphics = [
        elem.tag.split("}")[-1]
        for elem in root.iter()
        if elem.tag.split("}")[-1] in graphic_tags
    ]
    assert len(found_graphics) >= 2, "logo.svg should contain vector graphic elements"


def test_readme_attaches_logo():
    assert README_PATH.exists(), f"Expected README at {README_PATH}"
    readme = README_PATH.read_text(encoding="utf-8")
    has_md_img = re.search(r"!\[[^\]]*\]\([^)]*logo\.svg[^)]*\)", readme) is not None
    has_html_img = re.search(r"<img[^>]+src=[\"'][^\"']*logo\.svg[\"']", readme) is not None
    assert has_md_img or has_html_img, "README.md must reference logo.svg as an image"
