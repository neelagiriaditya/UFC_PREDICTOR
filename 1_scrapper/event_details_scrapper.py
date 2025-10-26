from bs4 import BeautifulSoup
import requests
from fake_useragent import UserAgent
from urllib3.util.retry import Retry
from requests.adapters import HTTPAdapter

ua = UserAgent()
chrome = ua.chrome

HEADER = {
    "User-Agent": chrome
}

def create_session():
    session = requests.Session()
    retry_strat = Retry(
        total= 7,
        backoff_factor=1,
        status_forcelist= [429, 500, 502, 503, 504],
        allowed_methods=['GET']
    )
    adapter = HTTPAdapter(max_retries=retry_strat)
    session.mount("https://", adapter=adapter)
    session.mount("http://", adapter=adapter)
    return session

session = create_session()

ufc_link = "http://ufcstats.com/statistics/events/completed?page=all"

respone = session.get(ufc_link)

text = respone.text
soup = BeautifulSoup(text, 'lxml')

event_links = soup.find_all('a', class_ = 'b-link b-link_style_black')

file_path = "1_scrapper/0_link-files/1_event_links.txt"

with open(file_path, 'w') as f:
    for idx, link in enumerate(event_links):
        f.write(link['href'] + '\n')
        print(f"Scrapped {idx+1} / {len(event_links)}. Link => {link['href']}")        