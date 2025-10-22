#!/usr/bin/env python3
"""Install CreatorPulse scheduler as an OS-level scheduled task.

On Windows: creates a Scheduled Task using `schtasks` that runs daily at 08:00.
On Unix-like systems: prints a crontab line to add to the user's crontab.
"""
import os
import platform
import getpass
import shutil
import subprocess
import sys

# Ensure project root on path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)


def install_windows(task_name='CreatorPulseDaily', time='08:00'):
    python_exe = shutil.which('python') or 'python'
    script_path = os.path.abspath(os.path.join(os.path.dirname(__file__), 'run_scheduler.py'))
    cmd = [
        'schtasks', '/Create', '/SC', 'DAILY', '/TN', task_name,
        '/TR', f'"{python_exe} {script_path}"', '/ST', time, '/F'
    ]
    print('Creating Windows Scheduled Task...')
    print(' '.join(cmd))
    try:
        subprocess.run(cmd, check=True)
        print('✅ Scheduled Task created')
    except subprocess.CalledProcessError as e:
        print('❌ Failed to create scheduled task:', e)


def install_unix(time='08:00'):
    # Create a simple crontab line; user must install it using `crontab -e`
    hour, minute = time.split(':')
    python_exe = shutil.which('python3') or shutil.which('python') or 'python'
    script_path = os.path.abspath(os.path.join(os.path.dirname(__file__), 'run_scheduler.py'))
    cron_line = f"{int(minute)} {int(hour)} * * * {python_exe} {script_path} # CreatorPulse daily scheduler"
    print('Add the following line to your crontab (crontab -e):')
    print('\n' + cron_line + '\n')


def main():
    system = platform.system()
    if system == 'Windows':
        install_windows()
    else:
        install_unix()


if __name__ == '__main__':
    main()
