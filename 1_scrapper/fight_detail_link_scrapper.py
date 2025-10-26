from bs4 import BeautifulSoup
import requests
import pandas as pd
import threading
from fake_useragent import UserAgent
from urllib3.util.retry import Retry
from requests.adapters import HTTPAdapter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os

ua = UserAgent()
chrome = ua.chrome

FIGHT = "http://1e49bc5171d173577ecd-1323f4090557a33db01577564f60846c.r80.cf1.rackcdn.com/fight.png"
PERF = "http://1e49bc5171d173577ecd-1323f4090557a33db01577564f60846c.r80.cf1.rackcdn.com/perf.png"
SUB = "http://1e49bc5171d173577ecd-1323f4090557a33db01577564f60846c.r80.cf1.rackcdn.com/sub.png"
KO = "http://1e49bc5171d173577ecd-1323f4090557a33db01577564f60846c.r80.cf1.rackcdn.com/ko.png"
BELT = "http://1e49bc5171d173577ecd-1323f4090557a33db01577564f60846c.r80.cf1.rackcdn.com/belt.png"

MAX_THREADS = 15
HEADER = {"User-Agent": chrome}

def create_session():
    session = requests.Session()
    retry_strat = Retry(
        total=10,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=['GET']
    )
    adapter = HTTPAdapter(max_retries=retry_strat)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session

session = create_session()
BASE_DIR = Path(__file__).resolve().parents[1] 
event_link_path = BASE_DIR / "1_scrapper" / "0_link-files" / "1_event_links.txt"
fight_link_path = BASE_DIR / "1_scrapper" / "0_link-files" / "2_fight-links.txt"
destn_file_path = BASE_DIR / "2_datasets" / "winner_details.csv"

# event_link_path = "E:/UFC_PREDICTOR/1_scrapper/0_link-files/1_event_links.txt"
# fight_link_path = "E:/UFC_PREDICTOR/1_scrapper/0_link-files/2_fight-links.txt"
# destn_file_path = "E:/UFC_PREDICTOR/2_datasets/winner_details.csv"

fight_links_all = []
winner_names = []
lock = threading.Lock()

with open(event_link_path, 'r') as f:
    links = f.readlines()

def get_data(idx_link_tuple):
    idx, link = idx_link_tuple
    link = link.strip()
    try:
        response = session.get(link, headers=HEADER, timeout=60)
        response.raise_for_status()
    except Exception as e:
        print(f"[{idx+1}] Failed: {link} => {e}")
        return

    soup = BeautifulSoup(response.text, 'lxml')
    event_id = link[-16:]
    date_loc_list = soup.find_all('li', 'b-list__box-list-item')
    date = date_loc_list[0].text.replace("Date:", "").strip()
    location = date_loc_list[1].text.replace("Location:", "").strip()

    fight_links = soup.find_all('tr', class_='b-fight-details__table-row b-fight-details__table-row__hover js-fight-details-click')
    temp_links = []
    temp_winners = []
        
    for i in fight_links:
        winner_name = None
        winner_id = None
        w_l_d = i.find('i', class_="b-flag__text").text
        fight_id = i['data-link'][-16:]
        if w_l_d == "win":
            players = i.find('td', class_="b-fight-details__table-col l-page_align_left")
            players = players.find_all('a', class_="b-link b-link_style_black")
            winner_name = players[0].text.strip()
            winner_id = players[0]['href'][-16:]
        td = i.find_all('td', class_ ='b-fight-details__table-col l-page_align_left')[1]
        division = td.p.get_text(strip=True)
        
        title_fight = 0
        fight_bonus = 0
        perf_bonus = 0
        ko_bonus = 0
        sub_bonus = 0
        
        imgs = td.p.find_all('img')
        for img in imgs:
            if img['src'] == BELT:
                title_fight = 1
            if img['src'] == FIGHT:
                fight_bonus = 1
            if img['src'] == SUB:
                sub_bonus = 1
            if img['src'] == KO:
                ko_bonus = 1
            if img['src'] == PERF:
                perf_bonus = 1
        
        temp_links.append(i['data-link'] + '\n')
        temp_winners.append({
            "event_id": event_id,
            "fight_id": fight_id,
            "date": date,
            "location": location,
            'division' : division,
            "title_fight" : title_fight,
            "fight_bonus" : fight_bonus,
            "perf_bonus" : perf_bonus,
            "ko_bonus" : ko_bonus,
            "sub_bonus" : sub_bonus,
            "winner": winner_name,
            "winner_id": winner_id
        })

    with lock:
        fight_links_all.extend(temp_links)
        winner_names.extend(temp_winners)
        print(f"[{idx + 1}/{len(links)}] Scraped: {link}")


with ThreadPoolExecutor(max_workers=MAX_THREADS) as executor:
    results = [executor.submit(get_data, (idx, link)) for idx, link in enumerate(links)]
    for r in results:
        r.result()

with open(fight_link_path, 'w') as f:
    for link in fight_links_all:
        f.write(link)

pd.DataFrame(data=winner_names).to_csv(destn_file_path, index=False)

# print(f"Scrapped {len()}")
print(pd.DataFrame(data=winner_names))