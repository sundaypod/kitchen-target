# gphotos-video-cleaner

## Voice Note Response
Yes, I can hear your voice note clearly! Right now we are working on **`gphotos-video-cleaner`**, a Python CLI tool designed to scan a Google Photos library, identify old high-resolution videos, and simulate bulk deletion only after explicit user approval.

## Specification
Update `projects/gphotos-video-cleaner/cleaner.py` to expose a project status helper and CLI flag while preserving all existing Google Photos video cleaning functionality:

1. **`get_project_status()` function** in `projects/gphotos-video-cleaner/cleaner.py`:
   - Returns a dictionary containing:
     - `"project"`: `"gphotos-video-cleaner"`
     - `"voice_over_received"`: `True`
     - `"summary"`: human-readable description stating we are working on the Google Photos old/high-resolution video cleaner CLI with simulated bulk deletion after user approval.
2. **`--status` CLI flag** in `projects/gphotos-video-cleaner/cleaner.py`:
   - Running `python cleaner.py --status` prints a clear status message including `gphotos-video-cleaner` and a summary of what the tool is currently working on (identifying old, high-resolution videos in Google Photos and simulating bulk deletion), and exits with code `0` without requiring Google OAuth credentials.

## Exact File Paths
- `projects/gphotos-video-cleaner/cleaner.py`
- `projects/gphotos-video-cleaner/requirements.txt`