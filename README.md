# AI-Powered Network Health Monitor

A lightweight network monitoring tool that collects live latency data, uses
machine learning to detect anomalies, and generates an AI-written engineering
review of the results — built to demonstrate core networking fundamentals
alongside automation and applied AI, the combination most entry-level
network engineering roles are now screening for.

![Network Health Chart](network_health_chart.png)

---

## What this project does

1. **Collects real network data** — pings the default gateway, public DNS
   resolvers (Google, Cloudflare), and a live host at regular intervals,
   logging latency and packet loss.
2. **Detects anomalies with ML** — runs an Isolation Forest model
   (scikit-learn) on the latency data to automatically flag abnormal spikes
   per target, rather than relying on fixed thresholds.
3. **Visualizes results** — plots latency over time per target with
   anomalies highlighted.
4. **Generates an AI engineering review** — sends the summarized findings to
   an LLM (Llama 3.3 70B via Groq) prompted to respond like a senior network
   engineer doing a technical review: referencing the actual data, flagging
   real risks, and giving prioritized action items.

---

## Why I built this

Network engineering job postings increasingly list a mix of networking
fundamentals, scripting/automation, and AI-augmented diagnostics as core
requirements — not just routing and switching. This project was a way to
apply that full stack end-to-end on real data rather than a simulated lab
exercise.

---

## Skills demonstrated

| Area | Applied here |
|---|---|
| Networking fundamentals | ICMP, latency measurement, gateway/DNS resolution, packet loss |
| Scripting & automation | Python, cross-platform subprocess handling, CSV logging |
| Data analysis | pandas for time-series processing |
| Machine learning | Unsupervised anomaly detection (Isolation Forest) |
| AI integration | LLM API usage, prompt design for domain-specific output |
| Documentation | Clear setup instructions and reproducible results |

---

## Tech stack

`Python` · `pandas` · `scikit-learn` · `matplotlib` · `Groq API (Llama 3.3 70B)`

---

## Sample output

**Anomaly summary** (`anomaly_summary.csv`)

| target | avg_latency_ms | max_latency_ms | anomaly_count | packet_loss_pct |
|---|---|---|---|---|
| 192.168.1.1 | 3.2 | 41.5 | 4 | 0.0 |
| 8.8.8.8 | 18.7 | 96.3 | 6 | 1.7 |
| 1.1.1.1 | 15.1 | 52.8 | 3 | 0.0 |
| google.com | 22.4 | 110.2 | 5 | 3.3 |

**AI engineering review** (`senior_engineer_review.txt`)

> Latency to 8.8.8.8 spiked to 96ms with 6 flagged anomalies — that's your
> weakest link here. google.com's 3.3% packet loss is also worth watching;
> anything above 2-3% starts to affect real-time traffic like calls.
>
> Action items:
> 1. Re-run this during a known busy period to confirm the 8.8.8.8 spikes
>    are congestion-related, not a routing issue.
> 2. Check whether packet loss on google.com correlates with local Wi-Fi
>    interference or an upstream ISP hop.
> 3. Set a baseline threshold now so future runs are compared against this
>    data instead of judged in isolation.
>
> Solid first pass — the anomaly detection is doing real work here instead
> of just eyeballing a graph. Keep it running longer next time for a
> cleaner baseline.

---

## How to run it

```bash
git clone https://github.com/<your-username>/ai-network-monitor.git
cd ai-network-monitor
pip install -r requirements.txt
```

Get a free API key at [console.groq.com](https://console.groq.com) (no card required):

```bash
export GROQ_API_KEY="your_key_here"     # Windows: setx GROQ_API_KEY "your_key_here"
```

Run the pipeline in order:

```bash
python 1_ping_collector.py       # collects ~5 minutes of live latency data
python 2_analyze_anomalies.py    # runs anomaly detection, generates chart
python 3_senior_engineer_review.py   # generates AI review
```

Outputs: `network_log.csv`, `network_health_chart.png`, `anomaly_summary.csv`, `senior_engineer_review.txt`

---

## Project structure

```
ai-network-monitor/
├── 1_ping_collector.py        # Data collection
├── 2_analyze_anomalies.py     # ML anomaly detection + charting
├── 3_senior_engineer_review.py # AI-generated review
├── requirements.txt
└── README.md
```

---

## Possible extensions

- Swap Groq for a fully offline LLM (Ollama) for on-prem/air-gapped use cases
- Add Slack/email alerting when anomaly count exceeds a threshold
- Extend to SNMP polling for real router/switch metrics instead of ICMP only
- Package as a scheduled cron job / systemd service for continuous monitoring

---

## Author

Built by Sourabh Mane — aspiring Network Engineer.
www.linkedin.com/in/sourabhmane · saurabhmane2525@gmail.com
