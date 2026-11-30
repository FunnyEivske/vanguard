"""Home Assistant Bridge for V.A.N.G.U.A.R.D.

Connects to Home Assistant REST API to read genuine device states, sensors,
lights, switches, climate, locks, automations, and trigger actions.

STRICT TRUTH MANDATE:
Zero mock or synthetic entities. If the connection fails or token is invalid,
the bridge returns an empty list and transparent diagnostic status.
"""

from __future__ import annotations

import logging
import os
from typing import Any

import aiohttp

logger = logging.getLogger("vanguard.ha_bridge")


class HomeAssistantBridge:
    """Async client for Home Assistant REST API."""

    def __init__(self, url: str | None = None, token: str | None = None) -> None:
        self.url = (url or os.getenv("HA_URL", "")).rstrip("/")
        self.token = token or os.getenv("HA_TOKEN", "")
        self._last_status: dict[str, Any] = {"online": False, "message": "Uinitialisert"}

    @property
    def headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
        }

    async def check_connection(self) -> dict[str, Any]:
        """Verifies API reachability and authentication."""
        if not self.url or not self.token:
            self._last_status = {
                "online": False,
                "status_code": None,
                "message": "Mangler HA_URL eller HA_TOKEN i konfigurasjonen.",
            }
            return self._last_status

        try:
            async with aiohttp.ClientSession(headers=self.headers) as session:
                async with session.get(f"{self.url}/api/", timeout=aiohttp.ClientTimeout(total=4)) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        self._last_status = {
                            "online": True,
                            "status_code": 200,
                            "message": data.get("message", "Home Assistant API operativt"),
                        }
                    elif resp.status == 401:
                        self._last_status = {
                            "online": False,
                            "status_code": 401,
                            "message": "Autentiseringsfeil: HA_TOKEN er ugyldig eller utløpt (401 Unauthorized)",
                        }
                    else:
                        self._last_status = {
                            "online": False,
                            "status_code": resp.status,
                            "message": f"Uventet HTTP-respons fra Home Assistant: {resp.status}",
                        }
        except Exception as e:
            self._last_status = {
                "online": False,
                "status_code": None,
                "message": f"Frakoblet: {type(e).__name__} ({str(e)})",
            }

        return self._last_status

    async def get_states(self) -> list[dict[str, Any]]:
        """Fetches all actual entities from Home Assistant /api/states.
        
        Returns an empty list if offline or unauthenticated - NEVER mock data.
        """
        if not self.url or not self.token:
            return []

        try:
            async with aiohttp.ClientSession(headers=self.headers) as session:
                async with session.get(f"{self.url}/api/states", timeout=aiohttp.ClientTimeout(total=5)) as resp:
                    if resp.status == 200:
                        states = await resp.json()
                        return states
                    else:
                        logger.warning(f"HA get_states returned {resp.status}")
                        return []
        except Exception as e:
            logger.warning(f"HA get_states failed: {e}")
            return []

    async def call_service(
        self, domain: str, service: str, service_data: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        """Calls a Home Assistant service."""
        payload = service_data or {}
        try:
            async with aiohttp.ClientSession(headers=self.headers) as session:
                async with session.post(
                    f"{self.url}/api/services/{domain}/{service}",
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=5),
                ) as resp:
                    if resp.status in (200, 201):
                        result = await resp.json()
                        return {"success": True, "result": result}
                    else:
                        err_text = await resp.text()
                        return {"success": False, "status_code": resp.status, "error": err_text}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def turn_on(self, entity_id: str, **kwargs: Any) -> dict[str, Any]:
        domain = entity_id.split(".")[0]
        data = {"entity_id": entity_id, **kwargs}
        return await self.call_service(domain, "turn_on", data)

    async def turn_off(self, entity_id: str) -> dict[str, Any]:
        domain = entity_id.split(".")[0]
        data = {"entity_id": entity_id}
        return await self.call_service(domain, "turn_off", data)

    async def toggle(self, entity_id: str) -> dict[str, Any]:
        domain = entity_id.split(".")[0]
        data = {"entity_id": entity_id}
        return await self.call_service(domain, "toggle", data)

    async def reload_automations(self) -> dict[str, Any]:
        """Reloads Home Assistant automations dynamically."""
        return await self.call_service("automation", "reload")

    async def get_summary(self) -> dict[str, Any]:
        """Categorized summary of actual Home Assistant entities."""
        conn_status = await self.check_connection()
        if not conn_status["online"]:
            return {
                "connection": conn_status,
                "counts": {
                    "total_entities": 0,
                    "lights_total": 0,
                    "lights_on": 0,
                    "automations_count": 0,
                    "switches_count": 0,
                    "sensors_count": 0,
                },
                "lights": [],
                "temperatures": [],
                "doors": [],
                "automations": [],
                "switches": [],
                "all_entities": [],
            }

        states = await self.get_states()

        lights: list[dict[str, Any]] = []
        temperatures: list[dict[str, Any]] = []
        automations: list[dict[str, Any]] = []
        doors: list[dict[str, Any]] = []
        switches: list[dict[str, Any]] = []

        lights_on = 0

        for entity in states:
            eid = entity.get("entity_id", "")
            state_val = entity.get("state", "")
            attrs = entity.get("attributes", {})
            name = attrs.get("friendly_name", eid)

            domain = eid.split(".")[0] if "." in eid else ""

            if domain == "light":
                lights.append(entity)
                if state_val == "on":
                    lights_on += 1
            elif domain == "switch":
                switches.append(entity)
            elif domain == "climate":
                temperatures.append({
                    "entity_id": eid,
                    "name": name,
                    "current_temp": attrs.get("current_temperature"),
                    "target_temp": attrs.get("temperature"),
                    "state": state_val,
                })
            elif domain == "sensor" and ("temperature" in attrs.get("device_class", "") or "temp" in eid):
                try:
                    c_temp = float(state_val)
                    temperatures.append({
                        "entity_id": eid,
                        "name": name,
                        "current_temp": c_temp,
                        "unit": attrs.get("unit_of_measurement", "°C"),
                    })
                except (ValueError, TypeError):
                    pass
            elif domain == "binary_sensor" and (attrs.get("device_class") in ("door", "garage_door", "opening", "window", "lock")):
                doors.append({
                    "entity_id": eid,
                    "name": name,
                    "is_open": state_val == "on",
                })
            elif domain == "automation":
                automations.append({
                    "entity_id": eid,
                    "name": name,
                    "state": state_val,
                    "last_triggered": attrs.get("last_triggered"),
                })

        return {
            "connection": conn_status,
            "counts": {
                "total_entities": len(states),
                "lights_total": len(lights),
                "lights_on": lights_on,
                "automations_count": len(automations),
                "switches_count": len(switches),
                "sensors_count": len([s for s in states if s.get("entity_id", "").startswith("sensor.")]),
            },
            "lights": lights,
            "switches": switches,
            "temperatures": temperatures,
            "doors": doors,
            "automations": automations,
            "all_entities": states,
        }
