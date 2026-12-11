from itertools import combinations
import pandas as pd


def generate_association_rules(
    frequent_itemsets, min_confidence=0.5, min_lift=1.0, min_support=0.01
):
    print("\n========== ASSOCIATION RULES ==========")
    print(f"Min Confidence: {min_confidence} | Min Lift: {min_lift}")

    df = frequent_itemsets.copy()

    def to_frozenset(val):
        if isinstance(val, (set, frozenset)):
            return frozenset(str(x).strip() for x in val)

        return frozenset(item.strip() for item in str(val).split(",") if item.strip())

    df["items_fs"] = df["itemsets"].apply(to_frozenset)

    support_map = dict(zip(df["items_fs"], df["support"]))

    rules_list = []

    multi_itemsets = df[df["items_fs"].apply(len) >= 2]["items_fs"]

    for itemset in multi_itemsets:
        sup_itemset = support_map.get(itemset)

        if sup_itemset is None:
            continue

        for r in range(1, len(itemset)):
            for ant_tuple in combinations(sorted(itemset), r):

                antecedent = frozenset(ant_tuple)
                consequent = itemset - antecedent

                sup_ant = support_map.get(antecedent)
                sup_cons = support_map.get(consequent)

                if sup_ant is None or sup_cons is None:
                    continue

                confidence = sup_itemset / sup_ant
                lift = confidence / sup_cons

                if (
                    sup_itemset >= min_support
                    and confidence >= min_confidence
                    and lift >= min_lift
                ):
                    rules_list.append(
                        {
                            "antecedents": antecedent,
                            "consequents": consequent,
                            "support": sup_itemset,
                            "confidence": confidence,
                            "lift": lift,
                        }
                    )

    rules_df = pd.DataFrame(
        rules_list,
        columns=[
            "antecedents",
            "consequents",
            "support",
            "confidence",
            "lift",
        ],
    )

    if not rules_df.empty:
        rules_df = rules_df.sort_values(
            by=["lift", "confidence", "support"],
            ascending=[False, False, False],
        ).reset_index(drop=True)

    print("Total Filtered Rules:", len(rules_df))

    return rules_df


def _format_item(code, product_names=None):
    code = str(code).strip()

    if product_names:
        name = product_names.get(code, "")

        if name:
            return f"{code} ({name})"

    return code


def recommend_products(cart_items, rules_df, top_n=5, product_names=None):

    cart_set = {str(item).strip() for item in cart_items if str(item).strip()}

    if not cart_set or rules_df.empty:
        return []

    # Normalize product name dictionary keys
    normalized_names = {}

    if product_names:
        normalized_names = {
            str(code).strip(): name for code, name in product_names.items()
        }

    scores = {}

    for _, rule in rules_df.iterrows():

        antecedent = {str(item).strip() for item in rule["antecedents"]}

        consequent = {str(item).strip() for item in rule["consequents"]}

        # Check whether the cart contains all antecedent products
        if antecedent.issubset(cart_set):

            for item in consequent:

                if item not in cart_set:

                    rule_score = float(rule["confidence"]) * float(rule["lift"])

                    if item not in scores or rule_score > scores[item]["score"]:

                        ant_formatted = ", ".join(
                            _format_item(x, normalized_names)
                            for x in sorted(antecedent)
                        )

                        cons_formatted = ", ".join(
                            _format_item(x, normalized_names)
                            for x in sorted(consequent)
                        )

                        rec_entry = {
                            "product_code": item,
                            "product_name": normalized_names.get(item, ""),
                            "score": round(rule_score, 4),
                            "confidence": round(float(rule["confidence"]), 4),
                            "lift": round(float(rule["lift"]), 4),
                            "support": round(float(rule["support"]), 6),
                            "matched_rule": (
                                f"[{ant_formatted}] -> [{cons_formatted}]"
                            ),
                        }

                        scores[item] = rec_entry

    ranked = sorted(
        scores.values(),
        key=lambda x: (-x["score"], -x["confidence"]),
    )

    return ranked[:top_n]
