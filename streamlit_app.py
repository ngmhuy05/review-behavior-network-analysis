from pathlib import Path

import pandas as pd
import streamlit as st


PROJECT_ROOT = Path(__file__).parent
REPORTS_DIR = PROJECT_ROOT / "outputs" / "reports"
FIGURES_DIR = PROJECT_ROOT / "outputs" / "figures"


st.set_page_config(
    page_title="Review Behavior Network Analysis",
    page_icon="📚",
    layout="wide",
)


@st.cache_data
def read_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path)


@st.cache_data
def load_data() -> dict[str, pd.DataFrame]:
    return {
        "category_distribution": read_csv(REPORTS_DIR / "category_distribution.csv"),
        "rating_distribution": read_csv(REPORTS_DIR / "rating_distribution.csv"),
        "sentiment_summary": read_csv(REPORTS_DIR / "sentiment_summary.csv"),
        "category_metrics": read_csv(REPORTS_DIR / "category_network_metrics.csv"),
        "network_eval": read_csv(REPORTS_DIR / "network_evaluation.csv"),
        "sna_comparison": read_csv(REPORTS_DIR / "sna_comparison.csv"),
        "centrality_corr": read_csv(REPORTS_DIR / "centrality_anomaly_correlation.csv"),
        "top_suspicious_users": read_csv(REPORTS_DIR / "top_suspicious_users.csv"),
        "top_central_users": read_csv(REPORTS_DIR / "top_central_users.csv"),
        "top_suspicious_communities": read_csv(REPORTS_DIR / "top_suspicious_communities.csv"),
        "final_findings": read_csv(REPORTS_DIR / "final_findings.csv"),
    }


def pct(value: float) -> str:
    return f"{value * 100:.2f}%"


def safe_metric(df: pd.DataFrame, key: str, default: str = "-") -> str:
    if "finding" not in df.columns:
        return default
    row = df[df["finding"] == key]
    if row.empty:
        return default
    return str(row.iloc[0]["value"])


def percentile(series: pd.Series) -> pd.Series:
    if series.nunique(dropna=True) <= 1:
        return pd.Series([0.0] * len(series), index=series.index)
    return series.rank(pct=True).fillna(0.0)


def weighted_risk_score(
    users: pd.DataFrame,
    anomaly_weight: float,
    pagerank_weight: float,
    betweenness_weight: float,
    community_weight: float,
) -> pd.DataFrame:
    scored = users.copy()
    total = anomaly_weight + pagerank_weight + betweenness_weight + community_weight
    if total == 0:
        total = 1

    scored["anomaly_pct"] = percentile(scored["anomaly_rate"])
    scored["pagerank_pct"] = percentile(scored["pagerank"])
    scored["betweenness_pct"] = percentile(scored["betweenness"])
    scored["community_anomaly_pct"] = percentile(scored["community_avg_anomaly_rate"])

    scored["risk_score"] = 100 * (
        scored["anomaly_pct"] * anomaly_weight
        + scored["pagerank_pct"] * pagerank_weight
        + scored["betweenness_pct"] * betweenness_weight
        + scored["community_anomaly_pct"] * community_weight
    ) / total

    return scored.sort_values("risk_score", ascending=False)


data = load_data()

st.sidebar.title("Navigation")
page = st.sidebar.radio(
    "Chọn màn hình demo",
    [
        "Tổng quan",
        "Khám phá category",
        "Risk score user",
        "Cộng đồng đáng chú ý",
        "Hình kết quả",
    ],
)

st.sidebar.divider()
st.sidebar.caption(
    "Demo này là lớp trình bày tương tác cho kết quả SNA/NLP. "
    "Nó không phải classifier fake review có ground-truth."
)

st.title("📚 Review Behavior Network Analysis")
st.caption("NLP-assisted Social Network Analysis on Amazon Books Reviews")


