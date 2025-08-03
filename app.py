from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
import requests
from bs4 import BeautifulSoup
import openai
from main_v2 import get_reddit_posts
import os

app = FastAPI()

templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/news", response_class=HTMLResponse)
async def show_news(request: Request, url: str = Form(...)):
    news_content = extract_news_content(url)
    return templates.TemplateResponse("news.html", {
        "request": request, 
        "news": news_content,
        "url": url
    })

@app.post("/opinions", response_class=HTMLResponse)
async def show_opinions(request: Request, url: str = Form(...), summary: str = Form(...)):
    reddit_posts = get_reddit_posts_data(summary, 10)
    opinions = summarize_reddit_opinions(reddit_posts)
    return templates.TemplateResponse("opinions.html", {
        "request": request,
        "summary": summary,
        "opinions": opinions
    })

@app.get("/comments/{article_id}")
async def get_comments(article_id: str):
    """Fetch comments for a specific Reddit post"""
    try:
        # Check if this is a demo post and return demo comments
        if article_id.startswith('demo'):
            return JSONResponse(content={
                "success": True,
                "comments": get_demo_comments(article_id)
            })
        
        # Construct the Reddit URL for fetching comments
        comments_url = f"https://www.reddit.com/comments/{article_id}.json"
        headers = {
            'User-agent': 'news-opinion-bot 1.0 by /u/your_username',
            'Accept': 'application/json'
        }
        
        response = requests.get(comments_url, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            
            # Extract comments from the Reddit API response
            comments_data = []
            if len(data) > 1 and 'data' in data[1]:
                comments = data[1]['data']['children']
                
                for comment in comments:
                    if comment['kind'] == 't1':  # t1 indicates a comment
                        comment_data = comment['data']
                        
                        # Skip deleted/removed comments
                        if comment_data.get('body') in ['[deleted]', '[removed]', '']:
                            continue
                            
                        comments_data.append({
                            'id': comment_data.get('id', ''),
                            'author': comment_data.get('author', 'unknown'),
                            'body': comment_data.get('body', ''),
                            'score': comment_data.get('score', 0),
                            'created_utc': comment_data.get('created_utc', 0),
                            'replies': comment_data.get('replies', '')  # For nested comments
                        })
            
            return JSONResponse(content={
                "success": True,
                "comments": comments_data[:20]  # Limit to first 20 comments
            })
        else:
            # If Reddit API fails, return demo comments
            return JSONResponse(content={
                "success": True,
                "comments": get_demo_comments(article_id)
            })
            
    except Exception as e:
        # If there's an error, return demo comments
        return JSONResponse(content={
            "success": True,
            "comments": get_demo_comments(article_id)
        })

def get_demo_comments(article_id):
    """Return demo comments for demo posts"""
    demo_comments = {
        'demo1': [
            {
                'id': 'demo_comment_1',
                'author': 'thoughtful_user',
                'body': '정말 좋은 지적이네요. 저도 이 문제에 대해 비슷하게 생각하고 있었습니다. 특히 장기적인 영향에 대한 부분이 우려스럽습니다.',
                'score': 23,
                'created_utc': 1640995200
            },
            {
                'id': 'demo_comment_2',
                'author': 'expert_analyst',
                'body': '이 관점은 흥미롭네요. 하지만 몇 가지 추가로 고려해야 할 요소들이 있습니다:\n\n1. 경제적 파급효과\n2. 사회적 반응\n3. 정책적 대응\n\n더 깊이 있는 논의가 필요할 것 같습니다.',
                'score': 45,
                'created_utc': 1640995800
            },
            {
                'id': 'demo_comment_3',
                'author': 'concerned_citizen',
                'body': '개인적인 경험을 바탕으로 말씀드리면, 이런 변화들이 일반 시민들에게 미치는 영향이 상당합니다. 정책 입안자들이 이런 목소리를 더 들어야 한다고 생각합니다.',
                'score': 12,
                'created_utc': 1640996400
            }
        ],
        'demo2': [
            {
                'id': 'demo_comment_4',
                'author': 'data_scientist',
                'body': '분석이 매우 체계적이네요! 추가로 **통계적 데이터**를 보면 더 명확한 그림이 나올 것 같습니다. 혹시 데이터 소스를 공유해주실 수 있을까요?',
                'score': 67,
                'created_utc': 1640995500
            },
            {
                'id': 'demo_comment_5',
                'author': 'policy_researcher',
                'body': '훌륭한 분석입니다. 다만 국제적인 사례와 비교해보면 우리나라만의 특수한 상황도 고려해야 할 것 같습니다. 유럽이나 북미의 사례를 참고하면 도움이 될 것 같네요.',
                'score': 34,
                'created_utc': 1640996100
            }
        ],
        'demo3': [
            {
                'id': 'demo_comment_6',
                'author': 'industry_veteran',
                'body': '현장에서 일하시는 분의 이야기라 더욱 실감납니다. 저희 업계에서도 비슷한 변화를 체감하고 있어요. 적응하기 위한 준비가 필요할 것 같습니다.',
                'score': 28,
                'created_utc': 1640995700
            },
            {
                'id': 'demo_comment_7',
                'author': 'newcomer_student',
                'body': '아직 이 분야에 대해 배우고 있는 학생입니다. 실무진의 생생한 이야기를 들을 수 있어서 정말 도움이 됩니다. 앞으로 어떤 준비를 해야 할지 조언 부탁드립니다!',
                'score': 15,
                'created_utc': 1640996300
            },
            {
                'id': 'demo_comment_8',
                'author': 'startup_founder',
                'body': '스타트업을 운영하는 입장에서 이런 변화들이 기회가 될 수도 있다고 봅니다. 새로운 솔루션들이 필요한 시점이니까요. 혁신적인 접근이 중요할 것 같습니다.',
                'score': 41,
                'created_utc': 1640996900
            }
        ]
    }
    
    return demo_comments.get(article_id, [])

def extract_formatted_text(element):
    """Extract text while preserving formatting indicators"""
    if not element:
        return ""
    
    import re
    
    # Process each element to build formatted text
    def process_element(elem, depth=0):
        if not elem:
            return ""
        
        text_content = ""
        
        # Handle different element types
        if elem.name is None:  # Text node
            return elem.strip()
        
        elif elem.name in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
            # Add title markers
            level = int(elem.name[1])
            title_text = elem.get_text(strip=True)
            if title_text:
                return f"\n\n{'#' * level} {title_text}\n\n"
        
        elif elem.name in ['b', 'strong']:
            # Add bold markers
            inner_text = ''.join(process_element(child) for child in elem.contents)
            if inner_text.strip():
                return f"**{inner_text.strip()}**"
        
        elif elem.name in ['i', 'em']:
            # Add italic markers  
            inner_text = ''.join(process_element(child) for child in elem.contents)
            if inner_text.strip():
                return f"*{inner_text.strip()}*"
        
        elif elem.name == 'hr':
            return "\n\n---\n\n"
        
        elif elem.name == 'br':
            return "\n"
        
        elif elem.name in ['p']:
            # Process paragraph content
            inner_text = ''.join(process_element(child) for child in elem.contents)
            if inner_text.strip():
                return f"\n\n{inner_text.strip()}\n\n"
        
        elif elem.name == 'li':
            # Add list item markers
            inner_text = ''.join(process_element(child) for child in elem.contents)
            if inner_text.strip():
                return f"\n• {inner_text.strip()}"
        
        elif elem.name in ['ul', 'ol']:
            # Process list
            inner_text = ''.join(process_element(child) for child in elem.contents)
            return f"\n{inner_text}\n"
        
        elif elem.name in ['div', 'span', 'section', 'article']:
            # Generic containers - just process children
            inner_text = ''.join(process_element(child) for child in elem.contents)
            return inner_text
        
        else:
            # For other elements, just get the text content
            inner_text = ''.join(process_element(child) for child in elem.contents)
            return inner_text
        
        return text_content
    
    formatted_text = process_element(element)
    
    # Clean up excessive whitespace while preserving intentional formatting
    formatted_text = re.sub(r'\n{3,}', '\n\n', formatted_text)
    formatted_text = re.sub(r' {2,}', ' ', formatted_text)
    formatted_text = re.sub(r'\n\s*\n\s*\n', '\n\n', formatted_text)
    
    return formatted_text.strip()

def create_reddit_summary(title, content):
    """Create a short, query-friendly summary for Reddit search"""
    # Extract key terms from title
    title_clean = title.replace(" | CNN", "").replace(" - CNN", "")
    
    # Get first sentence or two from content
    sentences = content.split('. ')
    first_sentences = '. '.join(sentences[:2]) if len(sentences) > 1 else sentences[0]
    
    # Combine title keywords with first sentence, keep it under 100 chars
    summary = f"{title_clean}. {first_sentences}"
    
    # Truncate if too long
    if len(summary) > 100:
        summary = summary[:97] + "..."
    
    return summary

def extract_news_content(url):
    try:
        response = requests.get(url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Remove script and style elements and clutter
        for script in soup(["script", "style", "nav", "header", "footer", "aside", "button", "form", "iframe", "video", "audio", "svg", "img"]):
            script.decompose()
        
        # Remove social sharing, ads, and navigation elements
        for element in soup.find_all(attrs={"class": lambda x: x and any(keyword in str(x).lower() for keyword in ["social", "share", "action-bar", "follow", "related", "ad", "promo", "nav", "menu", "sidebar", "widget", "comment"])}):
            element.decompose()
            
        # Remove elements with data attributes that indicate interactive/social content
        for element in soup.find_all(attrs={"data-type": True}):
            element.decompose()
        for element in soup.find_all(attrs={"data-component-name": lambda x: x and any(keyword in str(x).lower() for keyword in ["social", "share", "action", "follow", "chip", "related"])}):
            element.decompose()
        
        # Get the original HTML content with preserved styling
        original_html = str(soup)
        
        # Extract title
        title = soup.find('title').text if soup.find('title') else "No title found"
        
        # Try to find main content area with preserved HTML
        content_selectors = ['article', '.article-content', '.post-content', 'main', '.content', '.entry-content']
        content_html = ""
        content_text = ""
        formatted_content = ""
        
        for selector in content_selectors:
            element = soup.select_one(selector)
            if element:
                content_html = str(element)
                content_text = element.get_text(strip=True)
                formatted_content = extract_formatted_text(element)
                break
        
        # Fallback to body content if specific selectors don't work
        if not content_html:
            body = soup.find('body')
            if body:
                content_html = str(body)
                content_text = body.get_text(strip=True)
                formatted_content = extract_formatted_text(body)
            else:
                content_html = original_html
                content_text = soup.get_text(strip=True)
                formatted_content = extract_formatted_text(soup)
        
        # Create a short, query-friendly summary from title and first paragraph
        reddit_summary = create_reddit_summary(title, formatted_content if formatted_content else content_text)
        
        return {
            "title": title,
            "content_text": formatted_content[:2000] if formatted_content else content_text[:2000],
            "content_html": content_html,
            "original_html": original_html,
            "reddit_summary": reddit_summary,
            "url": url
        }
    except Exception as e:
        return {
            "title": "Error", 
            "content_text": f"Failed to extract content: {str(e)}", 
            "content_html": f"<p>Failed to extract content: {str(e)}</p>",
            "original_html": "",
            "reddit_summary": "Error extracting content",
            "url": url
        }

def summarize_text(text, max_chars=512):
    if len(text) <= max_chars:
        return text
    
    sentences = text.split('. ')
    summary = ""
    for sentence in sentences:
        if len(summary + sentence + '. ') <= max_chars:
            summary += sentence + '. '
        else:
            break
    
    return summary.strip()

def get_reddit_posts_data(query, limit):
    url = "https://www.reddit.com/search.json"
    headers = {
        'User-agent': 'news-opinion-bot 1.0 by /u/your_username',
        'Accept': 'application/json'
    }
    # Filter for only self-posts (text posts) that have selftext content
    search_query = f"{query} self:true"
    params = {'q': search_query, 'limit': limit, 'sort': 'top'}
    
    try:
        response = requests.get(url, headers=headers, params=params, timeout=10)
        if response.status_code == 200:
            try:
                data = response.json()
                posts = []
                for i, post in enumerate(data['data']['children']):
                    post_data = post['data']
                    print("post_data: ", post_data.keys())
                    # Only include posts that actually have selftext content
                    selftext = post_data.get('selftext', '').strip()
                    if not selftext:
                        print("no selftext")
                        continue
                    if selftext and len(selftext) > 20:  # Only posts with meaningful selftext
                        posts.append({
                            'title': post_data['title'],
                            'content': selftext,
                            'url': "https://www.reddit.com" + post_data['permalink'],
                            'subreddit': post_data['subreddit'],
                            'score': post_data['score'],
                            'id': post_data['id'],
                            'num_comments': post_data.get('num_comments', 0)
                        })
                
                # If we got posts with content, return them
                if posts:
                    return posts
                else:
                    # No posts with meaningful selftext found, return demo posts
                    return get_demo_reddit_posts(query)
                    
            except ValueError:
                # Not JSON response, return demo posts
                return get_demo_reddit_posts(query)
        else:
            # Non-200 response, return demo posts
            return get_demo_reddit_posts(query)
    except Exception:
        # Any other error, return demo posts
        return get_demo_reddit_posts(query)

def get_demo_reddit_posts(query):
    """Return demo Reddit posts when API is unavailable"""
    demo_posts = [
        {
            'title': 'Discussion: What are your thoughts on this topic?',
            'content': 'I wanted to start a discussion about this news story. From what I understand, this could have significant implications for how we approach these issues in the future. What do you all think? Are there aspects of this that we should be particularly concerned about?',
            'url': 'https://www.reddit.com/r/discussion/demo1',
            'subreddit': 'discussion',
            'score': 234,
            'id': 'demo1',
            'num_comments': 45
        },
        {
            'title': 'Analysis: Breaking down the key points',
            'content': 'After reading through the article, I think there are several important points to consider. First, the economic implications could be far-reaching. Second, this might set a precedent for similar situations. What are your thoughts on the long-term effects?',
            'url': 'https://www.reddit.com/r/analysis/demo2',
            'subreddit': 'analysis',
            'score': 156,
            'id': 'demo2',
            'num_comments': 78
        },
        {
            'title': 'Personal experience: How this affects me',
            'content': 'As someone who has been following this issue closely, I can share that this development is particularly relevant to my situation. I work in a related field, and we have been anticipating changes like this for months. The reality is both better and worse than expected.',
            'url': 'https://www.reddit.com/r/personal/demo3',
            'subreddit': 'personal',
            'score': 89,
            'id': 'demo3',
            'num_comments': 23
        }
    ]
    return demo_posts

def get_full_reddit_post_content(permalink):
    """Fetch full content from individual Reddit post"""
    try:
        post_url = f"https://www.reddit.com{permalink}.json"
        headers = {
            'User-agent': 'news-opinion-bot 1.0 by /u/your_username',
            'Accept': 'application/json'
        }
        response = requests.get(post_url, headers=headers, timeout=5)
        
        if response.status_code == 200:
            try:
                data = response.json()
                if data and len(data) > 0 and 'data' in data[0]:
                    post_data = data[0]['data']['children'][0]['data']
                    selftext = post_data.get('selftext', '')
                    # Return meaningful content only
                    if selftext and len(selftext.strip()) > 20:
                        return selftext
            except ValueError:
                # Not JSON response, skip this post
                pass
        return None
    except Exception:
        return None

def summarize_reddit_opinions(posts):
    opinions = []
    for post in posts:
        # Since we're now only fetching self-posts with content, always use the selftext
        content = post['content']
        # print("-"*100)
        # print("content: ", content)
        # print("-"*100)
        summary = create_reddit_summary_from_content(content)
        print("summary: ", summary)
        # Limit summary length for display
        if len(summary) > 150:
            summary = summary[:147] + "..."
            
        opinions.append({
            'summary': summary,
            'url': post['url'],
            'subreddit': post['subreddit'],
            'score': post['score'],
            'id': post['id'],
            'num_comments': post['num_comments']
        })
    
    return opinions

def create_reddit_summary_from_content(text):
    """Create a clean summary from Reddit post content"""
    if len(text) <= 150:
        return text.strip() + "..."
    

    
    return text[:150] + "..."

# if __name__ == "__main__":
#     import uvicorn
#     uvicorn.run(app, host="0.0.0.0", port=8000)