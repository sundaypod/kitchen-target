import subprocess
import sys
import cleaner


def test_get_project_status():
    assert hasattr(cleaner, "get_project_status"), "cleaner.py must define get_project_status()"
    status = cleaner.get_project_status()
    assert isinstance(status, dict)
    assert status.get("project") == "gphotos-video-cleaner"
    assert status.get("voice_over_received") is True
    summary = status.get("summary", "").lower()
    assert "google photos" in summary
    assert "video" in summary


def test_cli_status_flag():
    result = subprocess.run(
        [sys.executable, cleaner.__file__, "--status"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, f"Expected exit code 0, got {result.returncode}: {result.stderr}"
    output = result.stdout.lower()
    assert "gphotos-video-cleaner" in output
    assert "google photos" in output
    assert "video" in output
