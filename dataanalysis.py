import json
import pandas as pd

file = "OutputData.json"

try:
    with open(file, 'r') as f:
        data = json.load(f)
    
    print(f"Successfully loaded data from {file}")
    
    # Extract channel and video data
    channel_id, stats = data.popitem()
    channel_stats = stats["channel_analysis"]
    video_stats = stats["video"]
    
    # Print channel statistics
    print("\n=== CHANNEL STATISTICS ===")
    print("Views =", channel_stats["viewCount"])
    print("Subscribers =", channel_stats["subscriberCount"])
    print("Videos =", channel_stats["videoCount"])
    
    # Process video statistics
    print("\n=== VIDEO STATISTICS ===")
    
    # Check if we have video data
    if not video_stats:
        print("No video data found!")
    else:
        # Sort videos by view count
        sorted_vids = sorted(video_stats.items(), 
                            key=lambda item: int(item[1].get("statistics", {}).get("viewCount", 0)), 
                            reverse=True)
        
        stats_vd = []
        for vid in sorted_vids:
            video_id = vid[0]                                                                
            title = vid[1]["title"]
            views = vid[1]["viewCount"]
            likes = vid[1]["likeCount"]
            comments = vid[1]["commentCount"]
            stats_vd.append([title, views, likes, comments])
        
        df = pd.DataFrame(stats_vd, columns=['Title', 'Views', 'Likes', 'Comments'])
        
        print(f"Found {len(df)} videos")
        print("\nTop 10 Most Viewed Videos:")
        print(df.head(10))
        
        # Additional statistics
        print("\n=== SUMMARY STATISTICS ===")
        print(f"Total Views: {df['Views'].astype(int).sum():,}")
        print(f"Average Views: {df['Views'].astype(int).mean():,.0f}")
        print(f"Most Viewed Video: '{df.iloc[0]['Title']}' with {df.iloc[0]['Views']} views")
        
        # Save to CSV for further analysis
        df.to_csv('video_analysis.csv', index=False)
        print("\nData saved to 'video_analysis.csv'")

except FileNotFoundError:
    print(f"Error: The file '{file}' was not found.")

except json.JSONDecodeError as e:
    print(f"Error: Invalid JSON format in '{file}': {e}")
     
except Exception as e:
    print(f"An unexpected error occurred: {e}")