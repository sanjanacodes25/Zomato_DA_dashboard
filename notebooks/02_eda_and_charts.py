import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import seaborn as sns
import numpy as np
import os

os.makedirs('../screenshots', exist_ok=True)

# ─── LOAD ───
df = pd.read_csv('../data/cleaned/zomato_global_clean.csv')
india = pd.read_csv('../data/cleaned/zomato_india_clean.csv')

# ─── STYLING ───
plt.rcParams.update({
    'figure.facecolor': 'white',
    'axes.facecolor': '#f9f9f9',
    'axes.grid': True,
    'grid.color': '#e0e0e0',
    'grid.linestyle': '--',
    'font.family': 'sans-serif',
    'axes.titlesize': 13,
    'axes.labelsize': 11,
})
ZOMATO_RED = '#E23744'

# ═══════════════════════════════════════════════════════
# CHART 1: Delivery penetration vs restaurant density
# ═══════════════════════════════════════════════════════
city_stats = india.groupby('City').agg(
    Restaurant_Count=('Restaurant_ID', 'count'),
    Delivery_Pct=('Has_Online_delivery', 'mean'),
    Avg_Rating=('Aggregate_rating', 'mean')
).reset_index()

city_stats = city_stats[city_stats['Restaurant_Count'] >= 10]
city_stats['Delivery_Pct'] = (city_stats['Delivery_Pct'] * 100).round(1)

fig, ax = plt.subplots(figsize=(10, 6))
scatter = ax.scatter(
    city_stats['Restaurant_Count'],
    city_stats['Delivery_Pct'],
    s=city_stats['Avg_Rating'] * 40,
    c=city_stats['Avg_Rating'],
    cmap='RdYlGn',
    alpha=0.8,
    edgecolors='white',
    linewidths=0.8
)
plt.colorbar(scatter, ax=ax, label='Avg Rating')

# Label top cities
for _, row in city_stats.nlargest(8, 'Restaurant_Count').iterrows():
    ax.annotate(row['City'], (row['Restaurant_Count'], row['Delivery_Pct']),
                fontsize=8, ha='left', xytext=(4, 2), textcoords='offset points')

ax.axhline(city_stats['Delivery_Pct'].mean(), color=ZOMATO_RED,
           linestyle='--', alpha=0.6, label='Avg delivery %')
ax.set_xlabel('Number of Restaurants')
ax.set_ylabel('Online Delivery Penetration (%)')
ax.set_title('Delivery Gap Analysis — Cities with High Density but Low Delivery %')
ax.legend()
plt.tight_layout()
plt.savefig('../screenshots/chart1_delivery_gap.png', dpi=150)
plt.close()
print("✓ Chart 1 saved")

# ═══════════════════════════════════════════════════════
# CHART 2: Cost vs Rating scatter (anomaly detection)
# ═══════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(10, 6))

tier_colors = {'Budget': '#4CAF50', 'Mid-range': '#2196F3',
               'Premium': '#FF9800', 'Fine Dining': '#E91E63'}

for tier, grp in india.groupby('Price_Tier'):
    ax.scatter(grp['Average_Cost_for_two'], grp['Aggregate_rating'],
               alpha=0.5, s=25, label=tier,
               color=tier_colors.get(tier, 'gray'))

# Quadrant lines
ax.axhline(india['Aggregate_rating'].median(), color='gray',
           linestyle='--', alpha=0.5, linewidth=1)
ax.axvline(india['Average_Cost_for_two'].median(), color='gray',
           linestyle='--', alpha=0.5, linewidth=1)

# Quadrant labels
ax.text(0.02, 0.97, 'Budget gems', transform=ax.transAxes,
        fontsize=9, color='green', va='top')
ax.text(0.6, 0.97, 'Premium gems', transform=ax.transAxes,
        fontsize=9, color='green', va='top')
ax.text(0.02, 0.05, 'Value traps', transform=ax.transAxes,
        fontsize=9, color=ZOMATO_RED, va='bottom')
ax.text(0.6, 0.05, 'Overpriced & poor', transform=ax.transAxes,
        fontsize=9, color=ZOMATO_RED, va='bottom')

ax.set_xlabel('Average Cost for Two (INR)')
ax.set_ylabel('Aggregate Rating')
ax.set_title('Cost vs Rating Anomaly Detection — Quadrant Analysis')
ax.legend(title='Price Tier', loc='center right')
plt.tight_layout()
plt.savefig('../screenshots/chart2_cost_vs_rating.png', dpi=150)
plt.close()
print("✓ Chart 2 saved")

# ═══════════════════════════════════════════════════════
# CHART 3: Cuisine performance heatmap
# ═══════════════════════════════════════════════════════
top_cuisines = india['Primary_Cuisine'].value_counts().head(10).index
top_cities   = india['City'].value_counts().head(8).index

heatmap_data = india[
    india['Primary_Cuisine'].isin(top_cuisines) &
    india['City'].isin(top_cities)
].groupby(['City', 'Primary_Cuisine'])['Aggregate_rating'].mean().unstack()

