# 🌐 AI-Powered Network Health Monitor

A Python-based network health monitoring pipeline that combines **core networking diagnostics**, **ML-driven anomaly detection**, and an **AI-augmented senior engineer review** — all in three simple scripts.

---

## 📂 Project Structure

```
ai-network-monitor/
├── 1_ping_collector.py         # Cross-platform ping collector → network_log.csv
├── 2_analyze_anomalies.py      # IsolationForest anomaly detection → chart + summary
├── 3_senior_engineer_review.py # Groq LLaMA 3.3 70B review → senior_engineer_review.txt
├── requirements.txt
└── README.md
```

### Generated Output Files

| File | Description |
|------|-------------|
| `network_log.csv` | Raw ping data (timestamp, target, latency, status) |
| `network_health_chart.png` | Per-target latency chart with anomalies highlighted in red |
| `anomaly_summary.csv` | Per-target summary (avg/max latency, anomaly count, packet loss %) |
| `senior_engineer_review.txt` | AI-generated senior engineer review |

---

## 🚀 Setup & Installation

### 1. Prerequisites

- **Python 3.10+** (with `pip`)
- A working internet connection (for pinging and the Groq API)

### 2. Install Dependencies

```bash
cd ai-network-monitor
pip install -r requirements.txt
```

### 3. Get a Free Groq API Key

1. Go to [https://console.groq.com](https://console.groq.com)
2. Sign up for a free account
3. Navigate to **API Keys** and create a new key
4. Copy the key

### 4. Set the Environment Variable

**Windows (PowerShell):**
```powershell
$env:GROQ_API_KEY = "your-groq-api-key-here"
```

**Linux / macOS:**
```bash
export GROQ_API_KEY="your-groq-api-key-here"
```

---

## ▶️ Running the Pipeline

Run the three scripts **in order**:

```bash
# Step 1: Collect ping data (runs for 5 minutes)
python 1_ping_collector.py

# Step 2: Analyse anomalies & generate chart
python 2_analyze_anomalies.py

# Step 3: Get AI-powered senior engineer review
python 3_senior_engineer_review.py
```

### What Each Script Does

1. **`1_ping_collector.py`** — Auto-detects your default gateway, pings it along with `8.8.8.8`, `1.1.1.1`, and `google.com` every 5 seconds for 5 minutes. Logs all results to `network_log.csv` with live console output.

2. **`2_analyze_anomalies.py`** — Loads the CSV, runs scikit-learn's IsolationForest (contamination=0.15) per target to flag latency anomalies, plots a latency-over-time chart (`network_health_chart.png`), and outputs a summary CSV (`anomaly_summary.csv`).

3. **`3_senior_engineer_review.py`** — Sends the anomaly summary to Groq's LLaMA 3.3 70B model, which responds as a senior network engineer giving a practical, numbers-driven review with prioritised action items. Saves to `senior_engineer_review.txt`.

---

## 🛠️ Configuration

You can customise the following directly in the scripts:

| Setting | File | Default |
|---------|------|---------|
| Ping interval | `1_ping_collector.py` | 5 seconds |
| Collection duration | `1_ping_collector.py` | 5 minutes |
| Extra targets | `1_ping_collector.py` | `8.8.8.8`, `1.1.1.1`, `google.com` |
| IsolationForest contamination | `2_analyze_anomalies.py` | 0.15 |
| LLM model | `3_senior_engineer_review.py` | `llama-3.3-70b-versatile` |

---

## 🐛 Troubleshooting

| Issue | Fix |
|-------|-----|
| `GROQ_API_KEY not set` | Set the environment variable (see Step 4 above) |
| `network_log.csv not found` | Run `1_ping_collector.py` first |
| `anomaly_summary.csv not found` | Run `2_analyze_anomalies.py` first |
| Gateway not detected | The script will skip the gateway and still ping other targets |
| Ping timeouts | Logged as `DOWN` with no latency — this is expected behaviour |

---

## 📝 LinkedIn Post Draft

> **Built an AI-Powered Network Health Monitor 🌐🤖**
>
> Just shipped a Python project that combines three in-demand skills into one pipeline:
>
> 🔧 **Core Networking** — Cross-platform ping collection with auto-detected gateway, packet loss tracking, and structured logging
>
> 📊 **ML Anomaly Detection** — scikit-learn's IsolationForest flags latency spikes that manual thresholds would miss
>
> 🧠 **AI-Augmented Review** — Groq's LLaMA 3.3 70B acts as a senior network engineer, referencing actual metrics to deliver prioritised action items
>
> The pipeline runs in three scripts: collect → analyse → review. No cloud infra needed — it runs entirely on your laptop.
>
> If you're a network engineer looking to level up with Python automation and AI tooling, this is a great weekend project. Link in comments 👇
>
> #Networking #Python #MachineLearning #AI #NetworkEngineer #Automation

---

## 📄 License

This project is provided as-is for educational and portfolio purposes.
