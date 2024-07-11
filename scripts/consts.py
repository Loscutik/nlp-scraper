data_dir = '../data/'
result_dir = '../results/'
period = 8

# (url of news page, url of api for paginator)
news_urls = ['https://www.bbc.com/news/uk',
             'https://www.bbc.com/news/us-canada',
             'https://www.bbc.com/news/war-in-ukraine',
             'https://www.bbc.com/news/world/africa',
             'https://www.bbc.com/news/world/asia',
             'https://www.bbc.com/news/world/australia',
             'https://www.bbc.com/news/world/europe',
             'https://www.bbc.com/news/world/latin_america',
             'https://www.bbc.com/news/world/middle_east',
             'https://www.bbc.com/news/business',
             'https://www.bbc.com/news/technology',
             'https://www.bbc.com/news/entertainment_and_arts',
             'https://www.bbc.com/news/health',
             'https://www.bbc.com/news/science_and_environment',
             'https://www.bbc.com/sport',
             ]
json_data_for_pagenitor = ['https://web-cdn.api.bbci.co.uk/xd/content-collection/27d91e93-c35c-4e30-87bf-1bd443496470?page=0&size=100',
              'https://web-cdn.api.bbci.co.uk/xd/content-collection/db5543a3-7985-4b9e-8fe0-2ac6470ea45b?page=0&size=100',
              'https://web-cdn.api.bbci.co.uk/xd/content-collection/555e4b6e-6240-4526-8a00-fed231e6ff74?page=0&size=100',
              'https://web-cdn.api.bbci.co.uk/xd/content-collection/f7905f4a-3031-4e07-ac0c-ad31eeb6a08e?page=0&size=100',
              'https://web-cdn.api.bbci.co.uk/xd/content-collection/ec977d36-fc91-419e-a860-b151836c176b?page=0&size=100',
              'https://web-cdn.api.bbci.co.uk/xd/content-collection/3307dc97-b7f0-47be-a1fb-c988b447cc72?page=0&size=100',
              'https://web-cdn.api.bbci.co.uk/xd/content-collection/e2cc1064-8367-4b1e-9fb7-aed170edc48f?page=0&size=100',
              'https://web-cdn.api.bbci.co.uk/xd/content-collection/16d132f4-d562-4256-8b68-743fe23dab8c?page=0&size=100',
              'https://web-cdn.api.bbci.co.uk/xd/content-collection/b08a1d2f-6911-4738-825a-767895b8bfc4?page=0&size=100',
              'https://web-cdn.api.bbci.co.uk/xd/content-collection/beffe963-0dbb-4be6-9271-7b4106242d1b?page=0&size=100',
              'https://web-cdn.api.bbci.co.uk/xd/content-collection/092c7c94-aa9b-4933-9349-eb942b3bde77?page=0&size=100',
              'https://web-cdn.api.bbci.co.uk/xd/content-collection/6d50eb9d-ee20-40fe-8e0f-f506d6a02b78?page=0&size=100',
              'https://web-cdn.api.bbci.co.uk/xd/content-collection/98529df5-2749-4618-844f-96431b3084d9?page=0&size=100',
              'https://web-cdn.api.bbci.co.uk/xd/content-collection/9f0b9075-b620-4859-abdc-ed042dd9ee66?page=0&size=100',
            ]

