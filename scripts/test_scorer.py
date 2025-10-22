# scripts/test_scorer.py
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.scorer import run_scorer

if __name__ == "__main__":
    results = run_scorer()
    if results:
        print("\n🏆 TOP TRENDS:")
        for i, article in enumerate(results[:5]):
            print(f"{i+1}. {article['title']} (Score: {article['trend_score']})")