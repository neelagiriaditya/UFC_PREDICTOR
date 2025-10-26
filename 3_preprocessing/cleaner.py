import pandas as pd 
import numpy as np

df_ufc = pd.read_csv("E:/UFC_PREDICTOR/2_datasets/UFC.csv")
df_avg_info = pd.read_csv("E:/UFC_PREDICTOR/2_datasets/avg_fighter_stats.csv")

x = (df_ufc['winner_id'] == df_ufc['r_id']).to_list()

# RED : 1
# BLUE : 0
for row, val in enumerate(x):
    if val:
        df_ufc.at[row, 'winner'] = 1
    else:
        df_ufc.at[row, 'winner'] = 0
        
        
init_drop_list = [
    'event_name',
    'location',
    'method',
    'finish_round',
    'match_time_sec',
    'referee',
    'r_kd',
    'r_sig_str_landed',
    'r_sig_str_atmpted',
    'r_sig_str_acc',
    'r_total_str_landed',
    'r_total_str_atmpted',
    'r_total_str_acc',
    'r_td_landed',
    'r_td_atmpted',
    'r_td_acc',
    'r_sub_att',
    'r_ctrl',
    'r_head_landed',
    'r_head_atmpted',
    'r_head_acc',
    'r_body_landed',
    'r_body_atmpted',
    'r_body_acc',
    'r_leg_landed',
    'r_leg_atmpted',
    'r_leg_acc',
    'r_dist_landed',
    'r_dist_atmpted',
    'r_dist_acc',
    'r_clinch_landed',
    'r_clinch_atmpted',
    'r_clinch_acc',
    'r_ground_landed',
    'r_ground_atmpted',
    'r_ground_acc',
    'r_landed_head_per',
    'r_landed_body_per',
    'r_landed_leg_per',
    'r_landed_dist_per',
    'r_landed_clinch_per',
    'r_landed_ground_per',
    'r_nick_name',
    'b_kd',
    'b_sig_str_landed',
    'b_sig_str_atmpted',
    'b_sig_str_acc',
    'b_total_str_landed',
    'b_total_str_atmpted',
    'b_total_str_acc',
    'b_td_landed',
    'b_td_atmpted',
    'b_td_acc',
    'b_sub_att',
    'b_ctrl',
    'b_head_landed',
    'b_head_atmpted',
    'b_head_acc',
    'b_body_landed',
    'b_body_atmpted',
    'b_body_acc',
    'b_leg_landed',
    'b_leg_atmpted',
    'b_leg_acc',
    'b_dist_landed',
    'b_dist_atmpted',
    'b_dist_acc',
    'b_clinch_landed',
    'b_clinch_atmpted',
    'b_clinch_acc',
    'b_ground_landed',
    'b_ground_atmpted',
    'b_ground_acc',
    'b_landed_head_per',
    'b_landed_body_per',
    'b_landed_leg_per',
    'b_landed_dist_per',
    'b_landed_clinch_per',
    'b_landed_ground_per',
    'b_nick_name'
]

