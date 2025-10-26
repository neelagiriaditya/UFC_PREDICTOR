from bs4 import BeautifulSoup
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import pandas as pd
import numpy as np
import threading
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
from fake_useragent import UserAgent

# Session with retries mechanim
def create_session():
    session = requests.Session()
    retry_strategy = Retry(
        total=2,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504], 
        allowed_methods=["GET"]
    )
    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session

MAX_THREADS = 5
HEADERS = {
    "User-Agent": UserAgent().random,
}

destn_file_path = "E:/UFC_PREDICTOR/2_datasets/fight_details.csv"
fight_links_path = "E:/UFC_PREDICTOR/1_scrapper/0_link-files/2_fight-links.txt"

BASE_DIR = Path(__file__).resolve().parents[1]
destn_file_path = BASE_DIR / "2_datasets" / "fight_details.csv"
fight_links_path = BASE_DIR / "1_scrapper" / "0_link-files" / "2_fight-links.txt"

fight_details = []
round_by_round = []
lock = threading.Lock()
session = create_session()


with open(fight_links_path, 'r') as f:
    fight_links = f.readlines()

total_links = len(fight_links)
    
def get_data(tup):
    idx, fight_link = tup
    link = fight_link.strip()
    try:
        response = session.get(link, headers=HEADERS, timeout=60)
        response.raise_for_status() 

        soup = BeautifulSoup(response.text, 'lxml')
        
        # event name
        event_name = soup.find('a', class_ = "b-link").text.strip()
        # event id
        event_id = soup.find('a', class_ = "b-link")['href'][-16:]
        # fight id
        fight_id = link[-16:]
        
        # fighter names
        fighter_nams = soup.find_all('a', class_ = 'b-link b-fight-details__person-link')
        r_name = fighter_nams[0].text.strip()
        b_name = fighter_nams[1].text.strip()
        
        # fighter ids
        r_id = fighter_nams[0]['href'].strip()[-16:]
        b_id = fighter_nams[1]['href'].strip()[-16:]
        
        # title fight & division
        division_info = soup.find('i', class_= 'b-fight-details__fight-title').text.lower()
        is_title_fight = 0
        if 'title' in division_info:
            is_title_fight = 1
        division_info = division_info.replace('ufc', "")
        division_info = division_info.replace("title", "")
        division_info = division_info.replace("bout", "").strip()
        
        # method
        method = soup.find('i', style = 'font-style: normal').text.strip()
        
        
        p_tag_with_fight_detail = soup.find('p', class_ = "b-fight-details__text")
        fight_details_list = p_tag_with_fight_detail.find_all('i', class_ = 'b-fight-details__text-item')
        # finish-round
        finish_round = int(fight_details_list[0].text.lower().replace("round:", "").strip())
        # match-time
        match_timestamp = fight_details_list[1].text.lower().replace("time:", "").strip()
        match_timestamp_splited = match_timestamp.split(":")
        match_time_sec = int(match_timestamp_splited[0]) * 60 + int(match_timestamp_splited[-1])
        # total-round
        total_rounds = fight_details_list[2].text.lower().replace("time format:", "").strip()
        if total_rounds == "No Time Limit".lower():
            total_rounds = None
        else :
            total_rounds = int(total_rounds[0])
        # referee
        referee = fight_details_list[3].text.replace("Referee:", "").strip()
        
        
        # totals, SIG. STR.
        tables = soup.find_all('table', style = "width: 745px")
        
        # TOTALS TABLE
        if len(tables) > 0:
            rr_data = {}
            table1 = tables[0]
            
            td_1_list = table1.find_all('td', class_ = 'b-fight-details__table-col')
            # KD
            kd_players = td_1_list[1].text.split()
            r_kd, b_kd = int(kd_players[0]), int(kd_players[1])
            # sig. str.
            sig_str_players = td_1_list[2].text.split() 
            r_sig_str_landed = int(sig_str_players[0])
            r_sig_str_atmpted = int(sig_str_players[2])
            b_sig_str_landed = int(sig_str_players[3])
            b_sig_str_atmpted = int(sig_str_players[5])
            # sig_str_acc
            sig_str_acc = td_1_list[3].text.split() 
            r_sig_str_acc = int(sig_str_acc[0].replace("%", "")) if sig_str_acc[0] != "---" else None
            b_sig_str_acc = int(sig_str_acc[1].replace("%", "")) if sig_str_acc[1] != "---" else None
            # total-str
            total_str = td_1_list[4].text.split() 
            r_total_str_landed = int(total_str[0])
            r_total_str_atmpted = int(total_str[2])
            b_total_str_landed = int(total_str[3])
            b_total_str_atmpted = int(total_str[5])
            # total-str-acc
            r_total_str_acc, b_total_str_acc = None, None
            try:
                r_total_str_acc = int(round(r_total_str_landed / r_total_str_atmpted, 2) * 100)
            except:
                pass
            try:
                b_total_str_acc = int(round(b_total_str_landed / b_total_str_atmpted, 2) * 100)
            except:
                pass
            # TD
            td_players = td_1_list[5].text.split() 
            r_td_landed = int(td_players[0])
            r_td_atmpted = int(td_players[2])
            b_td_landed = int(td_players[3])
            b_td_atmpted = int(td_players[5])
            # td_acc
            td_acc = td_1_list[6].text.split() 
            r_td_acc = int(td_acc[0].replace("%", "")) if td_acc[0] != "---" else None
            b_td_acc = int(td_acc[1].replace("%", "")) if td_acc[1] != "---" else None
            # sub. att
            sub_att = td_1_list[7].text.split()
            r_sub_att, b_sub_att = int(sub_att[0]), int(sub_att[1])
            # rev
            rev = td_1_list[8].text.split()
            r_rev, b_rev = int(rev[0]), int(rev[1])
            # Ctrl
            ctrl = td_1_list[9].text.split()
            r_ctrl = ctrl[0].split(":")
            r_ctrl = int(r_ctrl[0]) * 60 + int(r_ctrl[1]) if r_ctrl[0] != '--' else None
            b_ctrl = ctrl[1].split(":")
            b_ctrl = int(b_ctrl[0]) * 60 + int(b_ctrl[1]) if b_ctrl[0] != '--' else None
            
            
            
            # SIG. STR. TABLE
            table2 = tables[1]
            td_2_list = table2.find_all('td', class_ = 'b-fight-details__table-col')
            
            
            # HEAD
            head_list = td_2_list[3].text.split() 
            r_head_landed = int(head_list[0])
            r_head_atmpted = int(head_list[2])
            b_head_landed = int(head_list[3])
            b_head_atmpted = int(head_list[5])
            # HEAD
            r_head_acc, b_head_acc = None, None
            try:
                r_head_acc = int(round(r_head_landed / r_head_atmpted, 2) * 100)
            except:
                pass
            try:
                b_head_acc = int(round(b_head_landed / b_head_atmpted, 2) * 100)
            except:
                pass
            
            # BODY
            body_list = td_2_list[4].text.split() 
            r_body_landed = int(body_list[0])
            r_body_atmpted = int(body_list[2])
            b_body_landed = int(body_list[3])
            b_body_atmpted = int(body_list[5])
            # BODY ACC
            r_body_acc, b_body_acc = None, None
            try:
                r_body_acc = int(round(r_body_landed / r_body_atmpted, 2) * 100)
            except:
                pass
            try:
                b_body_acc = int(round(b_body_landed / b_body_atmpted, 2) * 100)
            except:
                pass
            
            # LEG
            leg_list = td_2_list[5].text.split() 
            r_leg_landed = int(leg_list[0])
            r_leg_atmpted = int(leg_list[2])
            b_leg_landed = int(leg_list[3])
            b_leg_atmpted = int(leg_list[5])
            # LEG ACC
            r_leg_acc, b_leg_acc = None, None
            try:
                r_leg_acc = int(round(r_leg_landed / r_leg_atmpted, 2) * 100)
            except:
                pass
            try:
                b_leg_acc = int(round(b_leg_landed / b_leg_atmpted, 2) * 100)
            except:
                pass
            
            # DISTANCE
            dist_list = td_2_list[6].text.split() 
            r_dist_landed = int(dist_list[0])
            r_dist_atmpted = int(dist_list[2])
            b_dist_landed = int(dist_list[3])
            b_dist_atmpted = int(dist_list[5])
            # DIST ACC
            r_dist_acc, b_dist_acc = None, None
            try:
                r_dist_acc = int(round(r_dist_landed / r_dist_atmpted, 2) * 100)
            except:
                pass
            try:
                b_dist_acc = int(round(b_dist_landed / b_dist_atmpted, 2) * 100)
            except:
                pass
            
            # CLINCH
            clinch_list = td_2_list[7].text.split() 
            r_clinch_landed = int(clinch_list[0])
            r_clinch_atmpted = int(clinch_list[2])
            b_clinch_landed = int(clinch_list[3])
            b_clinch_atmpted = int(clinch_list[5])
            # CLINCH ACC
            r_clinch_acc, b_clinch_acc = None, None
            try:
                r_clinch_acc = int(round(r_clinch_landed / r_clinch_atmpted, 2) * 100)
            except:
                pass
            try:
                b_clinch_acc = int(round(b_clinch_landed / b_clinch_atmpted, 2) * 100)
            except:
                pass
            
            # Ground
            ground_list = td_2_list[8].text.split() 
            r_ground_landed = int(ground_list[0])
            r_ground_atmpted = int(ground_list[2])
            b_ground_landed = int(ground_list[3])
            b_ground_atmpted = int(ground_list[5])
            # Ground ACC
            r_ground_acc, b_ground_acc = None, None
            try:
                r_ground_acc = int(round(r_ground_landed / r_ground_atmpted, 2) * 100)
            except:
                pass
            try:
                b_ground_acc = int(round(b_ground_landed / b_ground_atmpted, 2) * 100)
            except:
                pass
            
            
        else:
            r_kd,b_kd = None, None
            r_sig_str_landed,b_sig_str_landed = None, None
            r_sig_str_atmpted,b_sig_str_atmpted = None, None
            r_sig_str_acc,b_sig_str_acc = None, None
            r_total_str_landed,b_total_str_landed = None, None
            r_total_str_atmpted,b_total_str_atmpted = None, None
            r_total_str_acc,b_total_str_acc = None, None
            r_td_landed,b_td_landed= None, None
            r_td_atmpted,b_td_atmpted = None, None
            r_td_acc,b_td_acc= None, None
            r_sub_att,b_sub_att= None, None
            r_ctrl,b_ctrl= None, None
            
            r_head_landed , b_head_landed = None, None
            r_head_atmpted , b_head_atmpted = None, None
            r_head_acc , b_head_acc = None, None
            r_body_landed , b_body_landed = None, None
            r_body_atmpted , b_body_atmpted = None, None
            r_body_acc , b_body_acc = None, None
            r_leg_landed , b_leg_landed = None, None
            r_leg_atmpted , b_leg_atmpted = None, None
            r_leg_acc , b_leg_acc = None, None
            r_dist_landed , b_dist_landed = None, None
            r_dist_atmpted , b_dist_atmpted = None, None
            r_dist_acc , b_dist_acc = None, None
            r_clinch_landed , b_clinch_landed = None, None
            r_clinch_atmpted , b_clinch_atmpted= None, None
            r_clinch_acc , b_clinch_acc = None, None
            r_ground_landed , b_ground_landed = None, None
            r_ground_atmpted , b_ground_atmpted = None, None
            r_ground_acc , b_ground_acc = None, None
            r_landed_head_per , b_landed_head_per = None, None
            r_landed_body_per , b_landed_body_per= None, None
            r_landed_leg_per , b_landed_leg_per = None, None
            r_landed_dist_per , b_landed_dist_per = None, None
            r_landed_clinch_per , b_landed_clinch_per = None, None
            r_landed_ground_per , b_landed_ground_per = None, None
        
        # LANDED-head&dist
        try:
            r_landed_head_and_dist_list = soup.find_all('i', class_= "b-fight-details__charts-num b-fight-details__charts-num_style_red b-fight-details__charts-num_pos_left js-red")
            r_landed_head_per = int(r_landed_head_and_dist_list[0].text.strip().replace("%", ""))
            r_landed_dist_per = int(r_landed_head_and_dist_list[1].text.strip().replace("%", ""))
            b_landed_head_and_dist_list = soup.find_all('i', class_= "b-fight-details__charts-num b-fight-details__charts-num_style_blue b-fight-details__charts-num_pos_right js-blue")
            b_landed_head_per = int(b_landed_head_and_dist_list[0].text.strip().replace("%", ""))
            b_landed_dist_per = int(b_landed_head_and_dist_list[1].text.strip().replace("%", ""))
        except:
            r_landed_head_per, r_landed_dist_per = None, None
            b_landed_head_per, b_landed_dist_per = None, None
        # LANDED-Body&Clinch
        try:
            r_landed_body_and_clinch_list = soup.find_all('i', class_= "b-fight-details__charts-num b-fight-details__charts-num_style_dark-red b-fight-details__charts-num_pos_left js-red")
            r_landed_body_per = int(r_landed_body_and_clinch_list[0].text.strip().replace("%", ""))
            r_landed_clinch_per = int(r_landed_body_and_clinch_list[1].text.strip().replace("%", ""))
            b_landed_body_and_clinch_list = soup.find_all('i', class_= "b-fight-details__charts-num b-fight-details__charts-num_style_dark-blue b-fight-details__charts-num_pos_right js-blue")
            b_landed_body_per = int(b_landed_body_and_clinch_list[0].text.strip().replace("%", ""))
            b_landed_clinch_per = int(b_landed_body_and_clinch_list[1].text.strip().replace("%", ""))
        except:
            r_landed_body_per, r_landed_clinch_per = None, None
            b_landed_body_per, b_landed_clinch_per = None, None
            
        # LANDED-leg&ground
        try:
            r_landed_leg_and_ground_list = soup.find_all('i', class_= "b-fight-details__charts-num b-fight-details__charts-num_style_light-red b-fight-details__charts-num_pos_left js-red")
            r_landed_leg_per = int(r_landed_leg_and_ground_list[0].text.strip().replace("%", ""))
            r_landed_ground_per = int(r_landed_leg_and_ground_list[1].text.strip().replace("%", ""))
            b_landed_leg_and_ground_list = soup.find_all('i', class_= "b-fight-details__charts-num b-fight-details__charts-num_style_light-blue b-fight-details__charts-num_pos_right js-blue")
            b_landed_leg_per = int(b_landed_leg_and_ground_list[0].text.strip().replace("%", ""))
            b_landed_ground_per = int(b_landed_leg_and_ground_list[1].text.strip().replace("%", ""))
        except:
            # pass
            r_landed_leg_per, r_landed_ground_per = None, None
            b_landed_leg_per, b_landed_ground_per = None, None
            
        
        # MAKING THE DATA
        data_dic = {
            "event_name" : event_name,
            "event_id" : event_id,
            "fight_id" : fight_id,
            "r_name" : r_name,
            "r_id" : r_id,
            "b_name" : b_name,
            "b_id" : b_id,
            # "title_fight" : is_title_fight,
            "method" : method,
            "finish_round" : finish_round,
            "match_time_sec" : match_time_sec,
            "total_rounds" : total_rounds,
            "referee" : referee,
            "r_kd" : r_kd,
            "r_sig_str_landed" : r_sig_str_landed,
            "r_sig_str_atmpted" : r_sig_str_atmpted,
            "r_sig_str_acc" : r_sig_str_acc,
            "r_total_str_landed" : r_total_str_landed,
            "r_total_str_atmpted" : r_total_str_atmpted,
            "r_total_str_acc" : r_total_str_acc,
            "r_td_landed" : r_td_landed,
            "r_td_atmpted" : r_td_atmpted,
            "r_td_acc" : r_td_acc,
            "r_sub_att" : r_sub_att,
            'r_rev' : r_rev,
            "r_ctrl" : r_ctrl,
            "r_head_landed" : r_head_landed,
            "r_head_atmpted" : r_head_atmpted,
            "r_head_acc" : r_head_acc,
            "r_body_landed" : r_body_landed,
            "r_body_atmpted" : r_body_atmpted,
            "r_body_acc" : r_body_acc,
            "r_leg_landed" : r_leg_landed,
            "r_leg_atmpted" : r_leg_atmpted,
            "r_leg_acc" : r_leg_acc,
            "r_dist_landed" : r_dist_landed,
            "r_dist_atmpted" : r_dist_atmpted,
            "r_dist_acc" : r_dist_acc,
            "r_clinch_landed" : r_clinch_landed,
            "r_clinch_atmpted" : r_clinch_atmpted,
            "r_clinch_acc" : r_clinch_acc,
            "r_ground_landed" : r_ground_landed,
            "r_ground_atmpted" : r_ground_atmpted,
            "r_ground_acc" : r_ground_acc,
            "r_landed_head_per" : r_landed_head_per,
            "r_landed_body_per" : r_landed_body_per,
            "r_landed_leg_per" : r_landed_leg_per,
            "r_landed_dist_per" : r_landed_dist_per,
            "r_landed_clinch_per" : r_landed_clinch_per,
            "r_landed_ground_per" : r_landed_ground_per,
            "b_kd" : b_kd,
            "b_sig_str_landed" : b_sig_str_landed,
            "b_sig_str_atmpted" : b_sig_str_atmpted,
            "b_sig_str_acc" : b_sig_str_acc,
            "b_total_str_landed" : b_total_str_landed,
            "b_total_str_atmpted" : b_total_str_atmpted,
            "b_total_str_acc" : b_total_str_acc,
            "b_td_landed" : b_td_landed,
            "b_td_atmpted" : b_td_atmpted,
            "b_td_acc" : b_td_acc,
            "b_sub_att" : b_sub_att,
            'b_rev' : b_rev,
            "b_ctrl" : b_ctrl,
            "b_head_landed" : b_head_landed,
            "b_head_atmpted" : b_head_atmpted,
            "b_head_acc" : b_head_acc,
            "b_body_landed" : b_body_landed,
            "b_body_atmpted" : b_body_atmpted,
            "b_body_acc" : b_body_acc,
            "b_leg_landed" : b_leg_landed,
            "b_leg_atmpted" : b_leg_atmpted,
            "b_leg_acc" : b_leg_acc,
            "b_dist_landed" : b_dist_landed,
            "b_dist_atmpted" : b_dist_atmpted,
            "b_dist_acc" : b_dist_acc,
            "b_clinch_landed" : b_clinch_landed,
            "b_clinch_atmpted" : b_clinch_atmpted,
            "b_clinch_acc" : b_clinch_acc,
            "b_ground_landed" : b_ground_landed,
            "b_ground_atmpted" : b_ground_atmpted,
            "b_ground_acc" : b_ground_acc,
            "b_landed_head_per" : b_landed_head_per,
            "b_landed_body_per" : b_landed_body_per,
            "b_landed_leg_per" : b_landed_leg_per,
            "b_landed_dist_per" : b_landed_dist_per,
            "b_landed_clinch_per" : b_landed_clinch_per,
            "b_landed_ground_per" : b_landed_ground_per
        }
        with lock:
            fight_details.append(data_dic)
            print(f"Scraped {idx+1}/{total_links}: {link}")

    except requests.exceptions.RequestException as e:
        print(f"Failed {idx+1}/{total_links}: {link} - {str(e)}")
        return  # Skip to next link on failure



with ThreadPoolExecutor(max_workers=MAX_THREADS) as executor:
    results = [executor.submit(get_data, items) for items in enumerate(fight_links)] 
    for r in results:
        r.result()

if fight_details:
    data = pd.DataFrame(fight_details)
    data.to_csv(destn_file_path, index=False)
    # data = pd.DataFrame(round_by_round).to_csv("test.csv", index=False)
    # print(f"Successfully saved {len(round_by_round)} fights")
else:
    print("No data scraped")