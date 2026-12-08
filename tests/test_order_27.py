import sys
import os
import pytest
from unittest.mock import MagicMock, patch
from datetime import datetime, timedelta, timezone

# Add project to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../projects/gphotos-video-cleaner')))

from cleaner import GPhotosCleaner

@pytest.fixture
def mock_build():
    with patch('cleaner.build') as mock:
        yield mock

@pytest.fixture
def cleaner(mock_build):
    mock_creds = MagicMock()
    return GPhotosCleaner(mock_creds)

def test_get_heavy_outdated_videos(cleaner, mock_build):
    mock_service = mock_build.return_value
    
    now = datetime.now(timezone.utc)
    old_date = (now - timedelta(days=400)).strftime("%Y-%m-%dT%H:%M:%SZ")
    recent_date = (now - timedelta(days=10)).strftime("%Y-%m-%dT%H:%M:%SZ")
    
    mock_items = {
        "mediaItems": [
            # 1. Photo (should be ignored)
            {
                "id": "photo1",
                "mediaMetadata": {"creationTime": old_date, "photo": {}}
            },
            # 2. Recent Video (should be ignored due to age)
            {
                "id": "video_recent",
                "mediaMetadata": {
                    "creationTime": recent_date,
                    "width": "1920", "height": "1080",
                    "video": {}
                }
            },
            # 3. Old Low-Res Video (should be ignored due to size)
            {
                "id": "video_old_lowres",
                "mediaMetadata": {
                    "creationTime": old_date,
                    "width": "640", "height": "480",
                    "video": {}
                }
            },
            # 4. Old High-Res Video (TARGET)
            {
                "id": "video_old_heavy",
                "mediaMetadata": {
                    "creationTime": old_date,
                    "width": "3840", "height": "2160",
                    "video": {}
                }
            }
        ]
    }
    
    # Setup the deep mock for service.mediaItems().search().execute()
    mock_search = MagicMock()
    mock_search.execute.return_value = mock_items
    mock_media_items = MagicMock()
    mock_media_items.search.return_value = mock_search
    mock_service.mediaItems.return_value = mock_media_items
    
    videos = cleaner.get_heavy_outdated_videos(older_than_days=365, min_pixels=1920*1080)
    
    assert len(videos) == 1
    assert videos[0]['id'] == "video_old_heavy"

def test_prompt_and_delete_approved(cleaner):
    videos = [{'id': 'vid1'}, {'id': 'vid2'}]
    cleaner.delete_videos = MagicMock()
    
    with patch('builtins.input', return_value='y'):
        cleaner.prompt_and_delete(videos)
        
    cleaner.delete_videos.assert_called_once_with(['vid1', 'vid2'])

def test_prompt_and_delete_rejected(cleaner):
    videos = [{'id': 'vid1'}, {'id': 'vid2'}]
    cleaner.delete_videos = MagicMock()
    
    with patch('builtins.input', return_value='n'):
        cleaner.prompt_and_delete(videos)
        
    cleaner.delete_videos.assert_not_called()
