# scripts/test_generator.py
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.draft_generator import generate_newsletter

if __name__ == "__main__":
    draft = generate_newsletter()
    print("\n" + "="*60)
    print("🎉 NEWSLETTER DRAFT GENERATED!")
    print("="*60)
    print(draft)