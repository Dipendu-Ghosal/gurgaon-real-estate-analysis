# Gurgaon Real Estate Market Analysis

Exploratory Data Analysis (EDA) of residential property listings across Gurgaon, India, answering 10 key pricing, locality, builder, and regulatory questions to support data-backed real estate decisions.

## Project Highlights
- **Data Cleaning & Deduplication:** Standardized column names, parsed comma-formatted currency and rate strings (`price`, `rate_per_sqft`), trimmed whitespace across all categorical fields, normalized RERA approval flags, and removed **5,292 duplicate listings** (`19,515` raw rows -> `14,223` unique records across `245` localities and `725` builders).
- **Data Quality Handling:** Filtered out plot-listing scraping artifacts in `bhk_count` (where sector numbers such as `89`, `99`, `102`, `112`, `114` appeared as BHK counts) and used **median alongside mean** to avoid distortion from ultra-luxury outliers.

## Key Insights
1. **Costliest Flat:** A `6 BHK` apartment in **Sector 42** (`DLF Camellias`) listed at **Rs 122.63 Cr** (`16,500 sqft` at `Rs 74,323/sqft`).
2. **Most Expensive Locality (Average Price):** **Baliawas** (`Rs 58.33 Cr` average).
3. **Highest Average Rate per Sq. Ft.:** **Sector 42** (`Rs 55,989/sqft` average).
4. **Ready-to-Move vs. Under-Construction:** Ready-to-move properties show a higher mean price (`Rs 4.15 Cr` vs. `Rs 3.96 Cr`), whereas under-construction listings have a higher median price (`Rs 2.86 Cr` vs. `Rs 2.60 Cr`).
5. **RERA Approval Impact:** Using median pricing to control for luxury outliers, RERA-approved properties command a price premium (`Rs 2.71 Cr` vs. `Rs 2.58 Cr` for non-RERA).
6. **Area vs. Price:** Positive overall relationship (`r = 0.197`), with wide dispersion driven by locality and luxury positioning.
7. **Most Expensive BHK Configuration:** Among residential properties (`1–10 BHK`, excluding plots), **6 BHK** leads by mean rate (`Rs 24,009/sqft`) and **5 BHK** leads by median rate (`Rs 16,881/sqft`).
8. **Costliest Property Type:** **Villas** average the highest rate per sq. ft. (`Rs 17,740/sqft`).
9. **Top Priced Developers (>= 10 listings):** Tulip (`Rs 28,571/sqft`), Prom (`Rs 27,359/sqft`), M3M (`Rs 24,319/sqft`), Tribeca (`Rs 24,119/sqft`), and B (`Rs 24,019/sqft`).
10. **Economies of Scale:** Larger homes are not automatically more expensive per square foot (`r = -0.001` between `area` and `rate_per_sqft`); location and developer brand dominate per-sqft pricing.

## Visualizations

| Impact of Area on Property Price | Impact of Area on Rate per Sq. Ft. |
| :---: | :---: |
| ![Impact of Area on Property Price](charts/area_vs_price.png) | ![Impact of Area on Rate per Square Foot](charts/area_vs_rate_per_sqft.png) |

## Tech Stack
- **Language:** Python
- **Libraries:** Pandas, Matplotlib, Seaborn

## How to Run

```bash
pip install -r requirements.txt
python main.py
```

Pass `--show` to open interactive chart windows in addition to saving PNGs in `charts/`:

```bash
python main.py --show
```

## Dataset & Attribution
- **Dataset:** Gurgaon Real Estate Dataset
- **Author / Source:** [nikhilmehrahr26 on Kaggle](https://www.kaggle.com/datasets/nikhilmehrahr26/gurgaon-real-estate-dataset)
- All raw property listing data (`data.csv`) belongs to its respective creator and contributors on Kaggle and is used here strictly for educational and analytical portfolio purposes.
