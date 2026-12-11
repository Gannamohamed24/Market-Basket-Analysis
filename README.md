# 🛒 Market Basket Analysis & Product Recommendation System

An end-to-end Python project that analyzes retail transactions, discovers frequently purchased product combinations using the **Apriori algorithm**, generates association rules, and provides product recommendations through an interactive **Streamlit dashboard**.

The project transforms raw transactional data into meaningful purchasing patterns that can support cross-selling, product bundling, and retail decision-making.

---

## 📌 Project Overview

Market Basket Analysis is a data mining technique used to identify relationships between products purchased together in the same transaction.

This project applies association rule mining to the Online Retail dataset to answer questions such as:

- Which products are frequently purchased together?
- What products are likely to be purchased when a customer buys a specific item?
- How strong are the relationships between different products?
- Which additional products can be recommended based on a customer's shopping basket?

The project implements a complete analytical pipeline, starting from raw data preparation and ending with an interactive recommendation application.

---

## 🎯 Business Objectives

The main objectives are to:

- Understand customer purchasing patterns.
- Identify frequently purchased product combinations.
- Discover meaningful associations between products.
- Generate product recommendations based on existing shopping baskets.
- Provide visual insights into association rules and recommendation results.

**Potential Business Applications:**

- Cross-selling strategies.
- Product bundling and promotional offers.
- Related-product recommendations.
- Product placement optimization.
- Supporting data-driven retail decisions.

---

## ✨ Key Features

### 1. Data Loading & Exploration
- Load retail transaction data from Excel.
- Explore dataset dimensions, columns, and data types.
- Identify missing values and duplicate records.
- Inspect cancelled transactions and invalid purchase records.
- Analyze product codes and descriptions.

### 2. Data Cleaning & Preprocessing
- Remove duplicate records.
- Exclude cancelled invoices.
- Remove non-positive quantities.
- Remove non-positive unit prices.
- Handle missing product descriptions.
- Filter non-product transaction records.
- Standardize product codes.

### 3. Transaction Preparation
- Group products by invoice number.
- Represent each invoice as a shopping basket.
- Remove duplicate products within the same transaction.
- Transform transactions into a binary basket matrix using `TransactionEncoder`.
- Use sparse encoding to reduce memory consumption.

### 4. Frequent Itemset Mining
- Apply the Apriori algorithm using MLxtend.
- Identify frequently purchased individual products and product combinations.
- Configure the minimum support threshold.
- Calculate itemset lengths and rank the results.

### 5. Association Rule Mining
Generate association rules from frequent itemsets using:

- Support
- Confidence
- Lift

Rules are filtered using configurable minimum thresholds and ranked by association strength.

### 6. Product Recommendation Engine
- Accept a custom shopping basket.
- Identify matching association rules.
- Recommend products not already included in the basket.
- Rank recommendations using a confidence-based scoring approach.
- Display product codes, names, metrics, and matched rules.

### 7. Data Visualization
Generate visualizations to explore:

- Top association rules by confidence.
- Support versus confidence relationships.
- Distribution of lift values.
- Product recommendation scores.

### 8. Interactive Streamlit Dashboard

The application provides seven main pages:

| Page | Description |
|---|---|
| Overview | Main project KPIs and summary insights |
| Data Overview | Dataset and transaction information |
| Frequent Itemsets | Explore frequently purchased product combinations |
| Association Rules | Inspect generated rules and their metrics |
| Analytics | Explore analytical charts and visual patterns |
| Recommendations | View product recommendations |
| Custom Basket | Build a shopping basket and receive recommendations |

---

## 📊 Association Rule Metrics

The project uses three fundamental metrics to evaluate product associations.

| Metric | Definition | Interpretation |
|---|---|---|
| Support | Frequency of an itemset across all transactions | Measures how often products appear together |
| Confidence | Support of X ∪ Y divided by Support of X | Measures how frequently Y appears when X is present |
| Lift | Confidence divided by Support of Y | Measures the strength of an association compared with random co-occurrence |

For an association rule:

`A → B`

- **Support:** How frequently A and B occur together.
- **Confidence:** How often B appears in transactions containing A.
- **Lift:** How much more likely B is to appear when A is present compared with its overall occurrence.

A lift greater than 1 indicates a positive association.

> Association rules identify patterns in historical transactions. They do not establish causation or guarantee future purchases.

---

## 🛠️ Technologies & Libraries

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Pandas | Data manipulation and preprocessing |
| MLxtend | Transaction encoding and Apriori algorithm |
| Matplotlib | Data visualization |
| Streamlit | Interactive web application |
| Plotly | Interactive charts and visualizations |
| OpenPyXL | Reading Excel datasets |
| Git & GitHub | Version control and project hosting |

---

## 🔄 Project Workflow

The project follows an end-to-end analytical workflow:

```text
              Raw Excel Dataset
                      |
                      v
             Data Loading & EDA
                      |
                      v
             Data Cleaning
                      |
                      v
              Product Filtering
                      |
                      v
            Transaction Creation
                      |
                      v
             Transaction Encoding
                      |
                      v
             Apriori Algorithm
                      |
                      v
             Frequent Itemsets
                      |
                      v
          Association Rule Generation
                      |
                      v
          Support / Confidence / Lift
                      |
                      v
           Product Recommendation
                      |
                      v
             Data Visualization
                      |
                      v
           Interactive Streamlit GUI
```

---

## 📁 Project Structure

```text
Market-Basket-Analysis/
│
├── data/
│   └── Online Retail.xlsx
│
├── src/
│   ├── __init__.py
│   ├── main.py
│   ├── data_preparation.py
│   ├── data_cleaning.py
│   ├── transactions.py
│   ├── frequent_itemsets.py
│   ├── recommendation.py
│   ├── Visualization.py
│   └── gui.py
│
├── output/
│   ├── charts/
│   │   ├── top_association_rules.png
│   │   ├── support_vs_confidence.png
│   │   ├── lift_distribution.png
│   │   └── product_recommendations.png
│   │
│   ├── product_names.csv
│   ├── analysis_summary.csv
│   ├── frequent_itemsets.csv
│   └── association_rules.csv
│
├── .gitignore
├── README.md
└── requirements.txt
```

**Note:** The large encoded transaction matrix is generated locally and excluded from version control to avoid uploading a very large file.

