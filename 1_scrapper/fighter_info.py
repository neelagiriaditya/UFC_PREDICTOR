from concurrent.futures import ThreadPoolExecutor
import threading
from bs4 import BeautifulSoup
import requests
from fake_useragent import UserAgent
from urllib3.util.retry import Retry
from requests.adapters import HTTPAdapter
import pandas as pd
import numpy as np
import os
from pathlib import Path

ua = UserAgent()
chrome = ua.chrome

MAX_THREADS = 20
HEADER = {
    'User-Agent' : chrome
}

def create_session():
    session = requests.Session()
    retry_strat = Retry(
        total=10,
        backoff_factor=7,
        status_forcelist= [429, 500, 502, 503, 504],
        allowed_methods=['GET']
    )
    adapter = HTTPAdapter(max_retries= retry_strat)
    session.mount('https://', adapter)
    session.mount('http://', adapter)
    return session

session = create_session()


BASE_DIR = Path(__file__).resolve().parents[1]
file_path_of_all_fights = BASE_DIR / "2_datasets" / "fight_details.csv"
log_file_path = BASE_DIR / "log" / "unprocessed_fighter_links.txt"  
dest_file_path = BASE_DIR / "2_datasets" / "fighter_details.csv"


df = pd.read_csv(file_path_of_all_fights)
fighter_detail_data = []
lock = threading.Lock()

r_fighter_id = df['r_id'].unique()
b_fighter_id = df['b_id'].unique()
all_ids = list(set(list(r_fighter_id) + list(b_fighter_id)))

base_url = "http://ufcstats.com/fighter-details/"
def get_data(items):
    idx, id = items
    try:
        response = session.get(base_url+id, headers= HEADER, timeout=15)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, "lxml")
        
        # ID FOR MAPPING
        fighter_id = id
        
        # NAMES
        fighter_name = soup.find('span', class_ = 'b-content__title-highlight').text.strip()
        fighter_nick_name = soup.find('p', class_ = "b-content__Nickname").text.strip()
        
        # RECORD DETAILS
        fighter_record = soup.find('span', class_= "b-content__title-record").text.replace("Record:", "").strip().split('-')
        fighter_wins = int(fighter_record[0].split()[0])
        fighter_losses = int(fighter_record[1].split()[0])
        fighter_draws = int(fighter_record[2].split()[0])
        
        # Details
        detail_list = soup.find_all('li', class_ = "b-list__box-list-item b-list__box-list-item_type_block")
        
        try:
            height = detail_list[0].text.replace("Height:", "").strip().replace("'", "").replace('"', '').split()
            height = round((int(height[0]) * 12 + int(height[1])) * 2.54, 2)
            
        except:
            height = None
        
        try:
            weight = detail_list[1].text.replace("Weight:", "").strip().replace(" lbs", "")
            weight = round(float(weight) * 0.45359237, 2)
            
        except:
            weight = None
        
        try:
            reach = detail_list[2].text.replace("Reach:", "").strip().replace('"', "")
            reach = round(int(reach) * 2.54, 2)
        except:
            reach = None
            
        try:
            stance = detail_list[3].text.replace("STANCE:", "").strip()
            stance = stance if stance != "" else None
        except:
            stance = None
        
        try:
            dob = detail_list[4].text.replace("DOB:", "").strip()
            dob = dob if dob != "--" else None
        except:
            dob = None
            
        splm = float(detail_list[5].text.replace("SLpM:", "").strip())
        str_acc = int(detail_list[6].text.replace("Str. Acc.:", "").strip().replace("%", ""))
        sapm = float(detail_list[7].text.replace("SApM:", "").strip())
        str_def = int(detail_list[8].text.replace("Str. Def:", "").strip().replace("%", ""))
        td_avg = float(detail_list[10].text.replace("TD Avg.:", "").strip())
        td_acc = int(detail_list[11].text.replace("TD Acc.:", "").strip().replace("%", ""))
        td_def = int(detail_list[12].text.replace("TD Def.:", "").strip().replace("%", ""))
        sub_avg = float(detail_list[13].text.replace("Sub. Avg.:", "").strip())
        
        # Making The Data
        data_dic = {
            "id" : fighter_id,
            "name" : fighter_name,
            "nick_name" : fighter_nick_name,
            "wins" : fighter_wins,
            "losses" : fighter_losses,
            "draws" : fighter_draws,
            "height" : height,
            "weight" : weight,
            "reach" : reach,
            "stance" : stance,
            "dob" : dob,
            "splm" : splm,
            "str_acc" : str_acc,
            "sapm" : sapm,
            "str_def" : str_def,
            "td_avg" : td_avg,
            "td_avg_acc" : td_acc,
            "td_def" : td_def,
            "sub_avg" : sub_avg
        }
        with lock:
            fighter_detail_data.append(data_dic)
            print(f"Scrapped {base_url+id}. {idx+1}/{len(all_ids)}")
            idx += 1
    except Exception as e:
        print(f"Cannot process the link {base_url+id}. Skipping this link. {e}")
        # TAKE CARE LATER IF UNPROCESSSED
        with open(log_file_path, 'w') as f:
            f.write(base_url+id+"\n")
        return


with ThreadPoolExecutor(max_workers=MAX_THREADS) as executor:
    results = [executor.submit(get_data, items) for items in enumerate(all_ids)] 
    for r in results:
        r.result()    

if fighter_detail_data:
    pd.DataFrame(data= fighter_detail_data).to_csv(dest_file_path, index= False)
    print(f"Successfully saved {len(fighter_detail_data)} fighters")
else:
    print("No Data Scrapped")