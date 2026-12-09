from pathlib import Path
import xml.etree.ElementTree as ET


def test_baby_elephant_body_ellipse_fill_red():
    svg_path = Path("projects/scratchpad/baby_elephant.svg")
    assert svg_path.exists(), f"Missing SVG file: {svg_path}"

    tree = ET.parse(svg_path)
    root = tree.getroot()

    ellipses = [
        elem
        for elem in root.iter()
        if elem.tag.endswith("ellipse")
    ]
    assert ellipses, "No <ellipse> elements found in baby_elephant.svg"

    red_ellipses = [
        elem for elem in ellipses if elem.attrib.get("fill", "").upper() == "#FF0000"
    ]
    assert red_ellipses, "Expected at least one <ellipse> (body) with fill='#FF0000'"
