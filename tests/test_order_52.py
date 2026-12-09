from pathlib import Path
import xml.etree.ElementTree as ET

import pytest

PROJECT_DIR = Path(__file__).resolve().parent.parent / "projects" / "scratchpad"
SVG_FILES = ["baby_goat.svg", "baby_fox.svg", "baby_owl.svg"]
SHAPE_TAGS = {"path", "circle", "ellipse", "rect", "polygon", "polyline", "line"}


def _local_name(tag: str) -> str:
    return tag.split("}", 1)[-1] if "}" in tag else tag


@pytest.mark.parametrize("filename", SVG_FILES)
def test_svg_exists_and_is_valid(filename: str) -> None:
    svg_path = PROJECT_DIR / filename
    assert svg_path.exists(), f"Missing SVG file: {svg_path}"
    content = svg_path.read_text(encoding="utf-8").strip()
    assert content, f"SVG file is empty: {svg_path}"

    root = ET.fromstring(content)
    assert _local_name(root.tag) == "svg", f"Root element must be <svg>, got {root.tag}"
    assert "viewBox" in root.attrib, f"{filename} must define a viewBox attribute"

    shapes = [elem for elem in root.iter() if _local_name(elem.tag) in SHAPE_TAGS]
    assert len(shapes) >= 5, f"{filename} should contain at least 5 vector shape elements, found {len(shapes)}"
