import pandas as pd
import numpy as np
import os

# ─────────────────────────────────────────
# LOAD RAW DATA
# ─────────────────────────────────────────
df = pd.read_csv('../data/raw/zomato.csv', encoding='latin-1')
country_df = pd.read_excel('../data/raw/Country-Code.xlsx')

print("Raw shape:", df.shape)
print("\nColumns:", df.columns.tolist())
print("\nNull counts:\n", df.isnull().sum())

# ─────────────────────────────────────────
# STEP 1: MERGE COUNTRY NAMES
# ─────────────────────────────────────────
df = df.merge(country_df, on='Country Code', how='left')
print("\nCountries found:", df['Country'].unique())

# ─────────────────────────────────────────
# STEP 2: HANDLE NULLS
# ─────────────────────────────────────────
# Drop rows with no rating
df = df[df['Aggregate rating'] > 0].copy()

# Fill missing cuisines
df['Cuisines'] = df['Cuisines'].fillna('Unknown')

# Fill missing currency
df['Currency'] = df['Currency'].fillna('Unknown')

print(f"\nAfter removing 0-rating rows: {df.shape[0]} records")

# ─────────────────────────────────────────
# STEP 3: CLEAN COLUMN NAMES (Power BI friendly)
# ─────────────────────────────────────────
df.columns = [col.strip().replace(' ', '_') for col in df.columns]

# ─────────────────────────────────────────
# STEP 4: STANDARDIZE BINARY COLUMNS
# ─────────────────────────────────────────
df['Has_Online_delivery'] = df['Has_Online_delivery'].map({'Yes': 1, 'No': 0})
df['Has_Table_booking']   = df['Has_Table_booking'].map({'Yes': 1, 'No': 0})

# ─────────────────────────────────────────
# STEP 5: PRICE TIER LABELS
# ─────────────────────────────────────────
tier_map = {1: 'Budget', 2: 'Mid-range', 3: 'Premium', 4: 'Fine Dining'}
df['Price_Tier'] = df['Price_range'].map(tier_map)

# ─────────────────────────────────────────
# STEP 6: RATING CATEGORY
# ─────────────────────────────────────────
def rating_category(r):
    if r >= 4.5: return 'Excellent'
    elif r >= 4.0: return 'Very Good'
    elif r >= 3.5: return 'Good'
    elif r >= 3.0: return 'Average'
    else: return 'Poor'

df['Rating_Category'] = df['Aggregate_rating'].apply(rating_category)

# ─────────────────────────────────────────
# STEP 7: RISK SCORE (Key custom metric)
# ─────────────────────────────────────────
# High votes + low rating = dissatisfied loyal customers
df['Risk_Score'] = df['Votes'] * (5 - df['Aggregate_rating'])
df['Risk_Score'] = df['Risk_Score'].round(2)

# ─────────────────────────────────────────
# STEP 8: PRIMARY CUISINE (first cuisine listed)
# ─────────────────────────────────────────
df['Primary_Cuisine'] = df['Cuisines'].apply(lambda x: str(x).split(',')[0].strip())

# ─────────────────────────────────────────
# STEP 9: COST NORMALIZATION
# Filter to India only for Jaipur-angle analysis
# ─────────────────────────────────────────
india_df = df[df['Country'] == 'India'].copy()
print(f"\nIndia records: {india_df.shape[0]}")
print("India cities:", india_df['City'].value_counts().head(10))

# ─────────────────────────────────────────
# STEP 10: SAVE CLEANED FILES
# ─────────────────────────────────────────
os.makedirs('../data/cleaned', exist_ok=True)

df.to_csv('../data/cleaned/zomato_global_clean.csv', index=False)
india_df.to_csv('../data/cleaned/zomato_india_clean.csv', index=False)

print("\n✓ Saved: zomato_global_clean.csv")
print("✓ Saved: zomato_india_clean.csv")
print("\nFinal columns:", df.columns.tolist())