divisions_map = {
    'lightweight' : 'lightweight',
    'middleweight' : 'middleweight',
    'welterweight' : 'welterweight',
    'featherweight' : 'featherweight',
    'bantamweight' : 'bantamweight',
    'light heavyweight' : 'light heavyweight',
    'heavyweight' : 'heavyweight',
    "women's flyweight": "women's flyweight",
    'flyweight' : 'flyweight',
    "women's strawweight" : "women's strawweight",
    'catch weight' : 'catch weight',
    "women's bantamweight" : "women's bantamweight",
    'ultimate fighter 32 featherweight tournament' : 'featherweight',
    'ultimate fighter 32 middleweight tournament': 'middleweight',
    'interim heavyweight' : 'heavyweight',
    "women's featherweight" : "women's featherweight",
    'interim featherweight' : 'featherweight',
    'road to  1 lightweight tournament' : 'lightweight',
    'road to  1 featherweight tournament' : 'featherweight',
    'road to  1 bantamweight tournament' : 'bantamweight',
    'road to  1 flyweight tournament' : 'flyweight',
    'interim flyweight' : 'flyweight',
    'interim bantamweight' : 'bantamweight',
    'interim lightweight' : 'lightweight',
    'interim middleweight' : 'middleweight',
    "ultimate fighter 28 women's featherweight tournament" : "women's featherweight",
    'ultimate fighter 28 heavyweight tournament' : 'heavyweight',
    'ultimate fighter 27 lightweight tournament' : 'lightweight',
    'interim welterweight' : 'welterweight',
    'ultimate fighter 25 welterweight tournament' : 'welterweight',
    'ultimate fighter latin america 3 lightweight tournament' : 'lightweight',
    'ultimate fighter 23 light heavyweight tournament' : 'light heavyweight',
    "ultimate fighter 23 women's strawweight tournament" : "women's strawweight",
    'interim light heavyweight' : 'light heavyweight',
    'ultimate fighter 22 lightweight tournament' : 'lightweight',
    'ultimate fighter latin america bantamweight tournament' : 'bantamweight',
    'ultimate fighter 19 middleweight tournament' : 'middleweight',
    'ultimate fighter brazil 3 heavyweight tournament' : 'heavyweight',
    'ultimate fighter brazil 3 middleweight tournament' : 'middleweight',
    'tuf nations canada vs. australia middleweight tournament' : 'middleweight',
    'tuf nations canada vs. australia welterweight tournament' : 'welterweight',
    'ultimate fighter brazil 2 welterweight tournament' : 'welterweight',
    'ultimate fighter 17 middleweight tournament' : 'middleweight',
    'ultimate fighter 16 welterweight tournament' : 'welterweight',
    'ultimate fighter australia vs. uk welterweight tournament' : 'welterweight',
    'ultimate fighter brazil 1 middleweight tournament' : 'middleweight',
    'ultimate fighter brazil 1 featherweight tournament' : 'featherweight',
    'ultimate fighter 15 lightweight tournament' : 'lightweight',
    'ultimate fighter 14 featherweight tournament' : 'featherweight',
    'ultimate fighter 14 bantamweight tournament' : 'bantamweight',
    'ultimate fighter 13 welterweight tournament' : 'welterweight',
    'ultimate fighter 12 lightweight tournament' : 'lightweight',
    'ultimate fighter 11 middleweight tournament' : 'middleweight',
    'ultimate fighter 10 heavyweight tournament' : 'heavyweight',
    'ultimate fighter 9 welterweight tournament' : 'welterweight',
    'ultimate fighter 9 lightweight tournament' : 'lightweight',
    'ultimate fighter 8 light heavyweight tournament' : 'light heavyweight',
    'ultimate fighter 8 lightweight tournament' : 'lightweight',
    'ultimate fighter 7 middleweight tournament' : 'middleweight',
    'ultimate fighter 6 welterweight tournament' : 'welterweight',
    'ultimate fighter 5 lightweight tournament' : 'lightweight',
    'ultimate fighter 4 welterweight tournament' : 'welterweight',
    'ultimate fighter 4 middleweight tournament' : 'middleweight',
    'ultimate fighter 3 middleweight tournament' : 'middleweight',
    'ultimate fighter 2 welterweight tournament' : 'welterweight',
    'ultimate fighter 1 light heavyweight tournament' : 'light heavyweight',
    'ultimate fighter 1 middleweight tournament' : 'middleweight'
 }

df_ufc['division'] = df_ufc['division'].map(divisions_map)

df_ufc.drop(columns=init_drop_list, inplace=True)

df_avg_info_renammed = df_avg_info.add_prefix('r_')
df_ufc = df_ufc.merge(df_avg_info_renammed, left_on='r_id', right_on='r_fighter_id')

df_avg_info_renammed = df_avg_info.add_prefix('b_')
df_ufc = df_ufc.merge(df_avg_info_renammed, left_on='b_id', right_on='b_fighter_id')

df_ufc.dropna(inplace=True)

r_list = [col for col in df_ufc.columns if col.startswith('r_')]
b_list = [col for col in df_ufc.columns if col.startswith('b_')]

df_swapped = df_ufc.copy()
df_swapped[r_list] = df_ufc[b_list].copy()
df_swapped[b_list] = df_ufc[r_list].copy()
df_swapped['winner'] = 1 - df_swapped['winner']

df_ufc = pd.concat([df_ufc, df_swapped], ignore_index=True)

df_ufc.to_csv("E:/UFC_PREDICTOR/2_datasets/cleaned_ufc.csv", index=False)