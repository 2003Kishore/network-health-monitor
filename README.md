# Network Health Monitor & Auto-Diagram Generator

Automated network device scanning with live status tracking and
auto-generated topology diagrams — built to eliminate manual network
documentation and health-check work.

## What it does

- **Scans** a list of network devices (IP, role) and checks live status
  (up/down) + latency
- **Stores** results in SQLite for historical tracking
- **Auto-generates** a topology diagram (PNG) color-coded by device
  health, with latency labeled on each connection
- **Dashboard** (Streamlit) for one-click scanning and live visualization

## Why I built this

Network teams spend real time on two repetitive tasks: checking device
health and keeping topology documentation current. This tool automates
both — point it at a device list, and it handles the scan, the health
check, and the diagram.

## How it works

1. `devices.csv` — device inventory you maintain (name, IP, role)
2. `scanner.py` — pings each device, records status + latency to a
   SQLite database and a flat CSV log
3. `diagram_generator.py` — reads the latest results from the database
   and auto-draws a topology diagram (green = up, red = down, edges
   labeled with live latency)
4. `dashboard.py` — Streamlit UI that ties both together: one click to
   scan, one click to regenerate the diagram, live metrics on screen

## Setup (Windows / VS Code)

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
mkdir logs
```

**Graphviz** is required for diagram rendering and is a *system*
dependency (not just pip). Two options:

- **System-wide:** download the installer from
  https://graphviz.org/download/ and check "Add Graphviz to the system
  PATH" during install.
- **Local (no admin needed):** download the Graphviz **ZIP archive**
  (not the installer), extract it into the project folder so you have
  `network-health-monitor\graphviz\bin\dot.exe`. `diagram_generator.py`
  auto-detects this folder and adds it to PATH at runtime.

## Setup (WSL2 / Linux / Mac)

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
sudo apt install graphviz   # or: brew install graphviz
mkdir -p logs
```

## Usage

Run the scanner first — it creates the database that everything else
reads from:

```bash
python scanner.py
```

Then generate the diagram:

```bash
python diagram_generator.py
```

Or run everything through the live dashboard:

```bash
streamlit run dashboard.py
```

## Project structure

```
network-health-monitor/
├── devices.csv              # Device inventory (edit this)
├── scanner.py                # Core scan logic + SQLite storage
├── diagram_generator.py      # Auto-generates topology diagram
├── dashboard.py               # Streamlit live dashboard
├── requirements.txt
├── logs/scan_history.csv     # Flat CSV log of all scans (created on first run)
└── output/network_topology.png  # Generated diagram
```

## Tech stack

Python, SQLite, `ping3`, `diagrams` (Graphviz-based), Streamlit, pandas

## Troubleshooting

- **All devices show DOWN:** raw ICMP ping sometimes needs elevated
  permissions on Windows — try running the terminal as Administrator.
  On Linux: `sudo setcap cap_net_raw+ep $(readlink -f $(which python3))`
- **`dot` not found / diagram fails:** Graphviz binary isn't on PATH —
  see the local-install option above to avoid needing admin rights.
- **`FileNotFoundError: logs/scan_history.csv`:** the `logs` folder is
  missing (empty folders don't always survive a zip/extract) — just
  run `mkdir logs` once.

## Possible extensions

- Slack/email alerting on device status change
- Deploy scan as a scheduled AWS Lambda function
- Support SNMP polling for richer device metrics