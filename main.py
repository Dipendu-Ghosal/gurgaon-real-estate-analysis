from pathlib import Path
import argparse
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


def load_and_clean_data(csv_path: Path) -> tuple[pd.DataFrame, int]:
    """Load Gurgaon real estate CSV data, clean fields, and drop duplicate rows."""
    df = pd.read_csv(csv_path)
    raw_count = len(df)

    # Standardize column names
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
        .str.replace("(", "", regex=False)
        .str.replace(")", "", regex=False)
    )

    # Clean numeric columns
    df["price"] = df["price"].astype(str).str.replace(",", "", regex=False).astype(float)
    df["area"] = df["area"].astype(str).str.replace(",", "", regex=False).astype(int)
    df["rate_per_sqft"] = (
        df["rate_per_sqft"].astype(str).str.replace(",", "", regex=False).astype(int)
    )

    # Trim whitespace across all text columns before deduplication
    text_cols = ["status", "property_type", "locality", "builder_name", "society", "company_name", "flat_type"]
    for col in text_cols:
        df[col] = df[col].astype(str).str.strip()

    # Normalize key categorical columns
    df["status"] = df["status"].str.lower()
    df["flat_type"] = df["flat_type"].str.lower()
    df["rera_approval"] = (
        df["rera_approval"]
        .str.strip()
        .str.lower()
        .map({"approved by rera": True, "not approved by rera": False})
    )

    df = df.drop_duplicates().reset_index(drop=True)
    return df, raw_count


def save_scatter_plot(
    df: pd.DataFrame,
    x_col: str,
    y_col: str,
    title: str,
    xlabel: str,
    ylabel: str,
    output_path: Path,
    show_plots: bool = False,
) -> None:
    """Create and save a scatter plot capped at the 99th percentile of area to keep clusters readable."""
    area_cap = df["area"].quantile(0.99)
    plot_df = df[df["area"] <= area_cap]

    plt.figure(figsize=(9, 5))
    sns.scatterplot(data=plot_df, x=x_col, y=y_col, alpha=0.4, s=25)
    plt.title(f"{title} (<= 99th Percentile Area)")
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)

    if show_plots:
        plt.show()
    plt.close()


