"""Raspberry Pi SSH Bridge for V.A.N.G.U.A.R.D.

Connects to Raspberry Pi over SSH to inspect genuine telemetry (temperature,
memory, disk, uptime) and monitor systemd services.

STRICT TRUTH MANDATE:
Zero mock or synthetic values. If SSH fails or is unreachable, the bridge
returns online=False, None for measurements, and the exact error reason.
"""

from __future__ import annotations

import asyncio
import logging
import os
import re
from typing import Any

import paramiko

logger = logging.getLogger("vanguard.pi_bridge")


class RaspberryPiBridge:
    """Manages SSH-based telemetry and diagnostics for Raspberry Pi."""

    def __init__(
        self,
        host: str | None = None,
        port: int | None = None,
        user: str | None = None,
        password: str | None = None,
    ) -> None:
        self.host = host or os.getenv("PI_HOST", "")
        self.port = int(port or os.getenv("PI_PORT", 22))
        self.user = user or os.getenv("PI_USER", "")
        self.password = password or os.getenv("PI_PASSWORD", "")

    def _get_ssh_client(self, timeout: float = 3.0) -> paramiko.SSHClient:
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(
            hostname=self.host,
            port=self.port,
            username=self.user,
            password=self.password,
            timeout=timeout,
            banner_timeout=timeout,
            auth_timeout=timeout,
        )
        return client

    async def check_connection(self) -> dict[str, Any]:
        """Probes the SSH connection asynchronously."""
        if not self.host or not self.user:
            return {"online": False, "message": "Mangler PI_HOST eller PI_USER i .env"}

        def _probe():
            try:
                client = self._get_ssh_client(timeout=3.0)
                client.close()
                return {"online": True, "message": "SSH tilkobling OK"}
            except paramiko.AuthenticationException:
                return {"online": False, "message": "Autentisering feilet (feil brukernavn/passord)"}
            except Exception as e:
                return {"online": False, "message": f"Frakoblet: {type(e).__name__} ({str(e)})"}

        return await asyncio.to_thread(_probe)

    async def run_command(self, cmd: str, timeout: float = 5.0) -> dict[str, Any]:
        """Runs a command over SSH."""
        def _exec():
            try:
                client = self._get_ssh_client(timeout=timeout)
                stdin, stdout, stderr = client.exec_command(cmd, timeout=timeout)
                out = stdout.read().decode("utf-8", errors="replace").strip()
                err = stderr.read().decode("utf-8", errors="replace").strip()
                exit_code = stdout.channel.recv_exit_status()
                client.close()
                return {"success": exit_code == 0, "stdout": out, "stderr": err, "exit_code": exit_code}
            except Exception as e:
                return {"success": False, "error": str(e), "exit_code": -1}

        return await asyncio.to_thread(_exec)

    async def get_telemetry(self) -> dict[str, Any]:
        """Fetches CPU temp, RAM, Disk, Uptime and services."""
        conn_res = await self.check_connection()
        if not conn_res["online"]:
            return {
                "online": False,
                "device": "Raspberry Pi (Smarthus)",
                "temperature_c": None,
                "memory": None,
                "disk": None,
                "uptime": None,
                "services": {},
                "connection": conn_res,
            }

        # Fetch telemetry via bash script in single SSH roundtrip
        script = """
echo "===TEMP==="
(vcgencmd measure_temp 2>/dev/null || cat /sys/class/thermal/thermal_zone0/temp 2>/dev/null || echo "N/A")
echo "===MEM==="
free -m
echo "===DISK==="
df -h /
echo "===UPTIME==="
uptime
echo "===SERVICES==="
for s in homeassistant retropie plejd docker; do
    echo "$s:$(systemctl is-active $s 2>/dev/null || echo 'inactive')"
done
"""
        res = await self.run_command(script, timeout=6.0)
        if not res["success"]:
            return {
                "online": False,
                "device": "Raspberry Pi (Smarthus)",
                "temperature_c": None,
                "memory": None,
                "disk": None,
                "uptime": None,
                "services": {},
                "connection": {"online": False, "message": res.get("error", "Kommando feilet")},
            }

        output = res["stdout"]
        telemetry = self._parse_telemetry_output(output)
        telemetry["connection"] = conn_res
        return telemetry

    def _parse_telemetry_output(self, output: str) -> dict[str, Any]:
        sections: dict[str, str] = {}
        current_sec = ""
        for line in output.splitlines():
            line_s = line.strip()
            if line_s.startswith("===") and line_s.endswith("==="):
                current_sec = line_s.replace("===", "").strip()
                sections[current_sec] = ""
            elif current_sec:
                sections[current_sec] += line + "\n"

        # Parse Temperature
        temp_val = None
        temp_raw = sections.get("TEMP", "").strip()
        if temp_raw and temp_raw != "N/A":
            m = re.search(r"(\d+(?:\.\d+)?)", temp_raw)
            if m:
                val = float(m.group(1))
                temp_val = round(val / 1000.0 if val > 1000 else val, 1)

        # Parse Disk
        disk_pct = None
        disk_free = None
        disk_raw = sections.get("DISK", "")
        for line in disk_raw.splitlines():
            if "/" in line and "%" in line:
                parts = line.split()
                if len(parts) >= 5:
                    disk_free = parts[3]
                    try:
                        disk_pct = int(parts[4].replace("%", ""))
                    except ValueError:
                        pass

        # Parse Mem
        mem_used = None
        mem_total = None
        mem_pct = None
        mem_raw = sections.get("MEM", "")
        for line in mem_raw.splitlines():
            if line.startswith("Mem:"):
                parts = line.split()
                if len(parts) >= 3:
                    try:
                        mem_total = int(parts[1])
                        mem_used = int(parts[2])
                        mem_pct = round(mem_used / mem_total * 100, 1) if mem_total else 0
                    except ValueError:
                        pass

        # Parse Uptime
        uptime_str = sections.get("UPTIME", "").strip() or None

        # Parse Services
        services: dict[str, str] = {}
        for line in sections.get("SERVICES", "").splitlines():
            if ":" in line:
                s_name, s_status = line.split(":", 1)
                services[s_name.strip()] = s_status.strip()

        return {
            "online": True,
            "device": "Raspberry Pi (Smarthus)",
            "temperature_c": temp_val,
            "memory": {
                "total_mb": mem_total,
                "used_mb": mem_used,
                "percent": mem_pct,
            } if mem_total is not None else None,
            "disk": {
                "percent": disk_pct,
                "free_str": disk_free,
            } if disk_pct is not None else None,
            "uptime": uptime_str,
            "services": services,
        }
