import requests
import json
from tqdm import tqdm
from typing import Dict, Optional, Tuple


class YouTubeDataExtractor:
    """A class to extract YouTube channel data and video statistics."""
    
    BASE_URL = "https://www.googleapis.com/youtube/v3"
    
    def __init__(self, api_key: str, channel_id: str):
        self.api_key = api_key
        self.channel_id = channel_id
        self.channel_analysis = None
        self.video_list = None
    
    def get_channel_analysis(self) -> Optional[Dict]:
        """Fetch and return channel statistics."""
        endpoint = f"{self.BASE_URL}/channels"
        params = {
            "part": "statistics",
            "id": self.channel_id,
            "key": self.api_key
        }
        
        try:
            response = requests.get(endpoint, params=params)
            response.raise_for_status()
            data = response.json()
            
            if "items" in data and data["items"]:
                self.channel_analysis = data["items"][0]["statistics"]
            else:
                self.channel_analysis = None
                
        except requests.exceptions.RequestException as e:
            print(f"Error fetching channel data: {e}")
            self.channel_analysis = None
            
        return self.channel_analysis
    
    def get_channel_videos(self, limit: int = 50) -> Optional[Dict]:
        """Fetch and return detailed information about channel videos."""
        channel_videos = self._get_channel_videos(limit=limit)
        
        if not channel_videos:
            self.video_list = None
            return None
        
        parts = ["snippet", "statistics", "contentDetails"]
        
        for video_id in tqdm(channel_videos, desc="Processing videos"):
            for part in parts:
                data = self._get_single_video_data(video_id, part)
                if data:
                    channel_videos[video_id].update(data)
        
        self.video_list = channel_videos
        return channel_videos
    
    def _get_single_video_data(self, video_id: str, part: str) -> Optional[Dict]:
        """Fetch specific data for a single video."""
        endpoint = f"{self.BASE_URL}/videos"
        params = {
            "part": part,
            "id": video_id,
            "key": self.api_key
        }
        
        try:
            response = requests.get(endpoint, params=params)
            response.raise_for_status()
            data = response.json()
            
            if "items" in data and data["items"]:
                return data["items"][0][part]
            else:
                return None
                
        except requests.exceptions.RequestException as e:
            print(f"Error fetching video data for {video_id}: {e}")
            return None
    
    def _get_channel_videos(self, limit: Optional[int] = None) -> Dict:
        """Fetch list of videos from the channel."""
        endpoint = f"{self.BASE_URL}/search"
        params = {
            "key": self.api_key,
            "channelId": self.channel_id,
            "part": "id",
            "order": "date"
        }
        
        if limit is not None and isinstance(limit, int):
            params["maxResults"] = str(limit)
        
        videos, next_page_token = self._get_channel_videos_per_page(endpoint, params)
        
        # Limit the number of pages to process
        max_pages = 10
        page_count = 0
        
        while next_page_token and page_count < max_pages:
            params["pageToken"] = next_page_token
            next_videos, next_page_token = self._get_channel_videos_per_page(endpoint, params)
            videos.update(next_videos)
            page_count += 1
        
        return videos
    
    def _get_channel_videos_per_page(self, endpoint: str, params: Dict) -> Tuple[Dict, Optional[str]]:
        """Fetch a single page of video results."""
        videos = {}
        next_page_token = None
        
        try:
            response = requests.get(endpoint, params=params)
            response.raise_for_status()
            data = response.json()
            
            if "items" in data:
                for item in data["items"]:
                    if item["id"]["kind"] == "youtube#video":
                        video_id = item["id"]["videoId"]
                        videos[video_id] = {}
                
                next_page_token = data.get("nextPageToken")
                
        except requests.exceptions.RequestException as e:
            print(f"Error fetching video list: {e}")
        
        return videos, next_page_token
    
    def dump(self, channel_title: Optional[str] = None) -> None:
        """Save collected data to a JSON file."""
        if self.channel_analysis is None or self.video_list is None:
            print("No data to dump. Please fetch data first.")
            return
        
        merged_data = {
            self.channel_id: {
                "channel_analysis": self.channel_analysis,
                "video": self.video_list
            }
        }
        
        # Use provided channel title or default to channel ID
        filename = f"{channel_title or self.channel_id}.json"
        
        try:
            with open(filename, 'w') as f:
                json.dump(merged_data, f, indent=4)
            print(f"JSON file created: {filename}")
        except IOError as e:
            print(f"Error writing to file: {e}")


