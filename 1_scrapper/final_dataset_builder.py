import pandas as pd
import numpy as np  
from pathlib import Path

# ALL PATHS 
base_dir = Path(__file__).resolve().parent.parent / "2_datasets"
fight_details_path = base_dir / "fight_details.csv"
fighter_details_path = base_dir / "fighter_details.csv"
winner_details = base_dir / "winner_details.csv"
destn_path = base_dir / "UFC.csv"

df_fight = pd.read_csv(fight_details_path)
df_fighter = pd.read_csv(fighter_details_path)
df_winner = pd.read_csv(winner_details)

# EVENT ID DUPLICATE
df_merger_winners = df_winner.drop(columns=['event_id']).copy()

df_fight = df_fight.merge(right=df_merger_winners, on='fight_id')

# SAME ROWS HAD DIFF MEANING SO CHANGED THE AVG DATA
df_fighter_renamed__r = df_fighter.add_prefix('r_').drop(columns=['r_name'])
df_fighter_renamed__b = df_fighter.add_prefix('b_').drop(columns=['b_name'])

df_fight = df_fight.merge(right=df_fighter_renamed__r, on='r_id')
df_fight = df_fight.merge(right=df_fighter_renamed__b, on='b_id')

cols = df_fight.columns

r_cols = [col for col in cols if col.startswith('r_')]
b_cols = [col for col in cols if col.startswith('b_')]  
fighter_cols = r_cols + b_cols

re_ordered_cols = [
    'event_id',
    'event_name',
    'date',
    'location',
    'fight_id',
    'division',
    'title_fight',
    'method',
    'finish_round',
    'match_time_sec',
    'total_rounds',
    'referee'
]

re_ordered_cols += r_cols + b_cols
re_ordered_cols += ['winner', 'winner_id']
df_fight = df_fight[re_ordered_cols]

df_fight['date'] = pd.to_datetime(df_fight['date']).dt.strftime("%Y/%m/%d")

df_fight['r_dob'] = pd.to_datetime(df_fight['r_dob']).dt.strftime("%Y/%m/%d")
df_fight['b_dob'] = pd.to_datetime(df_fight['b_dob']).dt.strftime("%Y/%m/%d")

df_fight.to_csv(destn_path, index= False)