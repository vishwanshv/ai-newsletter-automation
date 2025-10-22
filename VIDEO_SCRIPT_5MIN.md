# 🎥 5-MINUTE VIDEO SCRIPT: CreatorPulse Technical Walkthrough

## 🎬 OPENING (30 seconds)

**Show:** Desktop with project folder open

**Say:**
> "Hi! I'm presenting CreatorPulse, an AI-powered newsletter automation platform. In 5 minutes, I'll show you how it works from the bottom up - the architecture, core modules, and live demo. Let's dive in."

---

## 📊 PART 1: Architecture Overview (45 seconds)

**Show:** Project folder structure in VS Code

**Say:**
> "CreatorPulse follows a modular architecture. At the foundation, we have a PostgreSQL database via Supabase storing articles, sources, drafts, and analytics. The core layer has 6 Python modules handling distinct responsibilities. The presentation layer is a Streamlit dashboard. Let me explain each component."

**Point to folders:**
```
core/               ← Business logic
├── fetcher.py     ← RSS feed collection
├── scorer.py      ← Article ranking
├── draft_generator.py ← AI generation
├── email_sender.py    ← Email delivery
├── scheduler.py       ← Automation
└── style_trainer.py   ← Style learning

app.py              ← Streamlit UI
database/           ← Schema & migrations
```

---

## 🔧 PART 2: Core Modules Explained (2 minutes)

### Module 1: Fetcher (20 sec)
**Show:** Open `core/fetcher.py` - scroll to key functions

**Say:**
> "The fetcher module uses the feedparser library to connect to RSS feeds. It fetches articles from 6 sources, checks for duplicates using URL hashing, and stores them in the database. It handles SSL certificate issues on Windows and runs every 6 hours via the scheduler."

**Show code snippet:**
```python
def _fetch_source_optimized(self, source, cutoff_date):
    feed = feedparser.parse(source['rss_feed_url'])
    # Check for duplicates, validate dates, store in DB
```

### Module 2: Scorer (20 sec)
**Show:** Open `core/scorer.py` - show scoring logic

**Say:**
> "The scorer implements a 100-point algorithm: 40 points for recency, 30 for source authority, and 30 for content quality. Recent articles get higher scores. High-authority sources like OpenAI and TechCrunch get bonus points. Top scored articles are stored in the trends table."

**Show code snippet:**
```python
SCORE_RECENCY_MAX = 40
SCORE_AUTHORITY_MAX = 30
SCORE_CONTENT_MAX = 30
# Articles scored and ranked
```

### Module 3: Draft Generator (25 sec)
**Show:** Open `core/draft_generator.py` - show LLM call

**Say:**
> "The draft generator retrieves top-scored articles, uses round-robin source selection for diversity, and calls Groq's LLM API with llama-3.3-70b-versatile model. It generates a complete newsletter with intro, summaries, and commentary. The system can also use trained writing style profiles for personalization."

**Show code snippet:**
```python
def _generate_with_llm(self, articles, style_profile):
    # Call Groq API with article data
    response = self.groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[...]
    )
```

### Module 4: Scheduler (15 sec)
**Show:** Open `core/scheduler.py` - show schedule setup

**Say:**
> "The scheduler uses Python's schedule library for automation. Daily at 8 AM, it fetches articles, scores them, generates a draft, and sends it via email. It also runs article fetching every 6 hours and trend analysis every 12 hours."

**Show code snippet:**
```python
schedule.every().day.at("08:00").do(self.daily_newsletter_job)
schedule.every(6).hours.do(self.fetch_articles_job)
```

### Module 5: Email Sender (15 sec)
**Show:** Open `core/email_sender.py` briefly

**Say:**
> "The email sender uses SMTP to deliver newsletters via MailerSend or SendGrid. It formats HTML emails, tracks send events, and stores analytics for open rates and click-through tracking."

### Module 6: Style Trainer (15 sec)
**Show:** Open `core/style_trainer.py` briefly

**Say:**
> "The style trainer accepts 20+ past newsletters, creates embeddings, and generates a style profile stored in the database. This profile is then used during draft generation to match the user's unique writing voice."

---

## 🎯 PART 3: Live Demo (1 minute 30 sec)

**Show:** Streamlit dashboard

**Say:**
> "Now let's see it in action. I'm on the dashboard showing 72 articles from 6 RSS sources."

**Navigate through tabs quickly:**

**Dashboard Tab (15 sec):**
> "Here we see metrics - total articles, active sources, and top trending articles with their scores."

**Click "Fetch Articles" button:**
> "I'll fetch new articles. The system connects to all RSS feeds simultaneously."

**Sources Tab (10 sec):**
> "Here are our 6 sources - OpenAI, TechCrunch, The Verge, Ars Technica, MIT Tech Review, and AI News. Users can add any RSS feed here."

**Click "Analyze Trends" button:**
> "Now scoring articles based on our algorithm."

