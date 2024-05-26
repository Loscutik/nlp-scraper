import requests
import json

options = {
            "url": "https://www.bbc.co.uk/news/videos/cnl4nrl5qlro",
            "waitForSelector": {
                            "selector": "div[data-component='text-block']",
                            "timeout": 5000
                        },
            "rejectResourceTypes": ["image"],
            "rejectRequestPattern": ["/^.*\\.(css)"],
        }

html = requests.request(
    url="http://localhost:3000/content?token=TRY_IT",
    method='POST',
    headers={"Content-Type": "application/json"},
    json=options
)

from bs4 import BeautifulSoup
html_text = requests.get('https://www.bbc.co.uk/news/world-europe-69001339').content
soup = BeautifulSoup(html_text, 'lxml')
print(soup.prettify())


