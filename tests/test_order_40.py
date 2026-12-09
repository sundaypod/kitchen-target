from pathlib import Path
import xml.etree.ElementTree as ET


SVG_PATH = Path('/workspace/projects/scratchpad/loading_circle.svg')


def test_loading_circle_svg_exists():
    assert SVG_PATH.exists(), f'Expected {SVG_PATH} to exist'
    assert SVG_PATH.stat().st_size > 0, 'SVG file must not be empty'


def test_loading_circle_svg_valid_xml_and_structure():
    content = SVG_PATH.read_text(encoding='utf-8')
    root = ET.fromstring(content)
    assert root.tag.endswith('svg'), f'Root tag must be svg, got {root.tag}'
    assert 'viewBox' in root.attrib, 'SVG must define a viewBox attribute'

    circles = [el for el in root.iter() if el.tag.endswith('circle')]
    assert len(circles) >= 1, 'SVG must contain at least one <circle> element'


def test_loading_circle_svg_has_animation():
    content = SVG_PATH.read_text(encoding='utf-8')
    has_smil = 'animateTransform' in content or 'animate' in content
    has_css = '@keyframes' in content or 'animation' in content
    assert has_smil or has_css, 'SVG must include rotation animation (SMIL or CSS)'
