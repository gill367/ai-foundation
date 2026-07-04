import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.preprocessing import StandardScaler, MinMaxScaler

Path('.matplotlib-cache').mkdir(exist_ok=True)
import os
os.environ.setdefault('MPLCONFIGDIR', str(Path('.matplotlib-cache').resolve()))

import matplotlib.pyplot as plt
import missingno as msno

columns_to_keep = [
    'Procurement Identification Number',
    'Vendor Name',
    'Contract Date',
    'Contract Year',
    'Contract Period Start Date',
    'Contract Period End Date or Delivery Date',
    'Total Contract Value',
]

df = pd.read_csv('contracts_data.csv', usecols=columns_to_keep)

plt.figure(figsize=(10, 6))
msno.matrix(df)
plt.savefig('missing_values_matrix.png', bbox_inches='tight')
plt.close()

plt.figure(figsize=(10, 6))
msno.heatmap(df)
plt.savefig('missing_values_heatmap.png', bbox_inches='tight')
plt.close()

df_filled = df.fillna(df.mean(numeric_only=True))
from scipy import stats

column_name = 'Total Contract Value'
z_scores = np.abs(stats.zscore(df_filled[column_name], nan_policy='omit'))
print(f"Number of outliers: {(z_scores > 3).sum()}")
print("Z-scores for data:")
print(z_scores)
df_no_outliers = df_filled[z_scores < 3]

# Or cap outliers at a threshold
upper_limit = df_filled[column_name].quantile(0.95)
df_filled[column_name] = np.where(df_filled[column_name] > upper_limit, upper_limit, df_filled[column_name])
