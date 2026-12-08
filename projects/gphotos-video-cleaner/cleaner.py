import datetime
from googleapiclient.discovery import build

class GPhotosCleaner:
    def __init__(self, credentials):
        self.service = build('photoslibrary', 'v1', credentials=credentials, static_discovery=False)

    def get_heavy_outdated_videos(self, older_than_days=365, min_pixels=2073600):
        videos = []
        cutoff_date = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=older_than_days)
        
        next_page_token = None
        while True:
            body = {
                "filters": {
                    "mediaTypeFilter": {
                        "mediaTypes": ["VIDEO"]
                    }
                }
            }
            if next_page_token:
                body["pageToken"] = next_page_token
                
            results = self.service.mediaItems().search(body=body).execute()
            
            items = results.get('mediaItems', [])
            for item in items:
                media_metadata = item.get('mediaMetadata', {})
                creation_time_str = media_metadata.get('creationTime')
                if not creation_time_str:
                    continue
                
                try:
                    creation_time_str = creation_time_str.replace('Z', '+00:00')
                    creation_time = datetime.datetime.fromisoformat(creation_time_str)
                    if creation_time.tzinfo is None:
                        creation_time = creation_time.replace(tzinfo=datetime.timezone.utc)
                except ValueError:
                    continue
                
                if creation_time > cutoff_date:
                    continue
                
                width = int(media_metadata.get('width', 0))
                height = int(media_metadata.get('height', 0))
                pixels = width * height
                
                if pixels >= min_pixels:
                    videos.append(item)
            
            next_page_token = results.get('nextPageToken')
            if not next_page_token:
                break
                
        return videos

    def delete_videos(self, video_ids):
        # Simulates the deletion of the provided video IDs
        pass

    def prompt_and_delete(self, videos):
        response = input("Delete these videos? (y/n): ")
        if response.strip().lower() == 'y':
            video_ids = [video['id'] for video in videos]
            self.delete_videos(video_ids)
