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
        total=10,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504], 
        allowed_methods=["GET"]
    )
    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session

MAX_THREADS = 15
HEADERS = {
    "User-Agent": UserAgent().random,
}

lock = threading.Lock()

BASE_DIR = Path(__file__).resolve().parents[1]
destn_file_path = BASE_DIR / "2_datasets" / "round_by_round.csv"
fight_links_path = BASE_DIR / "1_scrapper" / "0_link-files" / "2_fight-links.txt"

round_by_round = []
round_by_round_1 = []
round_by_round_2 = []

session = create_session()

with open(fight_links_path, 'r') as f:
    fight_links = f.readlines()

total_links = len(fight_links)

def get_data(tup):
    try:
        idx, fight_link = tup
        link = fight_link.strip()
        response = session.get(link, headers=HEADERS, timeout=60)
        response.raise_for_status() 

        soup = BeautifulSoup(response.text, 'lxml')
        # fight id
        fight_id = link[-16:]
        
        # fighter names
        fighter_nams = soup.find_all('a', class_ = 'b-link b-fight-details__person-link')
        r_name = fighter_nams[0].text.strip()
        b_name = fighter_nams[1].text.strip()
        
        # fighter ids
        r_id = fighter_nams[0]['href'].strip()[-16:]
        b_id = fighter_nams[1]['href'].strip()[-16:]
        
        rr_tables = soup.find_all('table', class_= "b-fight-details__table js-fight-table")
        
        if len(rr_tables) == 0:
            print(f"No round-by-round data for {link}")
            return
        else:
            try:
                rr_table1 = rr_tables[0]
            
                rr_table1_tr = rr_table1.find_all('tr', class_ = "b-fight-details__table-row")

                for round in range(1, len(rr_table1_tr)):
                    td_1_list_tr = rr_table1_tr[round].find_all('td', class_ = 'b-fight-details__table-col')
                    # KD
                    kd_players_tr = td_1_list_tr[1].text.split()
                    r_kd_rr, b_kd_rr = int(kd_players_tr[0]), int(kd_players_tr[1])
                    # sig. str.
                    sig_str_players_rr = td_1_list_tr[2].text.split() 
                    r_sig_str_landed_rr = int(sig_str_players_rr[0])
                    r_sig_str_atmpted_rr = int(sig_str_players_rr[2])
                    b_sig_str_landed_rr = int(sig_str_players_rr[3])
                    b_sig_str_atmpted_rr = int(sig_str_players_rr[5])
                    # sig_str_acc
                    sig_str_acc_rr = td_1_list_tr[3].text.split() 
                    r_sig_str_acc_rr = int(sig_str_acc_rr[0].replace("%", "")) if sig_str_acc_rr[0] != "---" else None
                    b_sig_str_acc_rr = int(sig_str_acc_rr[1].replace("%", "")) if sig_str_acc_rr[1] != "---" else None
                    # total-str
                    total_str_rr = td_1_list_tr[4].text.split() 
                    r_total_str_landed_rr = int(total_str_rr[0])
                    r_total_str_atmpted_rr = int(total_str_rr[2])
                    b_total_str_landed_rr = int(total_str_rr[3])
                    b_total_str_atmpted_rr = int(total_str_rr[5])
                    # total-str-acc
                    r_total_str_acc_rr, b_total_str_acc_rr = None, None
                    try:
                        r_total_str_acc_rr = int(round(r_total_str_landed_rr / r_total_str_atmpted_rr, 2) * 100)
                    except:
                        pass
                    try:
                        b_total_str_acc_rr = int(round(b_total_str_landed_rr / b_total_str_atmpted_rr, 2) * 100)
                    except:
                        pass
                    # TD
                    td_players_rr = td_1_list_tr[5].text.split() 
                    r_td_landed_rr = int(td_players_rr[0])
                    r_td_atmpted_rr = int(td_players_rr[2])
                    b_td_landed_rr = int(td_players_rr[3])
                    b_td_atmpted_rr = int(td_players_rr[5])
                    # td_acc
                    td_acc_rr = td_1_list_tr[6].text.split() 
                    r_td_acc_rr = int(td_acc_rr[0].replace("%", "")) if td_acc_rr[0] != "---" else None
                    b_td_acc_rr = int(td_acc_rr[1].replace("%", "")) if td_acc_rr[1] != "---" else None
                    # sub. att
                    sub_att_rr = td_1_list_tr[7].text.split()
                    r_sub_att_rr, b_sub_att_rr = int(sub_att_rr[0]), int(sub_att_rr[1])
                    # rev
                    rev_rr = td_1_list_tr[8].text.split()
                    r_rev_rr, b_rev_rr = int(rev_rr[0]), int(rev_rr[1])
                    # Ctrl
                    ctrl_rr = td_1_list_tr[9].text.split()
                    r_ctrl_rr = ctrl_rr[0].split(":")
                    r_ctrl_rr = int(r_ctrl_rr[0]) * 60 + int(r_ctrl_rr[1]) if r_ctrl_rr[0] != '--' else None
                    b_ctrl_rr = ctrl_rr[1].split(":")
                    b_ctrl_rr = int(b_ctrl_rr[0]) * 60 + int(b_ctrl_rr[1]) if b_ctrl_rr[0] != '--' else None
                    rr_data = {
                        "fight_id" : fight_id,
                        "round" : round,
                        "r_name" : r_name,
                        "r_id" : r_id,
                        "r_kd" : r_kd_rr,
                        "r_sig_str_landed" : r_sig_str_landed_rr,
                        "r_sig_str_atmpted" : r_sig_str_atmpted_rr,
                        "r_sig_str_acc" : r_sig_str_acc_rr,
                        "r_total_str_landed" : r_total_str_landed_rr,
                        "r_total_str_atmpted" : r_total_str_atmpted_rr,
                        "r_total_str_acc" : r_total_str_acc_rr,
                        "r_td_landed" : r_td_landed_rr,
                        "r_td_atmpted" : r_td_atmpted_rr,
                        "r_td_acc" : r_td_acc_rr,
                        "r_sub_att" : r_sub_att_rr,
                        "r_rev" : r_rev_rr,
                        "r_ctrl" : r_ctrl_rr,
                        "b_name" : b_name,
                        "b_id" : b_id,
                        "b_kd" : b_kd_rr,
                        "b_sig_str_landed" : b_sig_str_landed_rr,
                        "b_sig_str_atmpted" : b_sig_str_atmpted_rr,
                        "b_sig_str_acc" : b_sig_str_acc_rr,
                        "b_total_str_landed" : b_total_str_landed_rr,
                        "b_total_str_atmpted" : b_total_str_atmpted_rr,
                        "b_total_str_acc" : b_total_str_acc_rr,
                        "b_td_landed" : b_td_landed_rr,
                        "b_td_atmpted" : b_td_atmpted_rr,
                        "b_td_acc" : b_td_acc_rr,
                        "b_sub_att" : b_sub_att_rr,
                        "b_rev" : b_rev_rr,
                        "b_ctrl" : b_ctrl_rr
                    }
                    with lock:
                        round_by_round_1.append(rr_data)
                
                rr_table2 = rr_tables[1]
                
                rr_table2_tr = rr_table2.find_all('tr', class_ = "b-fight-details__table-row")
                for round in range(1, len(rr_table2_tr)):
                    td_2_list_tr = rr_table2_tr[round].find_all('td', class_ = 'b-fight-details__table-col')
                    # HEAD
                    head_list_tr = td_2_list_tr[3].text.split() 
                    r_head_landed_rr = int(head_list_tr[0])
                    r_head_atmpted_rr = int(head_list_tr[2])
                    b_head_landed_rr = int(head_list_tr[3])
                    b_head_atmpted_rr = int(head_list_tr[5])
                    # HEAD ACC
                    r_head_acc_rr, b_head_acc_rr = None, None
                    try:
                        r_head_acc_rr = int(round(r_head_landed_rr / r_head_atmpted_rr, 2) * 100)
                    except:
                        pass
                    try:
                        b_head_acc_rr = int(round(b_head_landed_rr / b_head_atmpted_rr, 2) * 100)
                    except:
                        pass
                    
                    # BODY
                    body_list_tr = td_2_list_tr[4].text.split() 
                    r_body_landed_rr = int(body_list_tr[0])
                    r_body_atmpted_rr = int(body_list_tr[2])
                    b_body_landed_rr = int(body_list_tr[3])
                    b_body_atmpted_rr = int(body_list_tr[5])
                    # BODY ACC
                    r_body_acc_rr, b_body_acc_rr = None, None
                    try:
                        r_body_acc_rr = int(round(r_body_landed_rr / r_body_atmpted_rr, 2) * 100)
                    except:
                        pass
                    try:
                        b_body_acc_rr = int(round(b_body_landed_rr / b_body_atmpted_rr, 2) * 100)
                    except:
                        pass
                    
                    # LEG
                    leg_list_tr = td_2_list_tr[5].text.split() 
                    r_leg_landed_rr = int(leg_list_tr[0])
                    r_leg_atmpted_rr = int(leg_list_tr[2])
                    b_leg_landed_rr = int(leg_list_tr[3])
                    b_leg_atmpted_rr = int(leg_list_tr[5])
                    # LEG ACC
                    r_leg_acc_rr, b_leg_acc_rr = None, None
                    try:
                        r_leg_acc_rr = int(round(r_leg_landed_rr / r_leg_atmpted_rr, 2) * 100)
                    except:
                        pass
                    try:
                        b_leg_acc_rr = int(round(b_leg_landed_rr / b_leg_atmpted_rr, 2) * 100)
                    except:
                        pass
                    # DISTANCE
                    dist_list_tr = td_2_list_tr[6].text.split()
                    r_dist_landed_rr = int(dist_list_tr[0])
                    r_dist_atmpted_rr = int(dist_list_tr[2])
                    b_dist_landed_rr = int(dist_list_tr[3])
                    b_dist_atmpted_rr = int(dist_list_tr[5])
                    # DIST ACC
                    r_dist_acc_rr, b_dist_acc_rr = None, None
                    try:
                        r_dist_acc_rr = int(round(r_dist_landed_rr / r_dist_atmpted_rr, 2) * 100)
                    except:
                        pass
                    try:
                        b_dist_acc_rr = int(round(b_dist_landed_rr / b_dist_atmpted_rr, 2) * 100)
                    except:
                        pass
                    # CLINCH
                    clinch_list_tr = td_2_list_tr[7].text.split()
                    r_clinch_landed_rr = int(clinch_list_tr[0])
                    r_clinch_atmpted_rr = int(clinch_list_tr[2])
                    b_clinch_landed_rr = int(clinch_list_tr[3])
                    b_clinch_atmpted_rr = int(clinch_list_tr[5])
                    # CLINCH ACC
                    r_clinch_acc_rr, b_clinch_acc_rr = None, None
                    try:
                        r_clinch_acc_rr = int(round(r_clinch_landed_rr / r_clinch_atmpted_rr, 2) * 100)
                    except:
                        pass
                    try:
                        b_clinch_acc_rr = int(round(b_clinch_landed_rr / b_clinch_atmpted_rr, 2) * 100)
                    except:
                        pass    
                    # Ground
                    ground_list_tr = td_2_list_tr[8].text.split()
                    r_ground_landed_rr = int(ground_list_tr[0])
                    r_ground_atmpted_rr = int(ground_list_tr[2])
                    b_ground_landed_rr = int(ground_list_tr[3])
                    b_ground_atmpted_rr = int(ground_list_tr[5])
                    # Ground ACC
                    r_ground_acc_rr, b_ground_acc_rr = None, None
                    try:
                        r_ground_acc_rr = int(round(r_ground_landed_rr / r_ground_atmpted_rr, 2) * 100)
                    except:
                        pass
                    try:
                        b_ground_acc_rr = int(round(b_ground_landed_rr / b_ground_atmpted_rr, 2) * 100)
                    except:
                        pass
                    rr_data_2 = {
                        'fight_id' : fight_id,
                        "round" : round,
                        "r_head_landed" : r_head_landed_rr,
                        "r_head_atmpted" : r_head_atmpted_rr,
                        "r_head_acc" : r_head_acc_rr,
                        "r_body_landed" : r_body_landed_rr,
                        "r_body_atmpted" : r_body_atmpted_rr,
                        "r_body_acc" : r_body_acc_rr,
                        "r_leg_landed" : r_leg_landed_rr,
                        "r_leg_atmpted" : r_leg_atmpted_rr,
                        "r_leg_acc" : r_leg_acc_rr,
                        "r_dist_landed" : r_dist_landed_rr,
                        "r_dist_atmpted" : r_dist_atmpted_rr,
                        "r_dist_acc" : r_dist_acc_rr,
                        "r_clinch_landed" : r_clinch_landed_rr,
                        "r_clinch_atmpted" : r_clinch_atmpted_rr,
                        "r_clinch_acc" : r_clinch_acc_rr,
                        "r_ground_landed" : r_ground_landed_rr,
                        "r_ground_atmpted" : r_ground_atmpted_rr,
                        "r_ground_acc" : r_ground_acc_rr,
                        "b_head_landed" : b_head_landed_rr,
                        "b_head_atmpted" : b_head_atmpted_rr,
                        "b_head_acc" : b_head_acc_rr,
                        "b_body_landed" : b_body_landed_rr,
                        "b_body_atmpted" : b_body_atmpted_rr,
                        "b_body_acc" : b_body_acc_rr,
                        "b_leg_landed" : b_leg_landed_rr,
                        "b_leg_atmpted" : b_leg_atmpted_rr,
                        "b_leg_acc" : b_leg_acc_rr,
                        "b_dist_landed" : b_dist_landed_rr,
                        "b_dist_atmpted" : b_dist_atmpted_rr,
                        "b_dist_acc" : b_dist_acc_rr,
                        "b_clinch_landed" : b_clinch_landed_rr,
                        "b_clinch_atmpted" : b_clinch_atmpted_rr,
                        "b_clinch_acc" : b_clinch_acc_rr,
                        "b_ground_landed" : b_ground_landed_rr,
                        "b_ground_atmpted" : b_ground_atmpted_rr,
                        "b_ground_acc" : b_ground_acc_rr
                    }
                    with lock:
                        round_by_round_2.append(rr_data_2)
                        
                print(f"Processed {idx+1}/{total_links}: {link}")

            except Exception as e:
                print(f"Error processing {link}: {e}")
    except Exception as e:
        print(f"Request error for {link}: {e}")

with ThreadPoolExecutor(max_workers=MAX_THREADS) as executor:
    results = [executor.submit(get_data, items) for items in enumerate(fight_links)] 
    for r in results:
        r.result()
     
    
rr_df = pd.DataFrame(round_by_round_1)
rr_df2 = pd.DataFrame(round_by_round_2)
final_df = pd.merge(rr_df, rr_df2, on=['fight_id', 'round'])

final_df.to_csv(destn_file_path, index=False)
# final_df = pd.concat(round_by_round, ignore_index=True)   

# final_df.to_csv(destn_file_path, index=False)
print(f"Round-by-round data saved to {destn_file_path}")