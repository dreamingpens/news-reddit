from app import get_reddit_posts_data, summarize_reddit_opinions

reddit_posts = get_reddit_posts_data("Trump tariffs on Africa and China", 10)
opinions = summarize_reddit_opinions(reddit_posts)
print(opinions)