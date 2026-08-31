import pandas as pd
import numpy as np
import random

np.random.seed(42)

categories = ['Shopping', 'Entertainment', 'Food', 'Transport', 'Bills']

# Budget range per category (realistic limits)
category_budget = {
    'Shopping': 5000,
    'Entertainment': 3000,
    'Food': 6000,
    'Transport': 2000,
    'Bills': 4000
}

# Spending range per category (always less than or near budget)
category_spend_range = {
    'Shopping':      (1000, 5500),
    'Entertainment': (500,  3200),
    'Food':          (2000, 6500),
    'Transport':     (500,  2200),
    'Bills':         (1500, 4200),
}

rows = []

for user_id in range(1, 51):         # 50 fake users
    monthly_budget = random.choice([15000, 18000, 20000, 25000])
    
    for year in [2023, 2024]:
        for month in range(1, 13):
            for cat in categories:
                low, high = category_spend_range[cat]
                
                # Add seasonality — spending goes up in Oct, Nov, Dec
                if month in [10, 11, 12]:
                    high = int(high * 1.3)
                
                amount = random.randint(low, high)
                
                rows.append({
                    'user_id': user_id,
                    'year': year,
                    'month': month,
                    'category': cat,
                    'amount_spent': amount,
                    'monthly_budget': monthly_budget,
                    'category_budget': category_budget[cat]
                })

df = pd.DataFrame(rows)
df.to_csv('synthetic_expense_data.csv', index=False)
print(df.shape)
print(df.head(10))

wide_df = df.pivot_table(
    index=['user_id', 'year', 'month', 'monthly_budget'],
    columns='category',
    values='amount_spent',
    aggfunc='sum',
    fill_value=0
).reset_index()

wide_df.columns.name = None  # clean up column name

# Total spent that month
wide_df['total_spent'] = wide_df[['Shopping', 'Entertainment', 'Food', 'Transport', 'Bills']].sum(axis=1)

# Sort by user and time
wide_df = wide_df.sort_values(['user_id', 'year', 'month']).reset_index(drop=True)

print(wide_df.head())

wide_df = wide_df.sort_values(['user_id', 'year', 'month'])

# Create lag features for total_spent
for lag in [1, 2, 3]:
    wide_df[f'spent_lag_{lag}'] = wide_df.groupby('user_id')['total_spent'].shift(lag)

# Rolling average of last 3 months
wide_df['rolling_avg_3'] = (
    wide_df.groupby('user_id')['total_spent']
    .transform(lambda x: x.shift(1).rolling(3).mean())
)

# Drop rows where lag values are NaN (first 3 months of each user have no history)
wide_df = wide_df.dropna().reset_index(drop=True)

df.to_csv('synthetic_expense_data.csv', index=False)
wide_df.to_csv('synthetic_expense_data_wide.csv', index=False)
print(wide_df.shape)
print(wide_df.head())