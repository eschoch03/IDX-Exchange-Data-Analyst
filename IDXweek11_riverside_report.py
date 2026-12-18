# -*- coding: utf-8 -*-
"""
IDX Exchange Internship - Weeks 11-12: Market Intelligence Report
Area: Riverside County (January 2024 - September 2026)

@author: Emma

Calculates the numbers for the 1-page market intelligence report: market
overview, pricing trends, market activity, and competitive landscape.
Uses the same rules as the Tableau dashboards so the report and the
dashboards agree.

Years are compared for January-September only, since 2026 data ends in
September.

The script is organized in cells that follow the report sections.
Run the cells in order.
"""

# %% Cell 1: Load the data for Riverside County

import pandas as pd

folder = r"C:\Users\Emma\MY_IDX_FILES\csv"
county = "Riverside"

sold = pd.read_csv(folder + r"\sold_flagged.csv", low_memory=False)
listings = pd.read_csv(folder + r"\listings_cleaned.csv", low_memory=False)

sold = sold[sold["CountyOrParish"] == county]
listings = listings[listings["CountyOrParish"] == county]

# CSV files store dates as text, so they are converted again after loading
sold["CloseDate"] = pd.to_datetime(sold["CloseDate"], errors="coerce")
listings["ListingContractDate"] = pd.to_datetime(
    listings["ListingContractDate"], errors="coerce")

# keep January-September of each year so the three years are comparable
sold = sold[sold["CloseDate"].dt.month <= 9]
listings = listings[listings["ListingContractDate"].dt.month <= 9]

sold["year"] = sold["CloseDate"].dt.year
listings["year"] = listings["ListingContractDate"].dt.year

# same rules as the dashboards: medians and averages exclude outliers
typical = sold[sold["any_outlier_flag"] == False]

print("Sold records (Jan-Sep):    ", len(sold))
print("Listing records (Jan-Sep): ", len(listings))

# display settings so tables print with readable numbers
pd.set_option("display.float_format", "{:,.2f}".format)
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

# %% Cell 2: Market overview

overview = typical.groupby("year").agg(
    median_close_price=("ClosePrice", "median"),
    average_days_on_market=("DaysOnMarket", "mean"),
    median_days_on_market=("DaysOnMarket", "median"))
print(overview)

# %% Cell 3: Pricing trends

# close to original ratio also keeps only ratios between 0.5 and 1.5
ratio_ok = typical[typical["close_to_original_list_ratio"].between(0.5, 1.5)]

pricing = pd.DataFrame({
    "median_price_per_sqft": typical.groupby("year")["price_per_sqft"].median(),
    "median_sold_to_list_ratio": typical.groupby("year")["price_ratio"].median(),
    "average_close_to_original_ratio":
        ratio_ok.groupby("year")["close_to_original_list_ratio"].mean()})
print(pricing)

# %% Cell 4: Market activity

# sales volume uses the price ratio rule from the competitive dashboards,
# so mistyped close prices do not inflate the total
valid_prices = sold[sold["price_ratio"].between(0.5, 1.5)]

activity = pd.DataFrame({
    "new_listings": listings.groupby("year")["ListingKey"].nunique(),
    "homes_sold": sold.groupby("year")["ListingKey"].nunique(),
    "sales_volume": valid_prices.groupby("year")["ClosePrice"].sum()})
activity["sold_per_new_listing"] = activity["homes_sold"] / activity["new_listings"]
print(activity)

# %% Cell 5: Competitive landscape

# top 5 listing agents and offices by sales volume, January 2024 - September 2026
# (all months are used here, not only January-September)
sold_all = pd.read_csv(folder + r"\sold_flagged.csv", low_memory=False)
sold_all = sold_all[sold_all["CountyOrParish"] == county]
sold_all = sold_all[sold_all["price_ratio"].between(0.5, 1.5)]

top_agents = sold_all.groupby("ListAgentFullName").agg(
    sales_volume=("ClosePrice", "sum"),
    units=("ListingKey", "nunique"))
print(top_agents.sort_values("sales_volume", ascending=False).head(5))

top_offices = sold_all.groupby("ListOfficeName").agg(
    sales_volume=("ClosePrice", "sum"),
    units=("ListingKey", "nunique"))
print(top_offices.sort_values("sales_volume", ascending=False).head(5))

# share of county sales volume held by the top 5 offices
office_share = (
    top_offices["sales_volume"].sort_values(ascending=False).head(5).sum()
    / sold_all["ClosePrice"].sum() * 100)
print("Top 5 offices' share of sales volume (%):", round(office_share, 2))
