import pytest
import os

# Assume the SVG files are in the same directory as the test file for simplicity in this example.
# In a real scenario, you might want to copy them to a test-specific directory or use a fixture.

# Define the path to the directory containing the SVG files relative to the workspace root.
SVG_DIR = "projects/scratchpad/"

@pytest.fixture(scope="module")
def svg_files():
    # List of expected SVG files, including the new one.
    expected_files = [
        "baby_fox.svg",
        "loading_circle.svg",
        "baby_goat.svg",
        "baby_capybara.svg",
        "baby_elephant.svg",
        "baby_owl.svg",
        "logo.svg",
        "baby_orangutan.svg", # The new file to be tested
    ]
    return expected_files

def test_svg_files_exist(svg_files):
    """Tests that all expected SVG files exist in the scratchpad directory."""
    for filename in svg_files:
        file_path = os.path.join(SVG_DIR, filename)
        assert os.path.exists(file_path), f"SVG file not found: {file_path}"

def test_baby_orangutan_svg_content():
    """Tests that the baby_orangutan.svg file has basic SVG structure."""
    file_path = os.path.join(SVG_DIR, "baby_orangutan.svg")
    assert os.path.exists(file_path), f"SVG file not found: {file_path}"
    with open(file_path, "r") as f:
        content = f.read()
        assert "<svg" in content
        assert ">" in content # Basic check for closing tag
        # Add more specific checks if needed, e.g., for specific elements or attributes
        assert "<path" in content or "<circle" in content or "<rect" in content, "SVG should contain drawing elements."