if page == "Tổng quan":
    final_findings = data["final_findings"]
    sentiment = data["sentiment_summary"]
    network_size = safe_metric(final_findings, "network_size")
    visualization_size = safe_metric(final_findings, "visualization_size")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Filtered network", network_size)
    col2.metric("Visualization graph", visualization_size)
    col3.metric("Top anomaly category", "History")
    col4.metric("Main method", "Louvain + PageRank")

    st.subheader("Ý tưởng chính")
    st.write(
        """
        App này minh họa quy trình kết hợp NLP và SNA. NLP được dùng để tạo tín hiệu
        bất thường từ sự không nhất quán giữa nội dung review và số sao. Sau đó, SNA
        được dùng để xem các user hoặc community có dấu hiệu bất thường nằm ở đâu
        trong mạng co-review.
        """
    )

    st.subheader("Flow hoạt động")
    st.markdown(
        """
        1. **Data cleaning:** làm sạch dữ liệu review và chọn category.
        2. **NLP sentiment:** tính sentiment score từ nội dung review.
        3. **Anomaly signal:** so sánh sentiment với star rating để tạo `anomaly_rate`.
        4. **Network construction:** xây mạng user-user dựa trên việc cùng review sách.
        5. **SNA:** tính PageRank, Betweenness, Clustering và phát hiện Louvain community.
        6. **Interpretation:** phân tích user/community/category đáng chú ý.
        """
    )

    st.subheader("Anomaly rate theo category")
    chart_df = sentiment.set_index("category_clean")[["anomaly_rate"]]
    st.bar_chart(chart_df)
    st.dataframe(
        sentiment.assign(anomaly_rate=lambda df: df["anomaly_rate"].map(pct)),
        use_container_width=True,
        hide_index=True,
    )


elif page == "Khám phá category":
    metrics = data["category_metrics"].copy()
    sentiment = data["sentiment_summary"].copy()
    merged = metrics.merge(
        sentiment[["category_clean", "reviews", "avg_sentiment"]],
        left_on="category",
        right_on="category_clean",
        how="left",
    )

    category = st.selectbox("Chọn category", merged["category"].tolist())
    row = merged[merged["category"] == category].iloc[0]

    st.subheader(f"Category: {category}")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Reviews", f"{int(row['reviews']):,}")
    col2.metric("Nodes", f"{int(row['nodes']):,}")
    col3.metric("Edges", f"{int(row['edges']):,}")
    col4.metric("Avg anomaly rate", pct(float(row["avg_anomaly_rate"])))

    col5, col6, col7, col8 = st.columns(4)
    col5.metric("Communities", f"{int(row['communities']):,}")
    col6.metric("Modularity", f"{row['modularity']:.4f}")
    col7.metric("Avg clustering", f"{row['avg_clustering']:.4f}")
    col8.metric("Density", f"{row['density']:.5f}")

    if category == "Fiction":
        st.info(
            "Fiction rất lớn nên full graph không phù hợp để visualize trực tiếp. "
            "Trong Gephi nên dùng `fiction_visual_top_pagerank` và `fiction_suspicious_community_33`."
        )
    elif category == "History":
        st.warning(
            "History có anomaly_rate cao nhất. Khi thuyết trình, đây là category tốt nhất để nói về dấu hiệu bất thường."
        )
    else:
        st.success(
            "Science có graph nhỏ và dễ đọc hơn, phù hợp để giải thích cách đọc anomaly graph."
        )

    st.subheader("So sánh toàn bộ category")
    display_cols = [
        "category",
        "nodes",
        "edges",
        "communities",
        "modularity",
        "avg_clustering",
        "avg_anomaly_rate",
    ]
    table = metrics[display_cols].copy()
    table["avg_anomaly_rate"] = table["avg_anomaly_rate"].map(pct)
    st.dataframe(table, use_container_width=True, hide_index=True)


