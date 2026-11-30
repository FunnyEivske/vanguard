"""V.A.N.G.U.A.R.D. Infrastructure & Smart House Topology Engine.

Consolidates the complete real-time topology across:
- `ei-co` (Host Server: Genuine GPU from nvidia-smi, psutil metrics, Docker, Systemd)
- `Raspberry Pi` (Home Assistant, RetroPie, Plejd - purely genuine telemetry)

STRICT TRUTH MANDATE:
Zero mock or synthetic entities. If hardware or remote links are disconnected,
the engine honestly reports them as offline or unavailable.
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
import shutil
import sqlite3
import subprocess
import time
from pathlib import Path
from typing import Any

import psutil

from vanguard.tools.ha_bridge import HomeAssistantBridge
from vanguard.tools.pi_bridge import RaspberryPiBridge

logger = logging.getLogger("vanguard.topology")


def get_real_gpu_stats() -> dict[str, Any] | None:
    """Queries genuine Nvidia GPU details via nvidia-smi."""
    try:
        cmd = [
            "nvidia-smi",
            "--query-gpu=name,utilization.gpu,utilization.memory,memory.total,memory.used,memory.free,temperature.gpu,power.draw",
            "--format=csv,noheader,nounits",
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=2)
        if res.returncode == 0 and res.stdout.strip():
            parts = [p.strip() for p in res.stdout.strip().split(",")]
            if len(parts) >= 8:
                return {
                    "name": parts[0],
                    "utilization_gpu": float(parts[1]),
                    "utilization_memory": float(parts[2]),
                    "memory_total_mb": float(parts[3]),
                    "memory_used_mb": float(parts[4]),
                    "memory_free_mb": float(parts[5]),
                    "temperature_c": float(parts[6]),
                    "power_draw_w": float(parts[7]),
                    "online": True,
                }
    except Exception:
        pass
    return None


def get_real_system_metrics() -> dict[str, Any]:
    """Queries genuine CPU, RAM, and Disk metrics from the host system."""
    cpu_pct = psutil.cpu_percent(interval=None)
    cpu_count = psutil.cpu_count(logical=True)
    mem = psutil.virtual_memory()
    root_disk = shutil.disk_usage("/")
    boot_time = psutil.boot_time()
    uptime_seconds = int(time.time() - boot_time)

    days = uptime_seconds // 86400
    hours = (uptime_seconds % 86400) // 3600
    minutes = (uptime_seconds % 3600) // 60
    uptime_formatted = f"{days}d {hours}t {minutes}m" if days > 0 else f"{hours}t {minutes}m"

    return {
        "cpu": {"percent": cpu_pct, "cores": cpu_count},
        "memory": {
            "total_gb": round(mem.total / (1024**3), 1),
            "used_gb": round(mem.used / (1024**3), 1),
            "free_gb": round(mem.available / (1024**3), 1),
            "percent": mem.percent,
        },
        "disk": {
            "total_gb": round(root_disk.total / (1024**3), 1),
            "used_gb": round(root_disk.used / (1024**3), 1),
            "free_gb": round(root_disk.free / (1024**3), 1),
            "percent": round((root_disk.used / root_disk.total) * 100, 1),
        },
        "uptime": uptime_formatted,
    }


def get_real_active_services() -> list[dict[str, Any]]:
    """Inspects running Docker containers and key systemd units."""
    services = []

    # 1. Check Asterisk & Vanguard services
    for unit, label, port in [
        ("vanguard-deck.service", "V.A.N.G.U.A.R.D. Command Deck", 8088),
        ("vanguard-rulewatcher.service", "V.A.N.G.U.A.R.D. RuleWatcher", None),
        ("asterisk.service", "Asterisk 20 SIP VoIP", 5060),
    ]:
        try:
            res = subprocess.run(["systemctl", "is-active", unit], capture_output=True, text=True, timeout=1)
            is_active = res.returncode == 0 and res.stdout.strip() == "active"
            services.append({
                "name": label,
                "status": "online" if is_active else "offline",
                "port": port,
                "type": "systemd",
            })
        except Exception:
            pass

    # 2. Check running Docker containers
    try:
        cmd = ["docker", "ps", "--format", "{{.Names}}|{{.Status}}|{{.Ports}}"]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=2)
        if res.returncode == 0:
            for line in res.stdout.strip().splitlines():
                if not line or "|" not in line:
                    continue
                parts = line.split("|")
                name = parts[0]
                status_str = parts[1] if len(parts) > 1 else "running"
                services.append({
                    "name": name,
                    "status": "online" if "up" in status_str.lower() else "offline",
                    "details": status_str,
                    "type": "docker",
                })
    except Exception:
        pass

    return services


class TopologyEngine:
    """Aggregates and persists cross-machine infrastructure topology with ZERO fake data."""

    def __init__(
        self,
        db_path: Path | str | None = None,
        ha_bridge: HomeAssistantBridge | None = None,
        pi_bridge: RaspberryPiBridge | None = None,
    ) -> None:
        if db_path is None:
            db_dir = os.getenv("DB_DIR", "data/memory")
            self.db_path = str(Path(db_dir) / "household.db")
        else:
            self.db_path = str(db_path)

        if self.db_path != ":memory:":
            Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)

        self.ha = ha_bridge or HomeAssistantBridge()
        self.pi = pi_bridge or RaspberryPiBridge()

        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._init_db()

    def _init_db(self) -> None:
        with self.conn:
            self.conn.execute(
                """
                CREATE TABLE IF NOT EXISTS topology_snapshots (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp REAL NOT NULL,
                    nodes_json TEXT NOT NULL,
                    ha_summary_json TEXT NOT NULL
                )
                """
            )

    async def get_full_topology(self) -> dict[str, Any]:
        """Collects genuine live state from ei-co, Raspberry Pi, and Home Assistant."""
        pi_task = asyncio.create_task(self.pi.get_telemetry())
        ha_task = asyncio.create_task(self.ha.get_summary())

        pi_telemetry, ha_summary = await asyncio.gather(pi_task, ha_task)

        # 1. Genuine ei-co node data
        eico_metrics = get_real_system_metrics()
        gpu_stats = get_real_gpu_stats()
        eico_services = get_real_active_services()

        # Host IP
        host_ip = "127.0.0.1"
        try:
            ts_res = subprocess.run(["tailscale", "ip", "-4"], capture_output=True, text=True, timeout=1)
            if ts_res.returncode == 0 and ts_res.stdout.strip():
                host_ip = ts_res.stdout.strip()
            else:
                host_ip = subprocess.check_output(["hostname", "-I"]).decode().split()[0]
        except Exception:
            pass

        eico_node = {
            "id": "node_eico",
            "name": "ei-co (Hovedvert)",
            "role": "AI-kjerne & Tjenestetjener",
            "online": True,
            "ip": host_ip,
            "gpu": gpu_stats,
            "metrics": eico_metrics,
            "services": eico_services,
        }

        # 2. Genuine Raspberry Pi node data
        pi_node = {
            "id": "node_pi",
            "name": "Raspberry Pi (Smarthus)",
            "role": "Home Assistant & Retrogaming",
            "online": pi_telemetry.get("online", False),
            "ip": os.getenv("PI_HOST", ""),
            "temperature_c": pi_telemetry.get("temperature_c"),
            "memory": pi_telemetry.get("memory"),
            "disk": pi_telemetry.get("disk"),
            "uptime": pi_telemetry.get("uptime"),
            "services": pi_telemetry.get("services", {}),
            "connection_status": pi_telemetry.get("connection", {"online": False, "message": "Frakoblet"}),
        }

        snapshot = {
            "timestamp": time.time(),
            "nodes": [eico_node, pi_node],
            "home_assistant": ha_summary,
            "smart_house": {
                "lights": ha_summary.get("lights", []),
                "switches": ha_summary.get("switches", []),
                "temperatures": ha_summary.get("temperatures", []),
                "doors": ha_summary.get("doors", []),
                "automations": ha_summary.get("automations", []),
                "counts": ha_summary.get("counts", {
                    "total_entities": 0,
                    "lights_total": 0,
                    "lights_on": 0,
                    "automations_count": 0,
                }),
                "all_entities": ha_summary.get("all_entities", []),
            },
        }

        # Save snapshot
        try:
            with self.conn:
                self.conn.execute(
                    """
                    INSERT INTO topology_snapshots (timestamp, nodes_json, ha_summary_json)
                    VALUES (?, ?, ?)
                    """,
                    (snapshot["timestamp"], json.dumps(snapshot["nodes"]), json.dumps(snapshot["home_assistant"])),
                )
        except Exception as e:
            logger.warning(f"Could not persist topology snapshot: {e}")

        return snapshot
