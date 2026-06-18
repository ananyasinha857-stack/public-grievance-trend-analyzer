# 🏙️ Mumbai Public Grievance Trend Analyzer

An interactive data analytics dashboard analyzing civic complaint patterns across Mumbai's 23 BMC wards (2022–2024). Built as a portfolio project connecting data analytics with urban governance insights.

> **Context:** This project extends the analytical thinking behind [Civic Pulse](https://github.com/), a full-stack AI-powered grievance management platform I built and pitched at HackGenX 26' as team lead. Where Civic Pulse is the product — this is the data analysis layer.

---

## 📊 What it analyzes

- **Volume trends** — monthly complaint patterns, monsoon spikes, YoY growth
- **Category breakdown** — which complaint types dominate (Roads, Water, Garbage, etc.)
- **Resolution performance** — avg days to resolve per category, status distribution
- **Ward-level heatmap** — which wards generate the most complaints by category
- **Channel analysis** — how citizens prefer to file complaints (App, WhatsApp, Portal)
- **PM insight section** — written observations from the data, not just charts

---

## 💡 Key findings

- **Roads & Potholes** account for ~22% of all complaints and have among the lowest resolution rates — pointing to structural resource constraints at ward level
- **Encroachment and Building Complaints** take 45–60 days on average to resolve, 10x slower than Tree / Garbage complaints
- **Monsoon months (June–September)** generate significantly higher complaint volumes, especially in Drainage & Flooding — predictable but consistently under-prepared
- **Mobile App** is the dominant filing channel at ~35%, suggesting digital-first citizens — but Ward Office remains relevant at ~12% for offline-access populations
- **15% of complaints are repeat filings** — indicating unresolved issues being re-submitted, a key signal for SLA failure

---

## 🛠️ Tech stack

| Layer | Tools |
|---|---|
| Data generation | Python, NumPy, Pandas |
| Analysis | Pandas, NumPy |
| Visualization | Plotly, Streamlit |
| Dashboard | Streamlit (interactive filters) |

---

## 🚀 How to run

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/grievance-analyzer.git
cd grievance-analyzer

# 2. Install dependencies
pip install -r requirements.txt

# 3. Generate the dataset
python data/generate_data.py

# 4. Launch the dashboard
streamlit run dashboard.py
```

The dashboard opens at `http://localhost:8501` in your browser.

---

## 📁 Project structure

```
grievance_analyzer/
├── dashboard.py          # Streamlit dashboard (main file)
├── data/
│   ├── generate_data.py  # Dataset generator
│   └── grievances.csv    # Generated dataset (3,000 records)
├── requirements.txt
└── README.md
```

---

## 📌 Data note

The dataset is synthetically generated based on publicly documented BMC complaint category distributions and resolution time benchmarks. Real Mumbai grievance data is available at [data.gov.in](https://data.gov.in) and can be substituted directly into `data/grievances.csv` with the same column schema.

---

## 👩‍💻 Author

**Ananya Sinha** — IT student at Terna Engineering College, University of Mumbai.  
Interests: data analytics, product management, civic tech.  
[LinkedIn](https://linkedin.com/in/ananya-sinha-19138934a)