import pandas as pd
import os

print("Starting CSV transformation...")

# Check if original file exists
if not os.path.exists("synthetic_expense_data_wide.csv"):
    print("ERROR: synthetic_expense_data_wide.csv not found!")
    print("Please make sure the file is in the same directory.")
    exit()

# Read the original wide format CSV
print("Reading original CSV file...")
df_wide = pd.read_csv("synthetic_expense_data_wide.csv")
print(f"Original file has {len(df_wide)} rows")

# Create backup of original file
backup_name = "synthetic_expense_data_wide_backup.csv"
df_wide.to_csv(backup_name, index=False)
print(f"Backup created as {backup_name}")

# Create empty list for transformed data
transformed_rows = []

# Category mapping
categories = ['Bills', 'Entertainment', 'Food', 'Shopping', 'Transport']

# Counter for progress
total_rows = len(df_wide)
processed = 0

print("Transforming data... This may take a moment.")

# Transform each row
for idx, row in df_wide.iterrows():
    processed += 1
    if processed % 100 == 0:
        print(f"Processed {processed}/{total_rows} rows...")
    
    user_id = int(row['user_id'])
    year = int(row['year'])
    month = int(row['month'])
    
    # Format date as YYYY-MM-DD (using first day of month)
    date_str = f"{year}-{month:02d}-01"
    
    # Add each expense category
    for category in categories:
        if category in row and pd.notna(row[category]):
            amount = float(row[category])
            if amount > 0:  # Only add positive expenses
                transformed_rows.append({
                    'Name': f"user_{user_id}",
                    'Type': 'Expense',
                    'Category': category,
                    'Amount': round(amount, 2),
                    'Date': date_str
                })
    
    # Add monthly budget as income
    if 'monthly_budget' in row and pd.notna(row['monthly_budget']):
        budget = float(row['monthly_budget'])
        if budget > 0:
            transformed_rows.append({
                'Name': f"user_{user_id}",
                'Type': 'Income',
                'Category': 'Monthly Budget',
                'Amount': round(budget, 2),
                'Date': date_str
            })

print(f"Creating transformed DataFrame with {len(transformed_rows)} rows...")

# Create DataFrame
df_transformed = pd.DataFrame(transformed_rows)

# Sort by Name and Date for better readability
df_transformed = df_transformed.sort_values(['Name', 'Date', 'Category'])

# Save to CSV (overwrite the original)
df_transformed.to_csv("synthetic_expense_data_wide.csv", index=False)

print("\n" + "="*50)
print("TRANSFORMATION COMPLETE!")
print("="*50)
print(f"Original rows: {len(df_wide)}")
print(f"Transformed rows: {len(df_transformed)}")
print(f"Users available: {df_transformed['Name'].nunique()}")
print(f"Date range: {df_transformed['Date'].min()} to {df_transformed['Date'].max()}")
print(f"Total Income: ₹{df_transformed[df_transformed['Type']=='Income']['Amount'].sum():,.2f}")
print(f"Total Expenses: ₹{df_transformed[df_transformed['Type']=='Expense']['Amount'].sum():,.2f}")
print("\nSample data for user_1:")
print(df_transformed[df_transformed['Name']=='user_1'].head(10))
print("\nFile saved as: synthetic_expense_data_wide.csv")