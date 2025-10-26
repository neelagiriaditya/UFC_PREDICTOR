import pandas as pd
import numpy as np
from datetime import datetime

path = "E:/UFC_PREDICTOR/2_datasets/UFC.csv"

def avg_data_builder(df, col):
    row_count = df[col].notnull().sum()
    avg = df[col].mean() if row_count > 0 else 0
    return (row_count, avg)

def compute_avg_stat(id, stat_prefix):
    as_r = avg_data_builder(df[df['r_id'] == id], f'r_{stat_prefix}')
    as_b = avg_data_builder(df[df['b_id'] == id], f'b_{stat_prefix}')
    total_count = as_r[0] + as_b[0]
    if total_count > 0:
        avg = (as_r[0] * as_r[1] + as_b[0] * as_b[1]) / total_count
    else:
        avg = 0
    return avg

def max_constiv_wins(id):
    fighter_fights = df[(df['r_id'] == id) | (df['b_id'] == id)].copy()
    fighter_fights['date'] = pd.to_datetime(fighter_fights['date'], errors='coerce')
    fighter_fights = fighter_fights.sort_values('date')

    fighter_fights['is_win'] = fighter_fights['winner_id'] == id

    max_streak = 0
    current_streak = 0
    for win in fighter_fights['is_win']:
        if win:
            current_streak += 1
            if current_streak > max_streak:
                max_streak = current_streak
        else:
            current_streak = 0
    return max_streak

def max_constiv_loss(id):
    fighter_fights = df[(df['r_id'] == id) | (df['b_id'] == id)].copy()
    fighter_fights['date'] = pd.to_datetime(fighter_fights['date'], errors='coerce')
    fighter_fights = fighter_fights.sort_values('date')

    fighter_fights['is_loss'] = fighter_fights['winner_id'] != id

    max_streak = 0
    current_streak = 0
    for win in fighter_fights['is_loss']:
        if win:
            current_streak += 1
            if current_streak > max_streak:
                max_streak = current_streak
        else:
            current_streak = 0
    return max_streak

def compute_SES():
    df['r_ses'] = ((df['r_sig_str_landed'] / df['r_sig_str_atmpted']) * 100) + (((df['b_sig_str_atmpted'] - df['b_sig_str_landed']) / df['b_sig_str_atmpted']) * 50)
    df['b_ses'] = ((df['b_sig_str_landed'] / df['b_sig_str_atmpted']) * 100) + (((df['r_sig_str_atmpted'] - df['r_sig_str_landed']) / df['r_sig_str_atmpted']) * 50)

def compute_oci():
    df['r_oci'] = (df['r_ctrl'] / df['match_time_sec']) * 100 + (df['r_td_landed'] / df['r_td_atmpted']) * 25 + (df['r_td_def']) * 25
    df['b_oci'] = (df['b_ctrl'] / df['match_time_sec']) * 100 + (df['b_td_landed'] / df['b_td_atmpted']) * 25 + (df['b_td_def']) * 25

def compute_DOR():
    df['r_dor'] = (df['r_kd'] * 50) + (df['r_sig_str_landed'] * 2) + (df['r_sub_att'] * 15) + ((df['r_total_str_landed'] - df['r_sig_str_landed']) * 0.5)
    df['b_dor'] = (df['b_kd'] * 50) + (df['b_sig_str_landed'] * 2) + (df['b_sub_att'] * 15) + ((df['b_total_str_landed'] - df['b_sig_str_landed']) * 0.5)

def compute_ESA():
    r_str_acc = df['r_str_acc'].fillna(0)/100
    b_str_acc = df['b_str_acc'].fillna(0)/100
    r_str_def = df['r_str_def'].fillna(0)/100
    b_str_def = df['b_str_def'].fillna(0)/100

    val1 = r_str_acc * (1 - b_str_def)
    val2 = b_str_acc * (1 - r_str_def)

    df['r_esa'] = np.sqrt(val1) - np.sqrt(val2)
    df['b_esa'] = np.sqrt(val2) - np.sqrt(val1)


def compute_PWS():
    df['r_pws'] = (df['r_ses'] * 0.35) + (df['r_oci'] * 0.25) + (df['r_dor'] * 0.25) + (df['r_esa'] * 0.15)
    df['b_pws'] = (df['b_ses'] * 0.35) + (df['b_oci'] * 0.25) + (df['b_dor'] * 0.25) + (df['b_esa'] * 0.15)
    
