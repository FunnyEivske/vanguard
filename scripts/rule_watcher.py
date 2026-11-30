#!/usr/bin/env python3
"""0-Token RuleWatcher & Topology Observer for V.A.N.G.U.A.R.D.

Runs autonomously as a persistent background daemon / systemd service.
- Monitors filesystem changes (via watchdog fs.inotify) without calling LLMs.
- Periodically refreshes and snapshots the infrastructure topology in household.db.
- Dispatches system events and updates.
"""

from __future__ import annotations

import asyncio
import logging
import os
import sys
import time
from pathlib import Path

# Add src to pythonpath
src_dir = str(Path(__file__).resolve().parent.parent / "src")
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

from vanguard.core.topology import TopologyEngine
from vanguard.core.cost_tracker import CostTracker

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] [%(levelname)s] [RuleWatcher] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("vanguard.rule_watcher")


class VanguardFileEventHandler(FileSystemEventHandler):
    """Zero-token file modification tracker."""

    def __init__(self, callback=None):
        super().__init__()
        self.callback = callback
        self._last_event_time = 0.0

    def on_modified(self, event):
        if not event.is_directory:
            # Ignore transient / pycache / git files
            path_str = str(event.src_path)
            if any(ign in path_str for ign in ["__pycache__", ".git", ".pytest_cache", "household.db-journal"]):
                return

            now = time.time()
            if now - self._last_event_time > 0.5:  # Debounce 500ms
                self._last_event_time = now
                logger.info(f"File modified: {path_str}")
                if self.callback:
                    self.callback(path_str)


class RuleWatcherDaemon:
    def __init__(self):
        self.topology_engine = TopologyEngine()
        self.cost_tracker = CostTracker()
        self.observer = Observer()
        self.is_running = True

    def on_file_changed(self, path: str):
        # In future, can signal EventBus or reload specific modules
        pass

    async def topology_loop(self):
        """Refreshes topology snapshot every 60 seconds."""
        logger.info("Topology observer loop active.")
        while self.is_running:
            try:
                topo = await self.topology_engine.get_full_topology()
                lights = topo.get("smart_house", {}).get("counts", {}).get("lights_on", 0)
                logger.info(f"Topology sync: Pi online={topo['nodes'][1]['online']}, Lights on={lights}")
            except Exception as e:
                logger.warning(f"Error in topology sync loop: {e}")
            await asyncio.sleep(60)

    def start(self):
        handler = VanguardFileEventHandler(self.on_file_changed)
        watch_paths = [
            "/home/eivind/vanguard/src",
            "/home/eivind/vanguard/config",
            "/home/eivind/vanguard-cli/backend/app",
        ]

        for p in watch_paths:
            path_obj = Path(p)
            if path_obj.exists():
                self.observer.schedule(handler, str(path_obj), recursive=True)
                logger.info(f"Watching path: {p}")

        self.observer.start()
        logger.info("RuleWatcher filesystem observer started.")

    def stop(self):
        self.is_running = False
        self.observer.stop()
        self.observer.join()
        logger.info("RuleWatcher stopped.")


async def main():
    daemon = RuleWatcherDaemon()
    daemon.start()
    try:
        await daemon.topology_loop()
    except (KeyboardInterrupt, asyncio.CancelledError):
        logger.info("Shutting down RuleWatcher...")
    finally:
        daemon.stop()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
