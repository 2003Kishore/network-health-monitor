"""
diagram_generator.py
Reads the latest scan results from the SQLite DB and auto-generates a
network topology diagram (PNG) using the `diagrams` library. Devices
that are UP are shown in green, DOWN devices in red.

Usage:
    python diagram_generator.py
"""

import os
import sqlite3

# If Graphviz was installed locally (portable ZIP) instead of system-wide,
# point Python at the bin folder containing dot.exe. Adjust the path below
# to match where you extracted it. Safe to leave in even if you later
# install Graphviz system-wide — it just adds an extra PATH entry.
LOCAL_GRAPHVIZ_BIN = os.path.join(os.path.dirname(__file__), "graphviz", "bin")
if os.path.isdir(LOCAL_GRAPHVIZ_BIN):
    os.environ["PATH"] += os.pathsep + LOCAL_GRAPHVIZ_BIN

from diagrams import Diagram, Cluster, Edge
from diagrams.generic.network import Router, Switch
from diagrams.generic.device import Mobile
from diagrams.onprem.compute import Server

DB_PATH = "network_health.db"
OUTPUT_PATH = "output/network_topology"


def get_latest_results():
    """Fetch the most recent scan result per device from the DB."""
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """
        SELECT device_name, ip, role, status, latency_ms
        FROM scan_results
        WHERE id IN (
            SELECT MAX(id) FROM scan_results GROUP BY device_name
        )
        """
    )
    rows = cur.fetchall()
    conn.close()
    return [
        {"device_name": r[0], "ip": r[1], "role": r[2],
         "status": r[3], "latency_ms": r[4]}
        for r in rows
    ]


def node_class(role):
    """Pick an icon based on device role."""
    return {
        "router": Router,
        "switch": Switch,
        "server": Server,
    }.get(role, Mobile)


def build_diagram(devices):
    """Render the topology diagram to output/network_topology.png"""
    with Diagram(
        "Network Topology",
        filename=OUTPUT_PATH,
        show=False,
        direction="TB",
    ):
        with Cluster("Scanned Devices"):
            nodes = []
            for d in devices:
                label = f'{d["device_name"]}\n{d["ip"]}'
                color = "darkgreen" if d["status"] == "UP" else "red"
                node = node_class(d["role"])(label)
                nodes.append((node, color, d))

            # Connect every device to a central "monitor" node for a
            # simple star topology view; edge color reflects health
            monitor = Switch("Health Monitor")
            for node, color, d in nodes:
                latency_label = (
                    f'{d["latency_ms"]}ms' if d["latency_ms"] else "timeout"
                )
                monitor >> Edge(color=color, label=latency_label) >> node


if __name__ == "__main__":
    devices = get_latest_results()
    if not devices:
        print("No scan data found. Run scanner.py first.")
    else:
        build_diagram(devices)
        print(f"Diagram written to {OUTPUT_PATH}.png")
