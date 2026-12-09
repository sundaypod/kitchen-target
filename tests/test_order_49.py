from pathlib import Path
import xml.etree.ElementTree as ET

SVG_PATH = Path(__file__).resolve().parents[1] / "projects" / "scratchpad" / "baby_elephant.svg"


def _strip_ns(tag: str) -> str:
    return tag.split("}", 1)[-1] if "}" in tag else tag


def test_baby_elephant_svg_exists_and_is_valid_xml():
    assert SVG_PATH.exists(), f"Missing {SVG_PATH}"
    content = SVG_PATH.read_text(encoding="utf-8")
    root = ET.fromstring(content)
    assert _strip_ns(root.tag) == "svg", "Root element must be <svg>"
    view_box = root.attrib.get("viewBox")
    assert view_box, "SVG must define a viewBox attribute"
    parts = view_box.replace(",", " ").split()
    assert len(parts) == 4, "viewBox must have 4 numeric values"
    width, height = float(parts[2]), float(parts[3])
    assert width > 0 and height > 0, "viewBox dimensions must be positive"


def test_baby_elephant_has_required_anatomy_parts():
    root = ET.fromstring(SVG_PATH.read_text(encoding="utf-8"))
    ids = {el.attrib["id"].lower() for el in root.iter() if "id" in el.attrib}
    all_ids_joined = " ".join(sorted(ids))

    for part in ("head", "ear", "trunk", "eye", "leg", "tail"):
        assert any(part in i for i in ids), (
            f"Expected SVG to contain an element/group with id referencing '{part}', "
            f"found ids: {sorted(ids)}"
        )


def test_baby_elephant_has_rich_vector_geometry():
    root = ET.fromstring(SVG_PATH.read_text(encoding="utf-8"))
    shapes = [
        el
        for el in root.iter()
        if _strip_ns(el.tag) in {"path", "circle", "ellipse", "rect", "polygon"}
    ]
    assert len(shapes) >= 10, f"Expected at least 10 vector shape elements, found {len(shapes)}"
    paths = [el for el in root.iter() if _strip_ns(el.tag) == "path"]
    assert len(paths) >= 2, "Expected at least 2 <path> elements (e.g. curved trunk, tail, body/ears)"
