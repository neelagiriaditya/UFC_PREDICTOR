import numpy as np
import pandas as pd
from datetime import datetime

fighter_data_path = "E:/UFC_PREDICTOR/2_datasets/fighter_details.csv"
avg_stats_path = "E:/UFC_PREDICTOR/2_datasets/avg_fighter_stats.csv"
destn_path = "E:/UFC_PREDICTOR/2_datasets/predictor_file.csv"

df = pd.read_csv(fighter_data_path)
df_avg = pd.read_csv(avg_stats_path)

df['dob'] = pd.to_datetime(df['dob'], errors='coerce')
df['dob'] = pd.to_datetime(df['dob'], errors='coerce')
df['age'] = (datetime.now() - df['dob']).dt.days // 365
df['age'] = (datetime.now() - df['dob']).dt.days // 365

df.drop(columns=['nick_name', 'name', 'dob'], inplace=True)

merged_df = df.merge(right=df_avg, left_on='id', right_on='fighter_id')
merged_df.drop(columns=['fighter_id'], inplace=True)

merged_df.to_csv(destn_path , index=False)