**Newsletter Drafts Tab (25 sec):**
**Click "Generate Newsletter Draft":**
> "Let me generate a draft. The AI is selecting diverse articles and writing the newsletter now."

**When complete, show the draft:**
> "Here's our AI-generated newsletter. It has an intro, article summaries with links, and commentary. This saves 2-3 hours of manual work."

**Analytics Tab (10 sec):**
> "The analytics tab tracks email sends, open rates, and engagement metrics."

**Style Trainer Tab (10 sec):**
> "And the style trainer lets users upload their past work to personalize future drafts."

---

## 💡 PART 4: Technical Highlights (45 seconds)

**Show:** requirements.txt or terminal

**Say:**
> "Key technical decisions:
> 
> **Database:** Supabase provides PostgreSQL with real-time features and easy REST API.
>
> **LLM:** Groq offers fast inference with llama-3.3-70b-versatile, better for newsletters than GPT.
>
> **Architecture:** Modular design means each component can be tested and upgraded independently.
>
> **Automation:** Python's schedule library handles cron-like jobs without external dependencies.
>
> **Error Handling:** Comprehensive logging, SSL workarounds for Windows, graceful degradation if sources fail.
>
> **Scalability:** Round-robin source selection, configurable fetch intervals, batch processing for large datasets."

---

## 🎯 CLOSING (30 seconds)

**Show:** Dashboard overview

**Say:**
> "To summarize: CreatorPulse has 6 core modules working together - fetcher collects content, scorer ranks it, generator creates AI drafts, email sender delivers them, scheduler automates everything, and style trainer personalizes output. The result is a system that reduces newsletter creation from 2-3 hours to under 20 minutes. The code is modular, well-documented, and production-ready. Thank you!"

---

## 📝 SCRIPT TIMING BREAKDOWN

- Opening: 0:00 - 0:30
- Architecture: 0:30 - 1:15
- Core Modules: 1:15 - 3:15
  - Fetcher: 20s
  - Scorer: 20s
  - Generator: 25s
  - Scheduler: 15s
  - Email: 15s
  - Style: 15s
- Live Demo: 3:15 - 4:45
- Tech Highlights: 4:45 - 5:30
- Closing: 5:30 - 6:00

**Total: ~6 minutes (leaves room for slight overrun)**

---

## 🎯 KEY CODE SNIPPETS TO SHOW (Prepare These)

### 1. Fetcher - Main fetch logic
```python
# core/fetcher.py (line ~99)
def _fetch_source_optimized(self, source, cutoff_date):
    feed = feedparser.parse(source['rss_feed_url'])
    for entry in feed.entries:
        article_date = self._parse_date(entry.get('published_parsed'))
        if self._is_recent_enough(article_date, cutoff_date):
            # Store article in database
```

### 2. Scorer - Scoring algorithm
```python
# core/scorer.py (line ~52)
SCORE_RECENCY_MAX = 40
SCORE_AUTHORITY_MAX = 30
SCORE_CONTENT_MAX = 30

def _score_article(self, article):
    recency_score = self._calculate_recency_score(article)
    authority_score = self._calculate_authority_score(article)
    content_score = self._calculate_content_score(article)
    return recency_score + authority_score + content_score
```

### 3. Generator - LLM call
```python
# core/draft_generator.py (line ~245)
def _generate_with_llm(self, articles, style_profile):
    response = self.groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
    )
    return response.choices[0].message.content
```

### 4. Scheduler - Automation
```python
# core/scheduler.py (line ~36)
schedule.every().day.at("08:00").do(self.daily_newsletter_job)
schedule.every(6).hours.do(self.fetch_articles_job)
schedule.every(12).hours.do(self.analyze_trends_job)
```

---

## ✅ RECORDING CHECKLIST

**Before Recording:**
- [ ] Have VS Code open with core/ folder
- [ ] Have Streamlit running in browser
- [ ] Have terminal ready to show commands
- [ ] Close unnecessary tabs/apps
- [ ] Test microphone
- [ ] Have this script visible (second monitor or phone)

**During Recording:**
- [ ] Speak clearly and confidently
- [ ] Point at code as you explain it
- [ ] Keep energy level high
- [ ] Don't worry about minor mistakes
- [ ] Stay within 6 minutes

**After Recording:**
- [ ] Watch it once
- [ ] Check audio quality
- [ ] Ensure all tabs were shown
- [ ] Re-record if major issues (you have time!)

---

## 🎬 PRO TIPS

1. **Code walkthrough**: Don't read code line by line, just point and explain concept
2. **Demo speed**: Move quickly through UI, don't linger
3. **Enthusiasm**: Show pride in your work!
4. **Technical depth**: Balance between too simple and too complex
5. **Time management**: If running long, skip "Technical Highlights" section

---

**This script gives you a perfect technical walkthrough in 5-6 minutes!** 🚀

**Focus on showing HOW the system works, not just WHAT it does.**