def compute_SUD():
    df['r_sud'] = (df['r_dist_acc'] * 40) + (df['r_clinch_acc'] * 30) + (df['r_head_landed'] / df['r_total_str_landed']) * 30
    df['b_sud'] = (df['b_dist_acc'] * 40) + (df['b_clinch_acc'] * 30) + (df['b_head_landed'] / df['b_total_str_landed']) * 30
    
def compute_info():
    compute_SES()
    compute_oci()
    compute_DOR()
    compute_ESA()
    compute_PWS()
    compute_SUD()

df = pd.read_csv(path)

df['r_dob'] = pd.to_datetime(df['r_dob'], errors='coerce')
df['b_dob'] = pd.to_datetime(df['b_dob'], errors='coerce')

df['r_age'] = (datetime.now() - df['r_dob']).dt.days // 365
df['b_age'] = (datetime.now() - df['b_dob']).dt.days // 365

df.drop(columns=['r_dob', 'b_dob'], inplace=True)

df.drop(
    columns=[
        'event_id',
        'event_name',
        'location',
        'fight_id',
        'referee',
        'r_nick_name',
        'b_nick_name'
    ], inplace=True
)

cols = df.columns.to_list()
cols.remove('r_name')
cols.remove('b_name')
cols.remove('winner')
df = df[['r_name', 'b_name', 'winner'] + cols]

fighter_ids = list(set(df['r_id'].to_list() + df['b_id'].to_list()))

compute_info()


