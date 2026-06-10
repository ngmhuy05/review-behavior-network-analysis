const categories = {
  Fiction: {
    nodes: "9,038",
    edges: "67,029",
    communities: "139",
    anomaly: "14.74%",
    summary:
      "Fiction là category lớn nhất, graph dày và khó đọc nếu vẽ toàn bộ. Vì vậy phần trực quan hóa dùng top PageRank và suspicious community để giữ insight mà vẫn dễ nhìn.",
  },
  History: {
    nodes: "1,334",
    edges: "6,175",
    communities: "92",
    anomaly: "24.11%",
    summary:
      "History có anomaly_rate cao nhất. Các node bất thường xuất hiện ở nhiều vùng mạng, cho thấy hành vi không nhất quán không chỉ nằm trong một cụm nhỏ.",
  },
  Science: {
    nodes: "305",
    edges: "1,444",
    communities: "29",
    anomaly: "10.73%",
    summary:
      "Science có quy mô nhỏ nhất và cấu trúc dễ đọc hơn. Anomaly chủ yếu xuất hiện rải rác, ít lan rộng trên toàn mạng.",
  },
};

const title = document.querySelector("#category-title");
const summary = document.querySelector("#category-summary");
const catNodes = document.querySelector("#cat-nodes");
const catEdges = document.querySelector("#cat-edges");
const catCommunities = document.querySelector("#cat-communities");
const catAnomaly = document.querySelector("#cat-anomaly");

document.querySelectorAll(".tab").forEach((tab) => {
  tab.addEventListener("click", () => {
    const category = tab.dataset.category;
    const data = categories[category];

    document.querySelectorAll(".tab").forEach((item) => item.classList.remove("active"));
    tab.classList.add("active");

    title.textContent = category;
    summary.textContent = data.summary;
    catNodes.textContent = data.nodes;
    catEdges.textContent = data.edges;
    catCommunities.textContent = data.communities;
    catAnomaly.textContent = data.anomaly;
  });
});

const sliders = {
  anomaly: document.querySelector("#anomaly"),
  pagerank: document.querySelector("#pagerank"),
  betweenness: document.querySelector("#betweenness"),
  community: document.querySelector("#community"),
};

const values = {
  anomaly: document.querySelector("#anomaly-value"),
  pagerank: document.querySelector("#pagerank-value"),
  betweenness: document.querySelector("#betweenness-value"),
  community: document.querySelector("#community-value"),
};

const score = document.querySelector("#risk-score");
const label = document.querySelector("#risk-label");

function updateRiskScore() {
  const anomaly = Number(sliders.anomaly.value);
  const pagerank = Number(sliders.pagerank.value);
  const betweenness = Number(sliders.betweenness.value);
  const community = Number(sliders.community.value);

  values.anomaly.textContent = anomaly;
  values.pagerank.textContent = pagerank;
  values.betweenness.textContent = betweenness;
  values.community.textContent = community;

  const risk = anomaly * 0.5 + pagerank * 0.2 + betweenness * 0.2 + community * 0.1;
  score.textContent = risk.toFixed(1);

  if (risk >= 70) {
    label.textContent = "High priority: nên kiểm tra user, community và review mẫu.";
  } else if (risk >= 40) {
    label.textContent = "Medium priority: nên xem thêm community và review mẫu.";
  } else {
    label.textContent = "Low priority: chưa phải nhóm cần ưu tiên kiểm tra.";
  }
}

Object.values(sliders).forEach((slider) => {
  slider.addEventListener("input", updateRiskScore);
});

updateRiskScore();
