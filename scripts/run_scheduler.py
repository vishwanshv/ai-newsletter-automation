#!/usr/bin/env python3
"""Run the CreatorPulse scheduler as a long-running process.

This script starts the scheduler and keeps the process alive so system schedulers
or service managers can run it at boot or on demand.
"""
import time
import signal
import sys
import os

# Ensure project root is on path when running this script directly
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)
# Ensure the working directory is the project root so .env and relative paths resolve
try:
    os.chdir(project_root)
except Exception:
    pass

import importlib.util

# Import core.scheduler directly from file to avoid package import issues
scheduler_path = os.path.join(project_root, 'core', 'scheduler.py')
spec = importlib.util.spec_from_file_location('core.scheduler', scheduler_path)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
start_automation = getattr(module, 'start_automation')
stop_automation = getattr(module, 'stop_automation')


def _signal_handler(sig, frame):
    print('\nReceived stop signal, shutting down scheduler...')
    stop_automation()
    sys.exit(0)


def main():
    signal.signal(signal.SIGINT, _signal_handler)
    signal.signal(signal.SIGTERM, _signal_handler)

    print('Starting CreatorPulse scheduler...')
    start_automation()

    try:
        # Keep the process alive; scheduler runs in a background thread
        while True:
            time.sleep(60)
    except KeyboardInterrupt:
        stop_automation()


if __name__ == '__main__':
    main()
