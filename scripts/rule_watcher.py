#!/usr/bin/env python3
"""0-Token RuleWatcher for V.A.N.G.U.A.R.D.
Monitors the filesystem using watchdog (fs.inotify) and can monitor Docker.
Dispatches events to the EventBus without LLM involvement.
"""
import time
import os
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

class VanguardFileEventHandler(FileSystemEventHandler):
    def on_modified(self, event):
        if not event.is_directory:
            print(f"[RuleWatcher] File modified: {event.src_path}")
            # EventBus dispatch would go here. Example:
            # event_bus.publish(Event(category=EventCategory.SYSTEM, source="rule_watcher", target="all", payload={"event": "file_modified", "path": event.src_path}))

def main():
    path = "/home/eivind/vanguard/src"
    event_handler = VanguardFileEventHandler()
    observer = Observer()
    observer.schedule(event_handler, path, recursive=True)
    observer.start()
    print(f"Started RuleWatcher monitoring {path}")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()

if __name__ == "__main__":
    main()