def construct_info(id):
    title_fights_won = df[(df['title_fight'] == 1) & (df['winner_id'] == id)]['winner_id'].count()
    avg_fight_time = df[(df['r_id'] == id) | (df['b_id'] == id)]['match_time_sec'].mean() 
    avg_finish_round = df[(df['r_id'] == id) | (df['b_id'] == id)]['finish_round'].mean()
    avg_kd = compute_avg_stat(id, 'kd')
    avg_sig_str_landed = compute_avg_stat(id, 'sig_str_landed')
    avg_sig_str_atmpted = compute_avg_stat(id, 'sig_str_atmpted')
    avg_sig_str_acc = compute_avg_stat(id, 'sig_str_acc')
    avg_total_str_landed = compute_avg_stat(id, 'total_str_landed')
    avg_total_str_atmpted = compute_avg_stat(id, 'total_str_atmpted')
    avg_total_str_acc = compute_avg_stat(id, 'total_str_acc')
    avg_td_landed = compute_avg_stat(id, 'td_landed')
    avg_td_atmpted = compute_avg_stat(id, 'td_atmpted')
    avg_td_acc = compute_avg_stat(id, 'td_acc')
    avg_sub_att = compute_avg_stat(id, 'sub_att')
    avg_ctrl = compute_avg_stat(id, 'ctrl')
    avg_head_landed = compute_avg_stat(id, 'head_landed')
    avg_head_atmpted = compute_avg_stat(id, 'head_atmpted')
    avg_head_acc = compute_avg_stat(id, 'head_acc')
    avg_body_landed = compute_avg_stat(id, 'body_landed')
    avg_body_atmpted = compute_avg_stat(id, 'body_atmpted')
    avg_body_acc = compute_avg_stat(id, 'body_acc')
    avg_leg_landed = compute_avg_stat(id, 'leg_landed')
    avg_leg_atmpted = compute_avg_stat(id, 'leg_atmpted')
    avg_leg_acc = compute_avg_stat(id, 'leg_acc')
    avg_dist_landed = compute_avg_stat(id, 'dist_landed')
    avg_dist_atmpted = compute_avg_stat(id, 'dist_atmpted')
    avg_dist_acc = compute_avg_stat(id, 'dist_acc')
    avg_clinch_landed = compute_avg_stat(id, 'clinch_landed')
    avg_clinch_atmpted = compute_avg_stat(id, 'clinch_atmpted')
    avg_clinch_acc = compute_avg_stat(id, 'clinch_acc')
    avg_ground_landed = compute_avg_stat(id, 'ground_landed')
    avg_ground_atmpted = compute_avg_stat(id, 'ground_atmpted')
    avg_ground_acc = compute_avg_stat(id, 'ground_acc')
    avg_landed_head_per = compute_avg_stat(id, 'landed_head_per')
    avg_landed_body_per = compute_avg_stat(id, 'landed_body_per')
    avg_landed_leg_per = compute_avg_stat(id, 'landed_leg_per')
    avg_landed_dist_per = compute_avg_stat(id, 'landed_dist_per')
    avg_landed_clinch_per = compute_avg_stat(id, 'landed_clinch_per')
    avg_landed_ground_per = compute_avg_stat(id, 'landed_ground_per')
    avg_ses = compute_avg_stat(id, 'ses')
    avg_oci = compute_avg_stat(id, 'oci')
    avg_dor = compute_avg_stat(id, 'dor')
    avg_esa = compute_avg_stat(id, 'esa')
    avg_sud = compute_avg_stat(id, 'sud')
    avg_pws = compute_avg_stat(id, 'pws')
    max_consecutive_wins = max_constiv_wins(id)
    max_consecutive_loss = max_constiv_loss(id)
    data = {
        'fighter_id': id,
        'title_fights_won': title_fights_won,
        'avg_fight_time': round(avg_fight_time, 2),           
        'avg_finish_round': round(avg_finish_round,2),
        'avg_kd': round(avg_kd,2),
        'avg_sig_str_landed': round(avg_sig_str_landed,2),
        'avg_sig_str_atmpted': round(avg_sig_str_atmpted,2),
        'avg_sig_str_acc': round(avg_sig_str_acc,2),
        'avg_total_str_landed': round(avg_total_str_landed,2),
        'avg_total_str_atmpted': round(avg_total_str_atmpted,2),
        'avg_total_str_acc': round(avg_total_str_acc,2),
        'avg_td_landed': round(avg_td_landed,2),
        'avg_td_atmpted': round(avg_td_atmpted,2),
        'avg_td_acc': round(avg_td_acc,2),
        'avg_sub_att': round(avg_sub_att,2),
        'avg_ctrl': round(avg_ctrl,2),
        'avg_head_landed': round(avg_head_landed,2),
        'avg_head_atmpted': round(avg_head_atmpted,2),
        'avg_head_acc': round(avg_head_acc,2),
        'avg_body_landed': round(avg_body_landed,2),
        'avg_body_atmpted': round(avg_body_atmpted,2),
        'avg_body_acc': round(avg_body_acc,2),
        'avg_leg_landed': round(avg_leg_landed,2),
        'avg_leg_atmpted': round(avg_leg_atmpted,2),
        'avg_leg_acc': round(avg_leg_acc,2),
        'avg_dist_landed': round(avg_dist_landed,2),
        'avg_dist_atmpted': round(avg_dist_atmpted,2),
        'avg_dist_acc': round(avg_dist_acc,2),
        'avg_clinch_landed': round(avg_clinch_landed,2),
        'avg_clinch_atmpted': round(avg_clinch_atmpted,2),
        'avg_clinch_acc': round(avg_clinch_acc,2),
        'avg_ground_landed': round(avg_ground_landed,2),
        'avg_ground_atmpted': round(avg_ground_atmpted,2),
        'avg_ground_acc': round(avg_ground_acc,2),
        'avg_landed_head_per': round(avg_landed_head_per,2),
        'avg_landed_body_per': round(avg_landed_body_per,2),
        'avg_landed_leg_per': round(avg_landed_leg_per,2),
        'avg_landed_dist_per': round(avg_landed_dist_per,2),
        'avg_landed_clinch_per': round(avg_landed_clinch_per,2),
        'avg_landed_ground_per': round(avg_landed_ground_per,2),
        'avg_ses': round(avg_ses, 2),
        'avg_oci': round(avg_oci, 2),
        'avg_dor': round(avg_dor, 2),
        'avg_esa': round(avg_esa, 2),
        'avg_sud': round(avg_sud, 2),
        'avg_pws': round(avg_pws, 2),
        'max_consecutive_wins': max_consecutive_wins,
        'max_consecutive_losses': max_consecutive_loss
    }    
    return (data)


avg_info_data = []
for id in fighter_ids:
    avg_info_data.append(construct_info(id))
df_avg_info = pd.DataFrame(avg_info_data)

df_avg_info.to_csv('E:/UFC_PREDICTOR/2_datasets/avg_fighter_stats.csv', index=False)