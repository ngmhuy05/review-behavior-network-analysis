# Amazon Books Review Network Analysis

This project combines NLP-assisted sentiment analysis with Social Network Analysis (SNA) to identify users and communities with unusual review behavior in the Amazon Books review dataset.

## Main Idea

The project is primarily an SNA project. NLP is used as a supporting signal:

1. Use review text to compute sentiment score.
2. Compare sentiment score with star rating.
3. Mark sentiment-rating inconsistency as an anomalous review signal.
4. Build a weighted user-user co-review network.
5. Analyze central users, suspicious communities, and community structure.

## Notebook Pipeline

Run the notebooks in this order:

1. `notebooks/01_data_preprocessing.ipynb`
2. `notebooks/02_exploratory_data_analysis.ipynb`
3. `notebooks/03_nlp_sentiment_anomaly_scoring.ipynb`
4. `notebooks/04_network_construction.ipynb`
5. `notebooks/05_sna_analysis_and_evaluation.ipynb`
6. `notebooks/06_visualization_and_final_findings.ipynb`
7. `notebooks/07_category_network_analysis.ipynb`

## Outputs

- `data/processed/`: cleaned reviews, sentiment labels, anomaly labels, and user-level attributes.
- `data/network/`: graph nodes, graph edges, SNA metrics, and community statistics.
- `outputs/figures/`: EDA, sentiment, network, community, and final result figures.
- `outputs/reports/`: summary tables for report and slides.
- `outputs/gephi/`: Gephi-ready node and edge CSV files.
- `outputs/gephi/category/`: category-level Gephi files for Fiction, History, and Science.

Large raw and processed data files are intentionally excluded from GitHub through `.gitignore`. The repository keeps notebooks, reports, figures, and Gephi-ready exports so the analysis flow and final results remain reviewable without pushing multi-GB datasets.

## Graph Strategy

The project uses multiple graph levels:

- Full graph: for construction statistics only.
- Filtered graph: for main SNA analysis, using `edge_weight >= 2`.
- Visualization graph: top PageRank users and largest component, designed to be readable in reports.
- Community graph: compact graph where each node represents one Louvain community.

This avoids plotting an unreadable full graph while preserving meaningful network analysis.

## Final Graphs for Report and Presentation

Recommended graph set:

1. Overall filtered user-user network from notebook 06.
2. Overall community-level network from notebook 06.
3. Science community graph in Gephi, colored by Louvain community.
4. Science anomaly graph in Gephi, colored by `anomaly_rate`.
5. History community graph in Gephi, colored by Louvain community.
6. History anomaly graph in Gephi, colored by `anomaly_rate`.
7. Fiction overview graph in Gephi, using the top-PageRank visualization export.
8. Fiction suspicious community graph in Gephi, using the high-anomaly community export.

Fiction is much larger than the other categories, so the full Fiction graph should be used for metrics, not as the main visualization. Notebook 07 creates two smaller Fiction exports:

- `outputs/gephi/category/fiction_visual_top_pagerank_nodes.csv`
- `outputs/gephi/category/fiction_visual_top_pagerank_edges.csv`
- `outputs/gephi/category/fiction_suspicious_community_33_nodes.csv`
- `outputs/gephi/category/fiction_suspicious_community_33_edges.csv`

The exact suspicious community id can change if upstream filters or data change. Check `outputs/reports/fiction_visualization_exports.csv` after rerunning notebook 07.

In Gephi, use:

- Node size: `pagerank`.
- Community view color: `community`.
- Anomaly view color: `anomaly_rate`.
- Edge thickness: `Weight`.

Suggested anomaly color scale:

- Low: `#F7F7F7`
- Medium: `#FEE08B`
- High: `#D7191C`

## Web Demo

The project includes a lightweight static dashboard in `web/`.

Open directly:

```text
web/index.html
```

Or serve locally:

```bash
python -m http.server 8000
```

Then open:

```text
http://localhost:8000/web/
```

The web demo summarizes the project flow, category-level SNA metrics, result figures, and a heuristic risk-score simulator. The simulator is for presentation only; it is not a ground-truth fake-review classifier.
