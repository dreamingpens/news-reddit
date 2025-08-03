while 1:
    # google news crawling
    url = "https://www.washingtonpost.com/world/2025/08/01/ukraine-russia-kyiv-death-toll/"
    req = requests.get(url)
    content = req.content
    soup = BeautifulSoup(content, 'html.parser')

    # last page check
    if soup.select('div.BNeawe.vvjwJb') == []: break

    title_list = [t.text for t in soup.select('div.BNeawe.vvjwJb')]  # title
    url_list = []

    # url
    for u in soup.select('a'):
        for t in title_list:
            if t in u.text:
                temp_url = urllib.parse.unquote(u['href'])
                temp_url = re.findall('http\S+&sa',temp_url)[0][:-3]
                url_list.append(temp_url)

    # article
    for ind, news_url in enumerate(url_list):
        try:
            article = Article(url=news_url)
            article.download()
            article.parse()    
            news_article = article.text
        except:  # ssl error
            driver.get(news_url)
            article.download(input_html=driver.page_source)
            article.parse()
            news_article = article.text

        news_df = pd.concat([news_df, pd.DataFrame([[title_list[ind], news_article, news_url]])])

    news_df[0] = news_df[0].apply(lambda x: re.sub('\s+',' ',x))
    news_df = news_df.reset_index(drop=True)

    page_num += 10
    news_df.to_excel('news_crawling.xlsx', index=False)

news_df.columns = ['제목','본문','URL']
