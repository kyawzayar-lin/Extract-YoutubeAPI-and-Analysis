from Youtube_API_Data.dataextraction import YouTubeDataExtractor


if __name__ == "__main__":
    API_KEY = "AIzaSyBIOn7cSIqwxTMfW1BWOFABRsBJO6Eoq7Q"
    CHANNEL_ID = "UC8_RSKwbU1OmZWNEoLV1tQg"
    
    extract = YouTubeDataExtractor(API_KEY, CHANNEL_ID)
    
    # Get channel statistics
    channel_stats = extract.get_channel_analysis()
    
    # Get video data
    video_data = extract.get_channel_videos(limit=10)
    
    # Save to file
    extract.dump("OutputData")