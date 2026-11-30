#!/usr/bin/env bash
# Script to safely increase max_user_watches for V.A.N.G.U.A.R.D. RuleWatcher
# Run this with sudo if watchdog throws inotify watch errors.

echo "fs.inotify.max_user_watches=524288" | sudo tee -a /etc/sysctl.conf
sudo sysctl -p
echo "Inotify watches increased successfully."