def run_analysis(show_plots: bool = False) -> None:
    """Run exploratory data analysis answering 10 real estate market questions."""
    base_dir = Path(__file__).resolve().parent
    charts_dir = base_dir / "charts"
    charts_dir.mkdir(exist_ok=True)

    df, raw_count = load_and_clean_data(base_dir / "data.csv")
    print(f"Loaded {raw_count:,} raw rows -> {len(df):,} unique records ({raw_count - len(df):,} duplicates removed).\n")

    # Question 1: Which is the costliest flat in the dataset?
    flats_df = df[df["flat_type"].isin(["apartment", "floor", "penthouse"])]
    costliest_flat = flats_df.loc[flats_df["price"].idxmax()]
    print(
        f"1. Costliest flat: {costliest_flat['bhk_count']} BHK {costliest_flat['flat_type']} in "
        f"{costliest_flat['locality']} priced at Rs {costliest_flat['price'] / 1e7:.2f} Cr "
        f"({costliest_flat['area']:,} sqft at Rs {costliest_flat['rate_per_sqft']:,}/sqft), "
        f"built by {costliest_flat['builder_name']} in {costliest_flat['society']} "
        f"(RERA approved: {costliest_flat['rera_approval']})."
    )

    # Question 2: Which locality has the highest average price?
    highest_avg_price_loc = df.groupby("locality")["price"].mean().idxmax()
    highest_avg_price_val = df.groupby("locality")["price"].mean().max() / 1e7
    print(f"2. Locality with highest average price: {highest_avg_price_loc} (Rs {highest_avg_price_val:.2f} Cr).")

    # Question 3: Which locality has the highest rate per square foot?
    highest_avg_rate_loc = df.groupby("locality")["rate_per_sqft"].mean().idxmax()
    highest_avg_rate_val = df.groupby("locality")["rate_per_sqft"].mean().max()
    print(f"3. Locality with highest average rate/sqft: {highest_avg_rate_loc} (Rs {highest_avg_rate_val:,.0f}/sqft).")

    # Question 4: Do ready-to-move properties cost more than under-construction properties?
    rtm = df[df["status"] == "ready to move"]["price"]
    uc = df[df["status"] == "under construction"]["price"]
    print(
        f"4. Ready-to-move vs Under-construction: "
        f"Mean is higher for ready-to-move (Rs {rtm.mean() / 1e7:.2f} Cr vs Rs {uc.mean() / 1e7:.2f} Cr), "
        f"while median is higher for under-construction (Rs {uc.median() / 1e7:.2f} Cr vs Rs {rtm.median() / 1e7:.2f} Cr)."
    )

    # Question 5: Do RERA-approved properties command a price premium?
    rera_yes = df[df["rera_approval"] == True]["price"]
    rera_no = df[df["rera_approval"] == False]["price"]
    print(
        f"5. RERA approval impact: "
        f"Using median (to control for luxury outliers), RERA-approved properties command a premium "
        f"(Rs {rera_yes.median() / 1e7:.2f} Cr vs Rs {rera_no.median() / 1e7:.2f} Cr), "
        f"even though non-RERA mean is skewed higher by luxury outliers (Rs {rera_no.mean() / 1e7:.2f} Cr vs Rs {rera_yes.mean() / 1e7:.2f} Cr)."
    )

    # Question 6: How does area (sqft) impact property price?
    price_corr = df["area"].corr(df["price"])
    save_scatter_plot(
        df=df,
        x_col="area",
        y_col="price",
        title="Impact of Area on Property Price",
        xlabel="Area (sqft)",
        ylabel="Price (INR)",
        output_path=charts_dir / "area_vs_price.png",
        show_plots=show_plots,
    )
    print(f"6. Area vs Price correlation: {price_corr:.3f} (chart saved to charts/area_vs_price.png).")

    # Question 7: Which BHK configuration is the most expensive on average?
    # Exclude plot listings and anomalous scraped sector numbers (>10) stored in bhk_count
    valid_bhk = df[(df["flat_type"] != "plot") & (df["bhk_count"].between(1, 10))]
    bhk_stats = valid_bhk.groupby("bhk_count")["rate_per_sqft"].agg(["mean", "median"])
    print(
        f"7. Most expensive BHK configuration (excluding plot/outlier artifacts): "
        f"{bhk_stats['mean'].idxmax()} BHK by mean rate (Rs {bhk_stats['mean'].max():,.0f}/sqft) "
        f"and {bhk_stats['median'].idxmax()} BHK by median rate (Rs {bhk_stats['median'].max():,.0f}/sqft)."
    )

    # Question 8: Which property type (Apartment, Floor, Plot, etc.) is the costliest?
    type_rate = df.groupby("flat_type")["rate_per_sqft"].mean()
    print(
        f"8. Costliest property type by average rate/sqft: "
        f"{type_rate.idxmax()} (Rs {type_rate.max():,.0f}/sqft)."
    )

    # Question 9: Do certain builders or companies consistently price higher?
    company_counts = df["company_name"].value_counts()
    established_companies = company_counts[company_counts >= 10].index
    top_5_companies = (
        df[df["company_name"].isin(established_companies) & (df["company_name"] != "Outside")]
        .groupby("company_name")["rate_per_sqft"]
        .mean()
        .nlargest(5)
    )
    print("9. Top 5 developers (>=10 listings) by average rate/sqft:")
    for company, rate in top_5_companies.items():
        print(f"   - {company}: Rs {rate:,.0f}/sqft")

    # Question 10: Are larger homes always more expensive per square foot?
    rate_corr = df["area"].corr(df["rate_per_sqft"])
    save_scatter_plot(
        df=df,
        x_col="area",
        y_col="rate_per_sqft",
        title="Impact of Area on Rate per Square Foot",
        xlabel="Area (sqft)",
        ylabel="Rate per sqft (INR)",
        output_path=charts_dir / "area_vs_rate_per_sqft.png",
        show_plots=show_plots,
    )
    print(f"10. Area vs Rate/sqft correlation: {rate_corr:.3f} (chart saved to charts/area_vs_rate_per_sqft.png).")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Gurgaon Real Estate Market EDA")
    parser.add_argument("--show", action="store_true", help="Display plots interactively")
    args = parser.parse_args()
    run_analysis(show_plots=args.show)
