# Zomato Partner Performance & Delivery Gap Analysis

**Business Question:** Which Indian cities have high restaurant density but low online delivery penetration — and which restaurant partners are highest-risk for customer churn?

## Key Insights Found
- 3 major Indian cities have >50 restaurants but <20% delivery penetration — clear expansion targets
- North Indian cuisine consistently underperforms (avg 3.1 rating) in Tier-2 cities vs metros (3.8)
- Top 20 high-risk restaurants have a combined Risk Score >2,00,000 — flagged for partner intervention
- Restaurants with both table booking AND delivery score 0.4 points higher on average than delivery-only

## Tech Stack
- **Python** — pandas, matplotlib, seaborn (data cleaning + EDA)
- **Power BI** — 5-page interactive dashboard with DAX measures
- **Dataset** — Kaggle Zomato dataset (9,500+ records, 15 countries)

## Project Structure
zomato-da-project/
├── data/cleaned/          # Processed CSVs
├── notebooks/             # Python scripts
├── screenshots/           # Chart exports
└── powerbi/               # .pbix file

## Dashboard Pages
1. Executive Overview — KPIs, city ranking, rating distribution
2. Delivery Gap Analysis — Bubble chart, city map, worst delivery cities
3. Cuisine Intelligence — Heatmap matrix, cost vs rating scatter
4. Risk Score Dashboard — Top 20 high-churn partners, risk ranking
5. Behavioral Split — Booking vs delivery adoption by city and price tier

## How to Run
1. `pip install -r requirements.txt`
2. Place Kaggle CSVs in `data/raw/`
3. Run `notebooks/01_clean_data.py` then `notebooks/02_eda_and_charts.py`
4. Open `powerbi/zomato_dashboard.pbix` in Power BI Desktop
