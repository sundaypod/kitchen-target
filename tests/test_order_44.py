from pathlib import Path
import xml.etree.ElementTree as ET


def test_baby_elephant_svg_exists_and_valid():
    svg_path = Path(__file__).resolve().parents[1] / "projects" / "scratchpad" / "baby_elephant.svg"
    assert svg_path.exists(), f"Expected SVG file at {svg_path}"
    content = svg_path.read_text(encoding="utf-8")
    assert len(content.strip()) > 200, "SVG file should not be empty or trivial"

    root = ET.fromstring(content)
    assert root.tag.endswith("svg"), f"Root tag must be svg, got {root.tag}"
    assert "viewBox" in root.attrib, "SVG root must define a viewBox attribute"

    # Verify it contains multiple vector shape primitives
    shape_tags = {"path", "circle", "ellipse", "rect", "polygon"}
    shapes = [
        elem for elem in root.iter()
        if elem.tag.split("}")[-1] in shape_tags
    ]
    assert len(shapes) >= 6, f"Expected at least 6 shape elements for the baby elephant, found {len(shapes)}"
