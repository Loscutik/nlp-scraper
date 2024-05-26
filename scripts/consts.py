data_dir = '../data/'
result_dir = '../results/'
period = 9

# (url of news page, url of api for paginator)
news_urls = [('https://www.bbc.com/news/uk',
              'https://web-cdn.api.bbci.co.uk/xd/content-collection/27d91e93-c35c-4e30-87bf-1bd443496470?page=0&size=100'),
             ('https://www.bbc.com/news/world',
              'https://web-cdn.api.bbci.co.uk/xd/content-collection/27d91e93-c35c-4e30-87bf-1bd443496470?page=0&size=100'),
             #('https://www.bbc.com/sport',),  # no paginator
             ('https://www.bbc.com/business',
              'https://web-cdn.api.bbci.co.uk/xd/content-collection/beffe963-0dbb-4be6-9271-7b4106242d1b?page=0&size=100'),
             ('https://www.bbc.com/innovation',
              'https://web-cdn.api.bbci.co.uk/xd/content-collection/092c7c94-aa9b-4933-9349-eb942b3bde77?page=0&size=100'),
             ('https://www.bbc.com/culture',
              'https://web-cdn.api.bbci.co.uk/xd/content-collection/6d50eb9d-ee20-40fe-8e0f-f506d6a02b78?page=0&size=100'),
             ('https://www.bbc.com/travel',
              'https://web-cdn.api.bbci.co.uk/xd/content-collection/98529df5-2749-4618-844f-96431b3084d9?page=0&size=100'),
             ('https://www.bbc.com/future-planet',
              'https://web-cdn.api.bbci.co.uk/xd/content-collection/9f0b9075-b620-4859-abdc-ed042dd9ee66?page=0&size=100')]

