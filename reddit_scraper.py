import pandas as pd
import requests

def get_reddit_data(keyword, limit=100):
    posts = []
    
    # Using Reddit's public JSON endpoint - no API key needed!
    url = f"https://www.reddit.com/search.json?q={keyword}&limit={limit}&sort=new"
    
    headers = {"User-Agent": "Mozilla/5.0"}
    
    try:
        response = requests.get(url, headers=headers)
        data = response.json()
        
        for post in data["data"]["children"]:
            post_data = post["data"]
        posts.append({
    "title": post_data.get("title", ""),
    "text": post_data.get("selftext", ""),
    "score": post_data.get("score", 0),
    "created": pd.to_datetime(post_data.get("created_utc", 0), unit='s'),
    "subreddit": post_data.get("subreddit", ""),
    "url": "https://www.reddit.com" + post_data.get("permalink", ""),
    "image": post_data.get("thumbnail", "")
})
            
    except Exception as e:
        print(f"Error fetching data: {e}")
        # Fallback to CSV if Reddit is unavailable
        df = pd.read_csv("Twitter_Data.csv", encoding="latin-1")
        df = df[["clean_text", "category"]].dropna()
        df = df[df["clean_text"].str.contains(keyword, case=False, na=False)]
        df = df.head(limit)
        df["title"] = df["clean_text"]
        df["text"] = df["clean_text"]
        df["score"] = 0
        df["created"] = pd.Timestamp.now()
        df["subreddit"] = "Twitter"
        return df
    
    df = pd.DataFrame(posts)
    
    if df.empty:
        print("No Reddit results found, using CSV fallback")
        df = pd.read_csv("Twitter_Data.csv", encoding="latin-1")
        df = df[["clean_text", "category"]].dropna()
        df = df[df["clean_text"].str.contains(keyword, case=False, na=False)]
        df = df.head(limit)
        df["title"] = df["clean_text"]
        df["text"] = df["clean_text"]
        df["score"] = 0
        df["created"] = pd.Timestamp.now()
        df["subreddit"] = "Twitter"
        return df
    
    df["clean_text"] = df["title"] + " " + df["text"]
    return df