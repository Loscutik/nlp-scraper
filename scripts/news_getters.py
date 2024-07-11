from bs4 import BeautifulSoup
import datetime
import requests
import re
import uuid


def printing_total_collected(func):
    def wrapper(*args, **kwargs):
        print('...', end=' ', flush=True)
        news_addresses = func(*args, **kwargs)
        print(f'collected: {len(news_addresses)} urls', end='\n')
        return news_addresses
    return wrapper

def get_main_news_url(url):

    html_text = requests.get(url).content
    soup = BeautifulSoup(html_text, 'lxml')
    news_sections = soup.find('main').find_all('div', class_=re.compile('GridWrapper'))
    article_urls = [a['href'] for sec in news_sections for a in sec.find_all('a') if 'live' not in a['href']]

    news_addresses = [article_url if article_url.startswith('http') else 'https://www.bbc.com' + article_url
                      for article_url in article_urls if '/video/' not in article_url]

    return news_addresses

@printing_total_collected
def get_main_news_url_all(urls):
    news_addresses = {address for url in urls for address in get_main_news_url(url)}
    return news_addresses


def is_article_date_in_period(anchor_soup, period, today):
    article_date = anchor_soup.find('span', class_=re.compile('Timestamp')).text[6:]
    # if the article is of the current day, it contains only time
    if len(article_date) == 0:
        return True
    # if the article is of the current year, it does not contain the year
    if len(article_date.split(' ')) == 2:
        article_date += f' {today.year}'
    return ((today - datetime.datetime.strptime(article_date, '%d %B %Y')).days <= period)


def get_article_href(anchor_soup):
    if ('live' not in anchor_soup['href']) and ('/video/' not in anchor_soup['href']):
        return (anchor_soup['href'] if anchor_soup['href'].startswith('http') else 'https://www.bbc.com' + anchor_soup['href'])
    return None


def get_paginated_news_url(url, period):

    if not url.startswith('http'):
        return []
    max_pages = 42

    news_addresses = []
    today = datetime.datetime.today()
    for page in range(2,max_pages+1):
        html_text = requests.get(url+f'?page={page}').content
        soup = BeautifulSoup(html_text, 'lxml')
        news_sections = soup.find_all('div', class_=re.compile('LinkPostContent'))
        is_in_period = True
        for sec in news_sections:
            anchor = sec.find('a')
            if not is_article_date_in_period(anchor, period, today):
                is_in_period = False
                break
            article_address = get_article_href(anchor)
            if article_address is not None:
                news_addresses.append(article_address)

        if not is_in_period:
            break
    return news_addresses

@printing_total_collected
def get_paginated_news_url_all(urls, period):
    news_addresses = {address for url in urls for address in get_paginated_news_url(url, period)}
    return news_addresses

@printing_total_collected
def get_sport_urls(url):
    import re

    html_text = requests.get(url).content
    soup = BeautifulSoup(html_text, 'lxml')
    anchors = soup.find_all('a', {'href': re.compile('articles')})
    article_urls = [a['href'] for a in anchors]
    news_addresses = [article_url if article_url.startswith('http') else 'https://www.bbc.com' + article_url
                      for article_url in article_urls if '/video/' not in article_url]

    return news_addresses

def get_article(url, period):
    html_text = requests.get(url).content
    soup = BeautifulSoup(html_text, 'lxml')
    text_divs = soup.find_all('div', {'data-component': 'text-block'})
    headline = soup.find('h1')
    if len(text_divs) ==0 or headline is None:
        print('\tthe article has no text. Discard.')
        return None

    else:
        print('\tparsing ...')
        headline = headline.text
        when = soup.find('time').text.split(',')[0]
        text = ' '.join([paragraph.text for text_div in text_divs for paragraph in text_div.find_all('p')])

        print(f'\tpublished: {when}')
        today = datetime.date.today()
        now_hour = datetime.datetime.today().hour
        if when == 'Just now' or 'minute' in when:
            date = today
        elif 'hour' in when:
            hours_ago = int(when.split(' ')[0])
            if now_hour >= hours_ago:
                date = today
            else:
                date = today - datetime.timedelta(days=1)
        elif 'day' in when:
            days_ago = int(when.split(' ')[0])
            if days_ago >= period:
                print(f'\tthe article is too old. Discard')
                return None
            date = today - datetime.timedelta(days=days_ago)
        else:
            try:
                date = datetime.datetime.strptime(when, '%d %B %Y')
            except ValueError:
                print(f'\twrong date format. Discard')
                return None
            date = datetime.date(date.year, date.month, date.day)
            if (today - date).days >= period:
                print(f'\tthe article is too old. Discard')
                return None
        print('\tsaved')
        return {'uuid': uuid.uuid4(), 'URL': url, 'date': date, 'headline': headline, 'text': text}


def get_article_using_Browserless(url, period): # tests are needed, see Browserless.io
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.common.exceptions import TimeoutException


    # Create a new instance of the Chrome driver
    #driver = webdriver.Chrome()

    print('\trequesting...')
    # driver.get(url)

    # Wait until the dynamic element(s) is/are loaded.
    #wait = WebDriverWait(driver, 7)  # wait up to 7 seconds
    #try:
    #    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, 'div[data-component="text-block"]')))
    #except TimeoutException:
    #    print('\tthe article has no text. Discard.')
    #    return None

    options = {
        "url": url,
        "waitForSelector": {
            "selector": "div[data-component='text-block']",
            "timeout": 5000
        },
        "rejectResourceTypes": ["image"],
        "rejectRequestPattern": ["/^.*\\.(css)"],
    }

    html_text = requests.request(
        url="http://localhost:3000/content?token=TRY_IT",
        method='POST',
        headers={"Content-Type": "application/json"},
        json=options
    ).text
    if 'TimeoutError' in html_text:
        print('\tthe article has no text. Discard.')
        return None

    else:
        print('\tparsing ...')
        # Get the HTML of the page and create a BeautifulSoup object
        #soup = BeautifulSoup(driver.page_source, 'lxml')
        soup = BeautifulSoup(html_text, 'lxml')
        when = soup.find('time').text
        headline = soup.find('h1').text
        paragraphs = soup.find_all('div', {'data-component': "text-block"})

        text = ' '.join([paragraph.text for paragraph in paragraphs])
        #driver.quit()
        print(f'\tpublished: {when}')
        today = datetime.date.today()
        if 'minutes' in when or 'hours' in when:
            date = today
        elif 'day' in when:
            days_ago = int(when[0])
            if days_ago >= period:
                print(f'\tthe article is too old. Discard')
                return None
            date = today - datetime.timedelta(days=days_ago)
        else:
            print(f'\tthe article is too old. Discard')
            return None
        print('\tsaved')
        return {'uuid': uuid.uuid4(), 'URL': url, 'date': date, 'headline': headline, 'text': text}

def get_paginated_news_url_from_json_collection(url, period):

    import json
    if ~url.startswith('http'):
        return []
    json_text = requests.get(url).content
    json_obj = json.loads(json_text)

    news_addresses = []
    today = datetime.date.today()
    for data in json_obj['data']:
        if (today - datetime.datetime.strptime(data['lastPublishedAt'][:15], '%a %b %d %Y')
                .date()).days >= period:
            break
        news_addresses.append('https://www.bbc.com' + data['path'])

    return news_addresses

