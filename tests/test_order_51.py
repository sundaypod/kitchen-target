from pathlib import Path
import xml.etree.ElementTree as ET

SVG_PATH = Path(__file__).resolve().parent.parent / "projects" / "scratchpad" / "baby_capybara.svg"


def test_baby_capybara_svg_exists():
    assert SVG_PATH.exists(), f"Expected {SVG_PATH} to exist"
    assert SVG_PATH.stat().st_size > 200, "SVG file is unexpectedly small"


def test_baby_capybara_svg_valid_xml_and_structure():
    tree = ET.parse(SVG_PATH)
    root = tree.getroot()
    assert root.tag.endswith("svg"), f"Root element must be <svg>, got {root.tag}"
    assert "viewBox" in root.attrib, "SVG must define a viewBox attribute"

    shape_tags = {"path", "circle", "ellipse", "rect", "polygon", "polyline"}
    shapes = [
        elem for elem in root.iter()
        if elem.tag.split("}")[-1] in shape_tags
    ]
    assert len(shapes) >= 5, f"Expected at least 5 vector shapes, found {len(shapes)}"
