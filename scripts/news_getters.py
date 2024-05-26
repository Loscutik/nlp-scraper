from bs4 import BeautifulSoup
import datetime
import uuid


def get_main_news_url(url):
    import requests

    html_text = requests.get(url).content
    soup = BeautifulSoup(html_text, 'lxml')
    news_sections = (soup.find('main').find_all('div', {'type': "article"}))
    print(news_sections[0])
    articles = []
    for section in news_sections:
        articles += section.find_all('a')
    print(articles[0])
    news_addresses = ['https://www.bbc.com' + article['href'] for article in articles if
                      '/video/' not in article['href']]

    return news_addresses


def get_main_news_url_all(urls):
    print('...')
    news_addresses = {address for url in urls for address in get_main_news_url(url[0])}
    return news_addresses


def get_paginated_news_url(url, period):
    import requests
    import json

    json_text = requests.get(url).content
    json_obj = json.loads(json_text)

    news_addresses = []
    for data in json_obj['data']:
        if (datetime.date.today() - datetime.datetime.strptime(data['lastPublishedAt'][:15], '%a %b %d %Y')
                .date()).days >= period:
            break
        news_addresses.append('https://www.bbc.com' + data['path'])

    return news_addresses


def get_paginated_news_url_all(urls, period):
    print('...')
    news_addresses = {address for url in urls for address in get_paginated_news_url(url[1], period)}
    return news_addresses


def get_article(url, period):
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.common.exceptions import TimeoutException

    import requests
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
