# AI1030 Individual Assignment 2 — Market Basket Analysis

This project delivers an end-to-end market basket analysis on supermarket transaction data, covering data cleaning, price assignment, basket totals, co-occurrence counting for item pairs and triples, association rule mining, and visualizations. All artifacts are reproducible and auditable.

## Project Structure
```
self_assignment2/
├── AI1030_IA2_Brief.pdf           # Assignment brief
├── groceries.csv                  # Raw data (one transaction per line, comma-separated)
├── myclass.py                     # Core analysis class and methods
├── main.py                        # Entry point
├── brief_extracted.txt            # PDF summary (reference)
# Generated after running
├── transactions_clean.parquet     # Canonical long table (transaction_id, product)
├── product_prices.csv             # Product-to-price mapping (fixed RNG seed)
├── transactions_priced.csv        # Enhanced transactions (with basket totals)
├── topk_pairs.csv                 # Top-k co-occurring pairs
├── topk_triples.csv               # Top-k co-occurring triples
├── association_rules_pairs.csv    # Association rules (pairs)
├── association_rules_triples.csv  # Association rules (triples)
├── barchart_top15_items.png       # Top-15 item frequency bar chart
├── histogram_basket_size_total.png# Basket size and total distributions
├── heatmap_cooccurrence.png       # Co-occurrence matrix heatmap
├── barchart_topk_pairs.png        # Top-k pair frequency bar chart
├── network_top_pairs.png          # Top-k pairs network (adjacency style)
├── network_top_pairs_nx.png       # Top-k pairs network (NetworkX)
├── report.txt                     # Project report (English prose)
└── report.docx                    # Project report (Word; may be older)
```

## Environment and Dependencies
- Python: `3.10+` recommended (developed on `CPython 3.12`).
- Required packages:
  - `pandas`
  - `numpy`
  - `matplotlib`
  - `seaborn`
  - `networkx`

Install dependencies (if `requirements.txt` is not provided):
```bash
pip install pandas numpy matplotlib seaborn networkx
```

## Quick Start
1. Place `groceries.csv` in the project root.
2. Run from the root directory:
   ```bash
   python3 main.py
   ```
3. Inspect the generated CSV/Parquet/PNG files and the `report.txt` after completion.

## Data Format and Cleaning
- Raw data: each line is a transaction with comma-separated items; inconsistencies include mixed case, leading/trailing whitespace, and compound names (e.g., `fruit/vegetable juice`).
- Cleaning steps:
  - Lowercase all item names;
  - Strip leading/trailing whitespace (`strip()`);
  - Compress internal spaces and join with underscores (normalize `fruit/vegetable juice` to `fruit/vegetable_juice`);
  - Remove empty/whitespace-only entries;
  - Drop transactions with `basket_size < 2`;
  - Write a canonical long table: `transactions_clean.parquet`.

## Method Overview
- Price assignment and totals:
  - Build a stable, alphabetically sorted key from the unique product set;
  - Use a fixed random seed `numpy.default_rng(42)` to generate prices in `[0.5, 15.0)`;
  - Sum item prices per transaction to compute `basket_total`, default missing prices to `0.0` for robustness;
  - Output `product_prices.csv` and `transactions_priced.csv`.
- Co-occurrence counting (pairs and triples):
  - Deduplicate and sort items alphabetically per basket to avoid duplicate counting and key fragmentation;
  - Generate all 2- and 3-item combinations and accumulate support counts;
  - Threshold and sorting: default `min_count = 20`, sort by `(-support_count, itemset)`, then take `TOPK` (default 10).
- Association rules (Pairs & Triples):
  - Pairs: `a → b`, `b → a`; Triples: `ab → c`, `ac → b`, `bc → a`;
  - Metrics: `support = count(X ∪ Y) / N`, `confidence = count(X ∪ Y) / count(X)`, `lift = confidence / support(Y)`;
  - Results are sorted by confidence and lift and saved to CSV.
- Visualizations:
  - Bar charts, histograms, heatmaps, and network graphs (including NetworkX), output to PNG files.

## Runtime Parameters
- Tunable in `myclass.py`:
  - `MIN_COUNT`: minimum support threshold (default 20);
  - `TOPK`: number of top results (default 10).
- To adjust the price range or RNG seed, modify the price assignment method (defaults to `[0.5, 15.0)` and seed `42`).

## Output Files
- `transactions_clean.parquet`: canonical long table for aggregation and retrieval.
- `product_prices.csv`: stable, reproducible product-to-price mapping.
- `transactions_priced.csv`: transaction-level table including `basket_total`.
- `topk_pairs.csv` / `topk_triples.csv`: top-k co-occurring pairs/triples (with counts and scores).
- `association_rules_pairs.csv` / `association_rules_triples.csv`: association rules sorted by confidence and lift.
- PNG charts: EDA and network visualization results.

## Reproducibility and Design Choices
- Fixed RNG seed `42` and lexicographic sorting ensure stability of prices and combination keys.
- CSV outputs are written without pandas indices (`index=False`).
- `transaction_id` is assigned in load order; after filtering small baskets the original IDs are retained for traceability. If continuous numbering (`1..M`) is preferred, re-index post-cleaning.

## Notes / FAQ
- If triples are empty, the threshold is likely too high: lower `MIN_COUNT` or first inspect unfiltered counts.
- Ensure the column name matches (`items` in this project) to avoid mismatches with external scripts using `Items`.
- Raw `groceries.csv` contains compound names and whitespace; normalization is key to avoiding counting biases.

## License
This project is for coursework and learning purposes. No explicit open-source license is attached; please check with the author or course staff before redistribution.