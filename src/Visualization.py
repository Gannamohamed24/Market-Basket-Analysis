from pathlib import Path
import matplotlib.pyplot as plt


def _ensure_dir(output_dir):
    path = Path(output_dir)
    path.mkdir(parents=True, exist_ok=True)
    return path


def _format_items(items, product_names=None, include_name=True):
    formatted = []
    for item in sorted(items):
        code = str(item).strip()
        if include_name and product_names and product_names.get(code):
            formatted.append(f"{code} ({product_names[code][:18]})")
        else:
            formatted.append(code)
    return ", ".join(formatted)


def plot_top_association_rules(
    rules_df,
    output_dir="output/charts",
    top_n=10,
    product_names=None,
    filename="top_association_rules.png",
):
    if rules_df is None or rules_df.empty:
        print("No association rules to plot.")
        return None

    charts_dir = _ensure_dir(output_dir)

    top_rules = (
        rules_df.sort_values(
            by=["confidence", "lift", "support"], ascending=[False, False, False]
        )
        .head(top_n)
        .copy()
    )

    labels = [
        f"{_format_items(row['antecedents'], product_names)} -> {_format_items(row['consequents'], product_names)}"
        for _, row in top_rules.iterrows()
    ]
    confidences = top_rules["confidence"].astype(float).tolist()

    labels = labels[::-1]
    confidences = confidences[::-1]

    plt.figure(figsize=(14, max(5, len(labels) * 0.65)))
    plt.yticks(fontsize=9)
    bars = plt.barh(labels, confidences, color="#6A3EA1")

    plt.xlabel("Confidence")
    plt.ylabel("Association Rule")
    plt.title(f"Top {len(top_rules)} Association Rules by Confidence")
    plt.xlim(0, 1.08)
    plt.grid(axis="x", linestyle="--", alpha=0.4)

    for bar, val in zip(bars, confidences):
        plt.text(
            val + 0.015,
            bar.get_y() + bar.get_height() / 2,
            f"{val:.2f}",
            va="center",
            fontsize=9,
        )

    plt.tight_layout()
    save_path = charts_dir / filename
    plt.savefig(save_path, dpi=300, bbox_inches="tight")
    plt.close()

    print(f"Saved Top Association Rules chart to: {save_path}")
    return save_path


def plot_support_vs_confidence(
    rules_df,
    output_dir="output/charts",
    filename="support_vs_confidence.png",
):
    if rules_df is None or rules_df.empty:
        print("No association rules to plot for Support vs Confidence.")
        return None

    charts_dir = _ensure_dir(output_dir)

    supports = rules_df["support"].astype(float)
    confidences = rules_df["confidence"].astype(float)
    lifts = rules_df["lift"].astype(float) if "lift" in rules_df.columns else None

    plt.figure(figsize=(10, 6))

    if lifts is not None:
        scatter = plt.scatter(
            supports,
            confidences,
            c=lifts,
            cmap="viridis",
            alpha=0.75,
            edgecolors="black",
            linewidths=0.4,
        )
        cbar = plt.colorbar(scatter)
        cbar.set_label("Lift")
    else:
        plt.scatter(
            supports,
            confidences,
            alpha=0.75,
            edgecolors="black",
            linewidths=0.4,
        )

    plt.xlabel("Support")
    plt.ylabel("Confidence")
    plt.title("Association Rules: Support vs Confidence")
    plt.grid(True, linestyle="--", alpha=0.4)
    plt.tight_layout()

    save_path = charts_dir / filename
    plt.savefig(save_path, dpi=300, bbox_inches="tight")
    plt.close()

    print(f"Saved Support vs Confidence chart to: {save_path}")
    return save_path


def plot_lift_distribution(
    rules_df,
    output_dir="output/charts",
    bins=25,
    filename="lift_distribution.png",
):
    if rules_df is None or rules_df.empty:
        print("No lift values available to plot distribution.")
        return None

    if "lift" not in rules_df.columns:
        print("No lift column found in association rules.")
        return None

    charts_dir = _ensure_dir(output_dir)
    lifts = rules_df["lift"].astype(float).dropna()

    if lifts.empty:
        print("Lift column is empty after dropping NaN values.")
        return None

    plt.figure(figsize=(10, 6))
    plt.hist(
        lifts,
        bins=bins,
        color="#2E8B57",
        edgecolor="black",
        alpha=0.8,
    )

    plt.xlabel("Lift")
    plt.ylabel("Number of Rules (Frequency)")
    plt.title("Distribution of Association Rules by Lift")
    plt.grid(axis="y", linestyle="--", alpha=0.4)
    plt.tight_layout()

    save_path = charts_dir / filename
    plt.savefig(save_path, dpi=300, bbox_inches="tight")
    plt.close()

    print(f"Saved Lift Distribution chart to: {save_path}")
    return save_path


def plot_product_recommendations(
    recommendations,
    output_dir="output/charts",
    cart_items=None,
    product_names=None,
    filename="product_recommendations.png",
):
    if not recommendations:
        print("No product recommendations to plot.")
        return None

    charts_dir = _ensure_dir(output_dir)

    labels = []
    scores = []

    for rec in recommendations:
        code = str(rec.get("product_code", "")).strip()
        name = str(rec.get("product_name", "")).strip()
        if not name and product_names:
            name = str(product_names.get(code, "")).strip()

        if name:
            labels.append(f"{code} ({name[:18]})")
        else:
            labels.append(code)

        scores.append(float(rec.get("score", 0.0)))

    labels = labels[::-1]
    scores = scores[::-1]

    max_score = max(scores) if scores else 1.0
    x_limit = max(max_score * 1.15, 0.1)

    plt.figure(figsize=(13, max(4.5, len(labels) * 0.65)))
    plt.yticks(fontsize=9)
    bars = plt.barh(labels, scores, color="#D97706")

    plt.xlabel("Recommendation Score")
    plt.ylabel("Recommended Product")
    if cart_items:
        formatted_cart = _format_items(cart_items, product_names=product_names)
        plt.title(f"Top Product Recommendations for Cart: {formatted_cart[:45]}")
    else:
        plt.title("Top Product Recommendations")

    plt.xlim(0, x_limit)
    plt.grid(axis="x", linestyle="--", alpha=0.4)

    for bar, val in zip(bars, scores):
        plt.text(
            val + (x_limit * 0.015),
            bar.get_y() + bar.get_height() / 2,
            f"{val:.3f}",
            va="center",
            fontsize=9,
        )

    plt.tight_layout()
    save_path = charts_dir / filename
    plt.savefig(save_path, dpi=300, bbox_inches="tight")
    plt.close()

    print(f"Saved Product Recommendations chart to: {save_path}")
    return save_path