elif page == "Risk score user":
    users_source = st.radio(
        "Chọn nhóm user",
        ["Top suspicious users", "Top central users"],
        horizontal=True,
    )
    users = (
        data["top_suspicious_users"].copy()
        if users_source == "Top suspicious users"
        else data["top_central_users"].copy()
    )

    communities = data["top_suspicious_communities"].rename(
        columns={"avg_anomaly_rate": "community_avg_anomaly_rate"}
    )
    users = users.merge(
        communities[["community", "community_avg_anomaly_rate"]],
        on="community",
        how="left",
    )
    users["community_avg_anomaly_rate"] = users["community_avg_anomaly_rate"].fillna(
        users["anomaly_rate"].mean()
    )

    st.subheader("Tùy chỉnh risk score")
    st.write(
        """
        Risk score là demo heuristic để ưu tiên user cần kiểm tra. Công thức này có thể
        chỉnh trọng số để xem kết quả thay đổi như thế nào.
        """
    )

    c1, c2, c3, c4 = st.columns(4)
    anomaly_weight = c1.slider("Anomaly weight", 0.0, 1.0, 0.50, 0.05)
    pagerank_weight = c2.slider("PageRank weight", 0.0, 1.0, 0.20, 0.05)
    betweenness_weight = c3.slider("Betweenness weight", 0.0, 1.0, 0.20, 0.05)
    community_weight = c4.slider("Community anomaly weight", 0.0, 1.0, 0.10, 0.05)

    selected_category = st.multiselect(
        "Lọc theo category",
        sorted(users["main_category"].dropna().unique()),
        default=sorted(users["main_category"].dropna().unique()),
    )
    min_reviews = st.slider("Số review tối thiểu", 1, int(users["review_count"].max()), 3)

    filtered = users[
        users["main_category"].isin(selected_category)
        & (users["review_count"] >= min_reviews)
    ].copy()
    scored = weighted_risk_score(
        filtered,
        anomaly_weight,
        pagerank_weight,
        betweenness_weight,
        community_weight,
    )

    st.subheader("Top users theo risk score")
    output_cols = [
        "user_id",
        "risk_score",
        "main_category",
        "community",
        "review_count",
        "anomaly_rate",
        "pagerank",
        "betweenness",
        "community_avg_anomaly_rate",
    ]
    display = scored[output_cols].head(25).copy()
    display["risk_score"] = display["risk_score"].map(lambda x: f"{x:.1f}")
    display["anomaly_rate"] = display["anomaly_rate"].map(pct)
    display["community_avg_anomaly_rate"] = display["community_avg_anomaly_rate"].map(pct)
    st.dataframe(display, use_container_width=True, hide_index=True)

    if not scored.empty:
        selected_user = st.selectbox("Chọn user để xem chi tiết", scored["user_id"].head(100))
        user_row = scored[scored["user_id"] == selected_user].iloc[0]
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Risk score", f"{user_row['risk_score']:.1f}")
        col2.metric("Anomaly rate", pct(user_row["anomaly_rate"]))
        col3.metric("PageRank", f"{user_row['pagerank']:.6f}")
        col4.metric("Betweenness", f"{user_row['betweenness']:.6f}")

        st.write(
            """
            Cách đọc: user có risk score cao không đồng nghĩa chắc chắn là fake reviewer.
            Nó chỉ là user nên được ưu tiên kiểm tra vì đồng thời có tín hiệu anomaly và vai trò mạng đáng chú ý.
            """
        )


elif page == "Cộng đồng đáng chú ý":
    communities = data["top_suspicious_communities"].copy()
    min_size = st.slider("Lọc community có size tối thiểu", 1, int(communities["size"].max()), 10)
    min_anomaly = st.slider("Lọc avg_anomaly_rate tối thiểu", 0.0, 0.5, 0.15, 0.01)

    filtered = communities[
        (communities["size"] >= min_size)
        & (communities["avg_anomaly_rate"] >= min_anomaly)
    ].copy()

    st.subheader("Suspicious communities")
    table = filtered.copy()
    table["avg_anomaly_rate"] = table["avg_anomaly_rate"].map(pct)
    table["avg_clustering"] = table["avg_clustering"].map(lambda x: f"{x:.4f}")
    table["avg_pagerank"] = table["avg_pagerank"].map(lambda x: f"{x:.6f}")
    st.dataframe(table, use_container_width=True, hide_index=True)

    st.write(
        """
        Một community đáng chú ý khi có kích thước đủ lớn, avg_anomaly_rate cao và có nhiều user
        với anomaly_count lớn. Khi đưa vào báo cáo, nên tránh kết luận quá mạnh với community quá nhỏ
        vì tỷ lệ có thể bị phóng đại.
        """
    )


elif page == "Hình kết quả":
    st.subheader("Các hình output chính")
    figures = [
        ("EDA overview", FIGURES_DIR / "01_eda" / "eda_overview.png"),
        ("Sentiment and anomaly overview", FIGURES_DIR / "02_sentiment" / "sentiment_anomaly_overview.png"),
        ("Filtered user network", FIGURES_DIR / "03_network" / "filtered_user_network.png"),
        ("Community-level graph", FIGURES_DIR / "04_communities" / "community_graph.png"),
        ("Final SNA findings", FIGURES_DIR / "05_final" / "final_sna_findings.png"),
    ]

    selected = st.selectbox("Chọn hình", [name for name, _ in figures])
    fig_path = dict(figures)[selected]

    if fig_path.exists():
        st.image(str(fig_path), caption=selected, use_container_width=True)
    else:
        st.error(f"Không tìm thấy file: {fig_path}")

    uploaded = st.file_uploader(
        "Upload thêm ảnh Gephi để thuyết trình thử trong app",
        type=["png", "jpg", "jpeg"],
    )
    if uploaded:
        st.image(uploaded, caption="Uploaded Gephi figure", use_container_width=True)
