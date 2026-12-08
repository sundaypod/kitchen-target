# GPhotos Video Cleaner

A Python tool to connect to Google Photos, identify outdated and heavy (high-resolution) videos, and prompt the user for bulk deletion to save storage space.

## Files

### `projects/gphotos-video-cleaner/requirements.txt`
Dependencies required for the Google Photos API:
```text
google-api-python-client
google-auth-httplib2
google-auth-oauthlib
```

### `projects/gphotos-video-cleaner/cleaner.py`
Contains the `GPhotosCleaner` class with the following methods:
- `__init__(self, credentials)`: Initializes the Google Photos API client using `googleapiclient.discovery.build('photoslibrary', 'v1', ...)`.
- `get_heavy_outdated_videos(self, older_than_days=365, min_pixels=2073600)`: Fetches media items, filtering for videos older than `older_than_days` and with a resolution (`width * height`) greater than or equal to `min_pixels` (default is 1080p).
- `delete_videos(self, video_ids)`: Simulates the deletion of the provided video IDs (since the official API restricts deleting user-uploaded media, this acts as a mockable action sink).
- `prompt_and_delete(self, videos)`: Prompts the user via CLI (`y/n`) to approve the deletion of the identified videos. If approved, calls `delete_videos`.