fig, ax = plt.subplots(figsize=(12, 6))
sns.heatmap(heatmap_data, annot=True, fmt='.2f', cmap='RdYlGn',
            center=3.5, vmin=2.5, vmax=4.8,
            linewidths=0.5, ax=ax,
            cbar_kws={'label': 'Avg Rating'})
ax.set_title('Cuisine Performance Matrix — City × Cuisine Avg Rating')
ax.set_xlabel('Primary Cuisine')
ax.set_ylabel('City')
plt.xticks(rotation=30, ha='right')
plt.tight_layout()
plt.savefig('../screenshots/chart3_cuisine_heatmap.png', dpi=150)
plt.close()
print("✓ Chart 3 saved")

# ═══════════════════════════════════════════════════════
# CHART 4: Top 20 High-Risk Restaurants (Risk Score)
# ═══════════════════════════════════════════════════════
top_risk = india.nlargest(20, 'Risk_Score')[
    ['Restaurant_Name', 'City', 'Aggregate_rating', 'Votes', 'Risk_Score']
].reset_index(drop=True)

fig, ax = plt.subplots(figsize=(10, 7))
bars = ax.barh(top_risk['Restaurant_Name'], top_risk['Risk_Score'],
               color=ZOMATO_RED, alpha=0.85)
ax.set_xlabel('Risk Score (Votes × (5 - Rating))')
ax.set_title('Top 20 High-Risk Partners — Dissatisfied High-Traffic Restaurants')
ax.invert_yaxis()

for bar, city in zip(bars, top_risk['City']):
    ax.text(bar.get_width() + 50, bar.get_y() + bar.get_height()/2,
            city, va='center', fontsize=8, color='gray')

plt.tight_layout()
plt.savefig('../screenshots/chart4_risk_score.png', dpi=150)
plt.close()
print("✓ Chart 4 saved")

# ═══════════════════════════════════════════════════════
# CHART 5: Delivery vs Table Booking — Revenue gap
# ═══════════════════════════════════════════════════════
segment = india.groupby(['Has_Table_booking', 'Has_Online_delivery']).agg(
    Count=('Restaurant_ID', 'count'),
    Avg_Rating=('Aggregate_rating', 'mean'),
    Avg_Cost=('Average_Cost_for_two', 'mean')
).reset_index()

segment['Segment'] = segment.apply(lambda r:
    f"Booking={'Yes' if r['Has_Table_booking']==1 else 'No'} / "
    f"Delivery={'Yes' if r['Has_Online_delivery']==1 else 'No'}", axis=1)

fig, axes = plt.subplots(1, 2, figsize=(12, 5))
colors = ['#4CAF50', '#2196F3', '#FF9800', ZOMATO_RED]

axes[0].bar(segment['Segment'], segment['Count'], color=colors, alpha=0.85)
axes[0].set_title('Restaurant Count by Service Type')
axes[0].set_ylabel('Count')
axes[0].tick_params(axis='x', rotation=15, labelsize=8)

axes[1].bar(segment['Segment'], segment['Avg_Rating'], color=colors, alpha=0.85)
axes[1].set_title('Avg Rating by Service Type')
axes[1].set_ylabel('Avg Rating')
axes[1].set_ylim(0, 5)
axes[1].tick_params(axis='x', rotation=15, labelsize=8)

plt.suptitle('Behavioral Split — Booking vs Delivery Adoption', fontsize=13, y=1.02)
plt.tight_layout()
plt.savefig('../screenshots/chart5_service_split.png', dpi=150)
plt.close()
print("✓ Chart 5 saved")

# ═══════════════════════════════════════════════════════
# EXPORT: Summary stats for Power BI
# ═══════════════════════════════════════════════════════
city_summary = india.groupby('City').agg(
    Total_Restaurants=('Restaurant_ID', 'count'),
    Avg_Rating=('Aggregate_rating', 'mean'),
    Avg_Cost=('Average_Cost_for_two', 'mean'),
    Delivery_Pct=('Has_Online_delivery', 'mean'),
    Booking_Pct=('Has_Table_booking', 'mean'),
    Total_Votes=('Votes', 'sum'),
    Avg_Risk_Score=('Risk_Score', 'mean')
).round(2).reset_index()
city_summary.to_csv('../data/cleaned/city_summary.csv', index=False)

cuisine_summary = india.groupby('Primary_Cuisine').agg(
    Count=('Restaurant_ID', 'count'),
    Avg_Rating=('Aggregate_rating', 'mean'),
    Avg_Cost=('Average_Cost_for_two', 'mean'),
    Avg_Risk=('Risk_Score', 'mean')
).round(2).reset_index()
cuisine_summary.to_csv('../data/cleaned/cuisine_summary.csv', index=False)

print("\n✓ Summary CSVs exported for Power BI")
print("\n=== EDA Complete ===")
print(f"Total India restaurants analyzed: {len(india)}")
print(f"Cities covered: {india['City'].nunique()}")
print(f"Cuisines covered: {india['Primary_Cuisine'].nunique()}")