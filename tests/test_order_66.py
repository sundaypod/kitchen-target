import subprocess
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent / "projects" / "scratchpad"
SCRIPT_PATH = PROJECT_DIR / "curl_google.sh"


def test_curl_google_script_exists():
    assert SCRIPT_PATH.exists(), f"Expected {SCRIPT_PATH} to exist"


def test_curl_google_output():
    result = subprocess.run(
        ["bash", str(SCRIPT_PATH)],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 0, f"Script failed with stderr: {result.stderr}"
    output = result.stdout.strip()
    assert len(output) > 0, "Expected non-empty curl output"
    assert "<html" in output.lower() or "google" in output.lower(), (
        "Expected HTML/Google content in curl output"
    )
