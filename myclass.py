import pandas
import numpy as np
import itertools
from collections import Counter
import matplotlib.pyplot as plt
import networkx as nx

MIN_COUNT = 20
TOPK = 10


class Sheet:
    pd: pandas.DataFrame

    def __init__(self, filepath: str):
        raw = pandas.read_csv(filepath, header=None)
        items_series = raw.apply(lambda row: [str(x) for x in row.dropna().tolist()], axis=1)
        df = pandas.DataFrame({
            "transaction_id": np.arange(1, len(items_series) + 1),
            "items": items_series
        })
        df["basket_size"] = df["items"].apply(len)
        self.pd = df
        self.price_map: dict[str, float] = {}
        self._pair_counts: Counter = Counter()
        self._triple_counts: Counter = Counter()

    def print_data_dictionary(self) -> None:
        print("Data Dictionary:")
        print("- transaction_id: int, unique identifier for each basket")
        print("- items: list[str], products in the basket")
        print("- basket_size: int, number of items in the basket")
        if "basket_total" in self.pd.columns:
            print("- basket_total: float, sum of item prices in the basket")

    def num_transactions(self) -> int:
        return int(len(self.pd))

    def num_unique_products(self) -> int:
        products = set()
        for lst in self.pd["items"]:
            products.update(lst)
        return len(products)

    def _basket_sizes(self) -> np.ndarray:
        return self.pd["basket_size"].to_numpy()

    def basket_size(self) -> list:
        sizes = self._basket_sizes()
        if sizes.size == 0:
            return [0, 0.0, 0.0]
        return [int(sizes.min()), float(np.median(sizes)), float(np.percentile(sizes, 95))]

    def basket_size_median(self) -> list:
        return self.basket_size()

    def basket_size_95th_percentile(self) -> list:
        return self.basket_size()

    def top_20_products_by_frequency(self) -> dict:
        c = Counter()
        for lst in self.pd["items"]:
            c.update(lst)
        top = c.most_common(20)
        return {k: v for k, v in top}

    def lower_case(self) -> None:
        self.pd["items"] = self.pd["items"].apply(lambda lst: [x.lower() for x in lst])

    def strip_whitespace(self) -> None:
        self.pd["items"] = self.pd["items"].apply(lambda lst: [x.strip() for x in lst])

    def replace_spaces(self) -> None:
        self.pd["items"] = self.pd["items"].apply(lambda lst: ["_".join(x.split()) for x in lst])

    def check_empty(self) -> None:
        self.pd["items"] = self.pd["items"].apply(lambda lst: [x for x in lst if isinstance(x, str) and x.strip() != ""])
        self.pd["basket_size"] = self.pd["items"].apply(len)

    def check_invalid(self) -> None:
        self.check_empty()

    def drop_small_baskets(self, min_size: int) -> None:
        self.pd = self.pd[self.pd["basket_size"] >= int(min_size)].reset_index(drop=True)

    def save_canonical_data_dictionary(self, filepath: str) -> None:
        long = self.pd.explode("items")[['transaction_id', 'items']].rename(columns={'items': 'product'})
        long.to_parquet(filepath, index=False)


    def save_price_level(self, filepath: str) -> None:
        products = sorted({x for lst in self.pd["items"] for x in lst})
        rng = np.random.default_rng(42)
        prices = rng.uniform(0.5, 15.0, size=len(products))
        self.price_map = {p: float(v) for p, v in zip(products, prices)}
        pandas.DataFrame({"product": products, "price": [self.price_map[p] for p in products]}).to_csv(filepath, index=False)

    def add_up_price(self) -> None:
        def total(lst: list[str]) -> float:
            return float(sum(self.price_map.get(x, 0.0) for x in lst))
        self.pd["basket_total"] = self.pd["items"].apply(lambda element: float(sum(self.price_map.get(x, 0.0) for x in element)))

    # 交易级导出（不使用 explode，不包含逐商品的 price 列）
    def save_transactions_priced(self, filepath: str) -> None:
        cols = ["transaction_id", "items", "basket_size", "basket_total"]
        self.pd[cols].to_csv(filepath, index=False)

    def count_and_show(self) -> None:
        min_count = MIN_COUNT
        pairs, triples = self._count_pairs_triples(min_count)
        print(f"Pairs meeting min_count={min_count}: {len(pairs)}")
        print(f"Triples meeting min_count={min_count}: {len(triples)}")

    def _count_pairs_triples(self, min_count: int):
        pair_counter = Counter()
        triple_counter = Counter()
        for lst in self.pd["items"]:
            unique = sorted(set(lst))
            pair_counter.update(itertools.combinations(unique, 2))
            if len(unique) >= 3:
                triple_counter.update(itertools.combinations(unique, 3))
        self._pair_counts = pair_counter
        self._triple_counts = triple_counter
        total_tx = len(self.pd)
        pairs = [
            {
                "itemset": t,
                "support_count": c,
                "support_fraction": c / total_tx
            }
            for t, c in pair_counter.items()
        ]
        triples = [
            {
                "itemset": t,
                "support_count": c,
                "support_fraction": c / total_tx
            }
            for t, c in triple_counter.items()
        ]
        pairs.sort(key=lambda x: (-x["support_count"], x["itemset"]))
        triples.sort(key=lambda x: (-x["support_count"], x["itemset"]))
        return pairs, triples

    def topk(self) -> None:
        pairs, triples = self._count_pairs_triples(MIN_COUNT)
        top_pairs = pairs[:TOPK]
        top_triples = triples[:TOPK]
        print("Top-k pairs (support_count, support_fraction):")
        for e in top_pairs:
            print(f"{e['itemset']}: {e['support_count']} ({e['support_fraction']:.4f})")
        print("Top-k triples (support_count, support_fraction):")
        for e in top_triples:
            print(f"{e['itemset']}: {e['support_count']} ({e['support_fraction']:.4f})")
        pandas.DataFrame([
            {"i1": a, "i2": b, "support_count": sc, "support_fraction": sf}
            for (a, b), sc, sf in [(e["itemset"], e["support_count"], e["support_fraction"]) for e in top_pairs]
        ]).to_csv("./topk_pairs.csv", index=False)
        pandas.DataFrame([
            {"i1": a, "i2": b, "i3": c, "support_count": sc, "support_fraction": sf}
            for (a, b, c), sc, sf in [(e["itemset"], e["support_count"], e["support_fraction"]) for e in top_triples]
        ]).to_csv("./topk_triples.csv", index=False)

    def association_rules(self) -> None:
        item_counter = Counter()
        for lst in self.pd["items"]:
            item_counter.update(set(lst))
        total_tx = len(self.pd)
        item_support = {i: item_counter[i] / total_tx for i in item_counter}
        if not self._pair_counts:
            self._count_pairs_triples(MIN_COUNT)
        pair_rules = []
        for (a, b), ab_count in self._pair_counts.items():
            ab_support = ab_count / total_tx
            conf_a_b = ab_count / item_counter[a] if item_counter[a] else 0.0
            conf_b_a = ab_count / item_counter[b] if item_counter[b] else 0.0
            lift_a_b = conf_a_b / item_support.get(b, 1e-12) if item_support.get(b, 0.0) > 0 else 0.0
            lift_b_a = conf_b_a / item_support.get(a, 1e-12) if item_support.get(a, 0.0) > 0 else 0.0
            pair_rules.append({
                "antecedent": (a,), "consequent": (b,),
                "support": ab_support, "confidence": conf_a_b, "lift": lift_a_b
            })
            pair_rules.append({
                "antecedent": (b,), "consequent": (a,),
                "support": ab_support, "confidence": conf_b_a, "lift": lift_b_a
            })
        pair_df = pandas.DataFrame(pair_rules)
        pair_df.sort_values(["confidence", "lift"], ascending=[False, False], inplace=True)
        pair_df.to_csv("./association_rules_pairs.csv", index=False)

        triple_rules = []
        if not self._triple_counts:
            self._count_pairs_triples(MIN_COUNT)
        triple_counts = self._triple_counts
        for (a, b, c), abc_count in triple_counts.items():
            abc_support = abc_count / total_tx
            for antecedent, consequent in [((a, b), (c,)), ((a, c), (b,)), ((b, c), (a,))]:
                ant_count = 0
                # Estimate antecedent support via pairs counter when available
                if len(antecedent) == 2:
                    ant_count = self._pair_counts.get(tuple(sorted(antecedent)), 0)
                conf = abc_count / ant_count if ant_count else 0.0
                cons_support = item_support.get(consequent[0], 0.0)
                lift = conf / cons_support if cons_support > 0 else 0.0
                triple_rules.append({
                    "antecedent": antecedent, "consequent": consequent,
                    "support": abc_support, "confidence": conf, "lift": lift
                })
        tri_df = pandas.DataFrame(triple_rules)
        if not tri_df.empty:
            tri_df.sort_values(["confidence", "lift"], ascending=[False, False], inplace=True)
            tri_df.to_csv("./association_rules_triples.csv", index=False)
        print("Association rules saved: association_rules_pairs.csv and association_rules_triples.csv")

    def barchart1(self) -> None:
        c = Counter()
        for lst in self.pd["items"]:
            c.update(lst)
        top = c.most_common(15)
        labels = [k for k, _ in top]
        values = [v for _, v in top]
        plt.figure(figsize=(10, 6))
        plt.bar(labels, values)
        plt.xticks(rotation=60, ha='right')
        plt.ylabel('Frequency')
        plt.title('Top 15 Items by Frequency')
        plt.tight_layout()
        plt.savefig('barchart_top15_items.png')
        plt.close()

    def barchart2(self) -> None:
        pairs, _ = self._count_pairs_triples(MIN_COUNT)
        top = pairs[:TOPK]
        labels = ["+".join(t) for t in [e["itemset"] for e in top]]
        values = [e["support_fraction"] for e in top]
        plt.figure(figsize=(10, 6))
        plt.bar(labels, values)
        plt.xticks(rotation=60, ha='right')
        plt.ylabel('Support Fraction')
        plt.title('Top-k Pairs by Support Fraction')
        plt.tight_layout()
        plt.savefig('barchart_topk_pairs.png')
        plt.close()

    def heatmap(self) -> None:
        c = Counter()
        for lst in self.pd["items"]:
            c.update(lst)
        top_items = [k for k, _ in c.most_common(25)]
        idx = {item: i for i, item in enumerate(top_items)}
        mat = np.zeros((len(top_items), len(top_items)), dtype=int)
        for lst in self.pd["items"]:
            present = sorted(set(x for x in lst if x in idx))
            for a, b in itertools.combinations(present, 2):
                ia, ib = idx[a], idx[b]
                mat[ia, ib] += 1
                mat[ib, ia] += 1
        plt.figure(figsize=(10, 8))
        plt.imshow(mat, cmap='viridis')
        plt.colorbar(label='Co-occurrence Count')
        plt.xticks(ticks=np.arange(len(top_items)), labels=top_items, rotation=90)
        plt.yticks(ticks=np.arange(len(top_items)), labels=top_items)
        plt.title('Co-occurrence Heatmap (Top 25 Items)')
        plt.tight_layout()
        plt.savefig('heatmap_cooccurrence.png')
        plt.close()

    def histogram(self) -> None:
        plt.figure(figsize=(10, 5))
        plt.subplot(1, 2, 1)
        plt.hist(self.pd["basket_size"], bins=20, color='steelblue')
        plt.xlabel('Basket Size')
        plt.ylabel('Count')
        plt.title('Distribution of Basket Size')
        plt.subplot(1, 2, 2)
        if "basket_total" in self.pd.columns:
            plt.hist(self.pd["basket_total"], bins=20, color='orange')
            plt.xlabel('Basket Total')
            plt.ylabel('Count')
            plt.title('Distribution of Basket Total')
        else:
            plt.text(0.5, 0.5, 'basket_total not computed', ha='center')
        plt.tight_layout()
        plt.savefig('histogram_basket_size_total.png')
        plt.close()

    def network_nx(self) -> None:
        pairs, _ = self._count_pairs_triples(MIN_COUNT)
        top = pairs[:TOPK]
        if not top:
            print("No pairs to visualize for NetworkX graph (empty after min_count).")
            return

        items = sorted({x for e in top for x in e["itemset"]})
        G = nx.Graph()
        G.add_nodes_from(items)
        for e in top:
            a, b = e["itemset"]
            w = e["support_fraction"]
            G.add_edge(a, b, weight=w)

        pos = nx.spring_layout(G, seed=42)
        edge_widths = [2.0 + 10.0 * G.edges[u, v]["weight"] for u, v in G.edges()]
        node_sizes = [600 + 400 * G.degree(n) for n in G.nodes()]

        plt.figure(figsize=(10, 8))
        nx.draw_networkx_nodes(G, pos, node_size=node_sizes, node_color="skyblue")
        nx.draw_networkx_edges(G, pos, width=edge_widths, edge_color="steelblue", alpha=0.8)
        nx.draw_networkx_labels(G, pos, font_size=9)
        plt.title("NetworkX: Top Co-occurring Pairs")
        plt.axis("off")
        plt.tight_layout()
        plt.savefig("network_top_pairs_nx.png")
        plt.close()

