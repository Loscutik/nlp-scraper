import os
import pandas as pd

from news_getters import get_main_news_url_all, get_paginated_news_url_all, get_sport_urls, get_article
from consts import data_dir, period, news_urls
class Articles:
    def __init__(self, period, start_indexes=None):
        import datetime
        self.period = period
        if start_indexes is None:
            self.start_indexes = [0 for _ in range(period)]
        else:
            if len(start_indexes) != period:
                raise ValueError(f'start_indexes must be of length {period}')
            else:
                self.start_indexes = start_indexes

        self.ends_indexes = self.start_indexes.copy()
        self.date_0 = datetime.date.today()
        self.articles = [{'uuid':[], 'URL': [], 'date': [], 'headline': [], 'text': []} for _ in range(period)]
        self.size = 0

    def add(self, article):
        import sys
        idx = (self.date_0 - article['date']).days
        for key in article.keys():
            self.articles[idx][key].append(article[key])
        self.ends_indexes[idx] += 1
        self.size += sys.getsizeof(article)

    def add_to_csv(self):
        for i, articles_dict in enumerate(self.articles):
            if len(articles_dict) > 0:
                df = pd.DataFrame(articles_dict, index=range(self.start_indexes[i], self.ends_indexes[i]))
                df.to_csv(f'{data_dir}{i}.csv', mode='a', header=False)
                if len(articles_dict['URL']) > 0:
                    print(f"\t{len(articles_dict['URL'])} articles are saved in {data_dir}{i}.csv with numbers from {self.start_indexes[i]} to {self.ends_indexes[i] - 1}")
                else:
                    print(f"\t0 articles are saved in {data_dir}{i}.csv")

# storage for articles
articles = Articles(period)

print('back up .csv files...')
for i in range(period):
    file_name = f'{data_dir}{i}.csv'
    try:
        os.remove(file_name+'.bak')
    except FileNotFoundError:
        pass
    os.rename(file_name, file_name+'.bak')
    with open(f'{data_dir}{i}.csv', 'w') as f:
        f.write('uuid,URL,date,headline,text\n')

print("collect articles' urls")
news_addresses = get_main_news_url_all(news_urls).union(get_paginated_news_url_all(news_urls[:-1], period))
print(f'collected {len(news_addresses)} urls')

Max_size = 50 * 1024
counter = 0
for i,address in enumerate(news_addresses):
    print(f'#{i}: scraping {address}')
    article = get_article(address, period)
    if article != None:
        counter+=1
        articles.add(article)
        if articles.size >= Max_size:
            print('save articles to .csv files')
            articles.add_to_csv()
            articles = Articles(period, articles.ends_indexes.copy())

articles.add_to_csv()
print(f'collected {counter} articles')



