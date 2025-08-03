import requests

def get_reddit_posts(query, limit):
    """
    Fetches Reddit posts from all subreddits and returns their permalinks.
    """
    # Use the global search endpoint
    url = "https://www.reddit.com/search.json"
    
    headers = {'User-agent': 'your bot 0.2'} # It's good practice to update your bot version
    params = {
        'q': query,
        'limit': limit,
        'sort': 'top' # You can also sort by 'relevance', 'new', etc.
    }

    response = requests.get(url, headers=headers, params=params)

    if response.status_code == 200:
        data = response.json()
        posts = data['data']['children']
        print(f"Found {len(posts)} posts matching '{query}' across all of Reddit:\n")
        for post in posts:
            post_data = post['data']
            # Get the subreddit name and construct the full URL
            subreddit_name = post_data['subreddit']
            full_permalink = "https://www.reddit.com" + post_data['permalink']
            
            print(f"From r/{subreddit_name}: {full_permalink}")
    else:
        print(f"Error: {response.status_code}")
        print(response.text) # Print error text for debugging

# Example usage
get_reddit_posts("trump tariff policy", 10)