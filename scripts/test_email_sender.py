# scripts/test_email_sender.py
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.email_sender import EmailSender

def test_email_sender():
    # Create a test subscriber first (you can add manually in Supabase UI too)
    sender = EmailSender()
    
    # Test draft content
    test_draft = """
    Subject: Test Newsletter from CreatorPulse
    
    # Welcome to CreatorPulse!
    
    This is a test newsletter to verify our email sending functionality is working correctly.
    
    **Top Stories:**
    - AI trends are evolving rapidly
    - New developments in machine learning
    - Industry partnerships shaping the future
    
    ## Trends to Watch
    1. AI Safety and Alignment
    2. Multimodal Models
    3. Edge AI Deployment
    
    Best regards,
    The CreatorPulse Team
    """
    
    print("🧪 Testing email sender...")
    print("Make sure you have:")
    print("1. MAILERSEND_API_KEY in .env")
    print("2. SENDER_EMAIL (verified domain) in .env") 
    print("3. At least one test subscriber in the 'subscribers' table")
    print()
    
    try:
        # Send test newsletter
        result = sender.send_newsletter(test_draft, "Test Newsletter")
        print(f"✅ Test completed: {result} emails sent")
    except Exception as e:
        print(f"❌ Test failed: {e}")
        print("\n💡 To add a test subscriber, run this SQL in Supabase:")
        print("""
        INSERT INTO subscribers (email, name, is_active) 
        VALUES ('your-email@example.com', 'Test User', true);
        """)

if __name__ == "__main__":
    test_email_sender()