# CreatorPulse - Deployment Guide

## 📋 Prerequisites

- **Python 3.12+** installed
- **Supabase Account** (free tier works)
- **Groq API Key** (free tier available at console.groq.com)
- **Email SMTP Credentials** (MailerSend or SendGrid)

---

## 🚀 Quick Start (5 Minutes)

### 1. Clone and Setup Environment

```bash
# Clone the repository
cd creatorpulse2

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Create a `.env` file in the project root:

```env
# Supabase Configuration
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-supabase-anon-key

# Groq API (LLM)
GROQ_API_KEY=your-groq-api-key

# Email Configuration (choose one)
# Option 1: MailerSend
MAILERSEND_API_KEY=your-mailersend-api-key
SENDER_EMAIL=your-verified-sender@domain.com
SENDER_NAME=Your Newsletter Name

# Option 2: SendGrid
SENDGRID_API_KEY=your-sendgrid-api-key
SENDER_EMAIL=your-verified-sender@domain.com

# Recipient for automated emails
RECIPIENT_EMAIL=your-email@example.com
```

### 3. Setup Supabase Database

Run the SQL migrations in your Supabase SQL editor:

```sql
-- Create sources table
CREATE TABLE sources (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    name TEXT NOT NULL,
    url TEXT,
    rss_feed_url TEXT NOT NULL,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create raw_articles table
CREATE TABLE raw_articles (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    source_id UUID REFERENCES sources(id) ON DELETE CASCADE,
    title TEXT NOT NULL,
    url TEXT NOT NULL,
    content TEXT,
    published_at TIMESTAMP WITH TIME ZONE,
    fetched_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    unique_hash TEXT UNIQUE,
    FOREIGN KEY (source_id) REFERENCES sources(id)
);

-- Create trends table
CREATE TABLE trends (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    article_id UUID REFERENCES raw_articles(id) ON DELETE CASCADE,
    score FLOAT NOT NULL,
    computed_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create drafts table
CREATE TABLE drafts (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    content TEXT NOT NULL,
    subject_line TEXT,
    style_used TEXT,
    generated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    sent_at TIMESTAMP WITH TIME ZONE,
    status TEXT DEFAULT 'draft'
);

-- Create style_profiles table
CREATE TABLE style_profiles (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    name TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create style_documents table
CREATE TABLE style_documents (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    profile_id UUID REFERENCES style_profiles(id) ON DELETE CASCADE,
    content TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create analytics_events table
CREATE TABLE analytics_events (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    event_type TEXT NOT NULL,
    draft_id UUID REFERENCES drafts(id),
    metadata JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

### 4. Seed Initial Sources

Run the seed script to add default RSS sources:

```bash
python scripts/seed_sources.py
```

This adds 6 high-quality AI/tech news sources:
- OpenAI Blog
- TechCrunch
- The Verge
- Ars Technica
- MIT Technology Review - AI
- AI News

### 5. Launch the Dashboard

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

---

## 📊 First-Time Workflow

### Step 1: Fetch Articles
1. Open the dashboard
2. Click **"🔄 Fetch Latest Articles"** in the sidebar
3. Wait for articles to be fetched from all RSS sources (30-60 seconds)

### Step 2: Analyze Trends
1. Click **"🧠 Analyze Trends"** in the sidebar
2. Articles are scored and top trends are identified

### Step 3: Generate Newsletter
1. Select your writing style (professional, casual, technical, conversational)
2. Click **"📝 Generate Newsletter Draft"**
3. Review the generated draft in the "Newsletter Drafts" tab

### Step 4: Send Email
1. In the Newsletter Drafts tab, review your draft
2. Edit if needed
3. Click **"📧 Send via Email"**
4. Check your inbox!

---

## ⏰ Automated Scheduling

### Start the Scheduler

The scheduler runs automated tasks:
- **Daily at 08:00** - Generate and send newsletter
- **Every 6 hours** - Fetch new articles
- **Every 12 hours** - Analyze trends

```bash
# Start the scheduler (runs in background)
python scripts/run_scheduler.py

# Or install as a Windows service
python scripts/install_scheduler.py
```

### Check Scheduler Status

```bash
# View scheduler logs
Get-Content logs/creatorpulse.log -Tail 50

# Check if scheduler is running
Get-Process python | Where-Object {$_.ProcessName -like "*scheduler*"}
```

---

## 🎨 Optional: Train Your Writing Style

### Prepare Training Data
1. Collect 20+ past newsletters or blog posts
2. Each should be 200+ words
3. Save as text files or paste directly

### Upload to Style Trainer
1. Go to **"🎨 Style Trainer"** tab
2. Paste or upload your documents (one per box)
3. Click **"Train Style Profile"**
4. Note the Style Profile ID

### Use Your Style
1. When generating drafts, enter your Style Profile ID
2. The AI will match your writing tone and structure

---

## 🔧 Troubleshooting

### "No articles found"
- Run **"🔄 Fetch Latest Articles"** first
- Check that sources are active in the Sources tab
- Check `logs/fetcher.log` for errors

### "Failed to generate draft"
- Verify GROQ_API_KEY is set correctly
- Ensure you have articles and trends in the database
- Check `logs/creatorpulse.log` for errors

### Email not sending
- Verify SMTP credentials in `.env`
- Check sender email is verified with your provider
- Test with `python scripts/test_email_sender.py`

### SSL Certificate Errors (Windows)
- Already handled! The app uses unverified SSL context for RSS feeds
- If issues persist, run: `pip install --upgrade certifi`

---

## 📁 Project Structure

```
creatorpulse2/
├── app.py                  # Main Streamlit dashboard
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables (create this)
├── core/                   # Core application logic
│   ├── fetcher.py         # RSS feed fetching
│   ├── scorer.py          # Article scoring and trends
│   ├── draft_generator.py # AI newsletter generation
│   ├── email_sender.py    # Email delivery
│   ├── scheduler.py       # Automated scheduling
│   ├── style_trainer.py   # Writing style training
│   ├── analytics.py       # Event tracking
│   └── feedback.py        # User feedback tracking
├── scripts/               # Utility scripts
│   ├── seed_sources.py   # Add default sources
│   ├── run_scheduler.py  # Start scheduler
│   └── test_*.py         # Testing utilities
├── logs/                  # Application logs
└── docs/                  # Documentation

```

---

## 🎯 Next Steps

1. **Customize Sources** - Add your preferred RSS feeds in Sources tab
2. **Train Your Style** - Upload your past content for personalized drafts
3. **Set Schedule** - Run the scheduler for automated daily newsletters
4. **Monitor Analytics** - Track opens, clicks, and engagement
5. **Iterate** - Use feedback to improve source selection and draft quality

---

## 🆘 Support

- Check logs in `logs/` directory for errors
- Review test scripts in `tests/` for debugging
- Consult `docs/` for troubleshooting guides

---

## 📝 License

This project is for educational and personal use.

---

**Ready to save 2+ hours per newsletter?** 🚀

Start with: `streamlit run app.py`
