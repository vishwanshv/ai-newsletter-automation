# scripts/test_fetcher.py
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.fetcher import run_fetcher

if __name__ == "__main__":
    run_fetcher()