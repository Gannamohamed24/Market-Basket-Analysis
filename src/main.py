from pathlib import Path
import random
import subprocess
import sys
import pandas as pd

from src.data_preparation import load_data, explore_data, inspect_products
from src.data_cleaning import clean_data, filter_products
from src.transactions import create_transactions, encode_transactions
from src.frequent_itemsets import find_frequent_itemsets
from src.recommendation import generate_association_rules, recommend_products
from src.Visualization import (
    plot_top_association_rules,
    plot_support_vs_confidence,
    plot_lift_distribution,
    plot_product_recommendations,
)

# Project Directories
PROJECT_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = PROJECT_DIR / "output"
CHARTS_DIR = OUTPUT_DIR / "charts"
GUI_PATH = PROJECT_DIR / "src" / "gui.py"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
CHARTS_DIR.mkdir(parents=True, exist_ok=True)


# Build Product Names Dictionary
def build_product_names(df):

    if not {"StockCode", "Description"}.issubset(df.columns):
        return {}

    products = df[["StockCode", "Description"]].dropna(subset=["StockCode"]).copy()

    products["StockCode"] = products["StockCode"].astype(str).str.strip()

    products["Description"] = products["Description"].fillna("").astype(str).str.strip()

    products = products.drop_duplicates("StockCode")

    return dict(zip(products["StockCode"], products["Description"]))


# Format Itemsets Before Saving
def format_itemsets(df, columns):

    df = df.copy()

    for column in columns:
        df[column] = df[column].apply(lambda items: ", ".join(sorted(items)))

    return df


def run_analysis():

    print("\n========== MARKET BASKET ANALYSIS ==========\\n")

    # 1. Load and Explore Dataset
    df = load_data()
    explore_data(df)
    inspect_products(df)

    # 2. Clean and Filter Data
    cleaned_df = clean_data(df)
    filtered_df = filter_products(cleaned_df)

    # 3. Build Product Names
    product_names = build_product_names(filtered_df) or build_product_names(df)

    product_names_df = pd.DataFrame(
        list(product_names.items()), columns=["Product Code", "Product Name"]
    )

    product_names_df.to_csv(OUTPUT_DIR / "product_names.csv", index=False)

    # 4. Create and Encode Transactions
    transactions = create_transactions(filtered_df)

    # Save the transaction count for the Overview page KPI.
    pd.DataFrame([{"total_transactions": len(transactions)}]).to_csv(
        OUTPUT_DIR / "analysis_summary.csv", index=False
    )

    encoded_df = encode_transactions(transactions)

    # 5. Find Frequent Itemsets
    frequent_itemsets = find_frequent_itemsets(encoded_df, min_support=0.01)

    format_itemsets(frequent_itemsets, ["itemsets"]).to_csv(
        OUTPUT_DIR / "frequent_itemsets.csv", index=False
    )

    print("\nFrequent Itemsets Saved Successfully!")

    # 6. Generate Association Rules
    rules_df = generate_association_rules(
        frequent_itemsets, min_confidence=0.5, min_lift=1.0, min_support=0.01
    )

    format_itemsets(rules_df, ["antecedents", "consequents"]).to_csv(
        OUTPUT_DIR / "association_rules.csv", index=False
    )

    print("Association Rules Saved Successfully!")

    # 7. Generate Visualizations
    if not rules_df.empty:

        plot_top_association_rules(
            rules_df, output_dir=CHARTS_DIR, top_n=10, product_names=product_names
        )

        plot_support_vs_confidence(rules_df, output_dir=CHARTS_DIR)

        plot_lift_distribution(rules_df, output_dir=CHARTS_DIR)

    # 8. Generate Random Cart
    top_n = 5
    random_cart = []

    if not rules_df.empty:

        random_rule = rules_df.sample(n=1).iloc[0]
        random_cart = sorted(random_rule["antecedents"])

        extra_pool = sorted(set().union(*rules_df["antecedents"]) - set(random_cart))

        if extra_pool and random.random() < 0.5:
            random_cart.append(random.choice(extra_pool))

    # 9. Generate Recommendations
    recommendations = recommend_products(
        random_cart, rules_df, top_n=top_n, product_names=product_names
    )

    # 10. Visualize Recommendations
    if recommendations:

        plot_product_recommendations(
            recommendations=recommendations,
            output_dir=CHARTS_DIR,
            cart_items=random_cart,
            product_names=product_names,
        )

    # 11. Display Results
    print(f"\n========== RANDOM CART: {random_cart} ==========")

    print(f"========== TOP {top_n} RECOMMENDATIONS ==========")

    if not recommendations:
        print("No matching recommendations found for this cart.")

    else:
        for idx, rec in enumerate(recommendations, start=1):

            name = f" ({rec['product_name']})" if rec.get("product_name") else ""

            print(
                f"{idx}. Product: {rec['product_code']}{name} | "
                f"Score: {rec['score']} | "
                f"Confidence: {rec['confidence']} | "
                f"Lift: {rec['lift']} | "
                f"Rule: {rec['matched_rule']}"
            )

    print("\n========== ANALYSIS COMPLETED ==========\\n")

    # 12. Return Results
    return {
        "total_rows": len(df),
        "cleaned_rows": len(cleaned_df),
        "filtered_rows": len(filtered_df),
        "total_transactions": len(transactions),
        "total_products": len(product_names),
        "frequent_itemsets": len(frequent_itemsets),
        "association_rules": len(rules_df),
        "product_names": product_names,
        "random_cart": random_cart,
        "recommendations": recommendations,
    }


def launch_gui():

    if not GUI_PATH.is_file():
        raise FileNotFoundError(f"GUI file not found: {GUI_PATH}")

    print("\nLaunching Market Basket Analytics GUI...")

    command = [
        sys.executable,
        "-m",
        "streamlit",
        "run",
        str(GUI_PATH),
    ]

    subprocess.run(command, cwd=str(PROJECT_DIR), check=True)


if __name__ == "__main__":

    run_analysis()
    launch_gui()
