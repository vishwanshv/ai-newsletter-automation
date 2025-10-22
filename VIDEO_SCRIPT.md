# 🎥 VIDEO RECORDING CHECKLIST

## Before You Start Recording

### ✅ Setup (5 minutes)
- [ ] Close unnecessary browser tabs/apps
- [ ] Clear desktop clutter
- [ ] Have Streamlit app running: `streamlit run app.py`
- [ ] Have this document open for reference
- [ ] Test your microphone
- [ ] Set screen resolution to 1920x1080 (if possible)

### ✅ Run Demo Script
```bash
python VIDEO_DEMO.py
```
- This will populate your database with fresh data
- Follow the prompts to see each feature work
- Keep terminal open to show in video

---

## 🎬 Video Script (10-15 minutes)

### INTRO (1 minute)
**Show:** Desktop with terminal and Streamlit
**Say:** 
> "Hi! I'm demonstrating CreatorPulse, an AI-powered newsletter curation platform that cuts newsletter drafting time from 2-3 hours down to under 20 minutes. Let me show you how it works."

---

### PART 1: The Problem (1 minute)
**Show:** README.md opened (briefly)
**Say:**
> "Content creators spend hours manually scanning sources, collecting insights, and drafting newsletters. CreatorPulse automates this entire workflow using AI and RSS feed aggregation."

---

### PART 2: Dashboard Overview (2 minutes)
**Show:** Streamlit Dashboard tab
**Navigate through metrics:**
- Total Articles (point to number)
- Active Sources (mention 6 RSS feeds)
- Today's Articles
- Saved Drafts

**Say:**
> "The dashboard gives a real-time view of the entire system. We have 6 active RSS sources including OpenAI, TechCrunch, and The Verge. You can see we've fetched [X] articles total, with [Y] new ones today."

**Point to "Top Trending Articles" section:**
> "These are the top-scored articles based on our smart ranking algorithm that considers recency, source authority, and content quality."

---

### PART 3: Live Fetching Demo (2 minutes)
**Show:** Sidebar with buttons
**Do:** Click "🔄 Fetch Latest Articles"

**While it runs, explain:**
> "Let me fetch the latest articles in real-time. The system connects to 6 RSS feeds simultaneously. Each source is checked for articles published in the last 7 days. We use SSL certificate handling to work around Windows certificate issues."

**When complete:**
> "Great! We just fetched [X] new articles. Let's analyze them."

---

### PART 4: Trend Analysis (1 minute)
**Do:** Click "🧠 Analyze Trends"

**Say:**
> "The trend analyzer scores each article on three dimensions: Recency worth 40 points, Authority worth 30 points, and Content Quality worth 30 points. This ensures we surface the most relevant articles for the newsletter."

---

### PART 5: Newsletter Generation (3 minutes)
**Show:** Newsletter Generation section in sidebar

**Select:** Writing style (choose "Professional")

**Do:** Click "📝 Generate Newsletter Draft"

**While waiting:**
> "Now for the magic part. We're using Groq's LLM with llama-3.3-70b-versatile model to generate a newsletter draft. The AI selects the top 5 articles using round-robin source picking to ensure diversity."

**When generated, navigate to "Newsletter Drafts" tab:**

**Read a snippet:**
> "Here's our AI-generated draft. Notice how it includes an introduction, article summaries with links, and thoughtful commentary. This would typically take 2-3 hours to research and write manually."

**Show "Send via Email" button:**
> "Users can send this directly, or edit it first. The system tracks all sends for analytics."

---

### PART 6: Sources Management (1 minute)
**Navigate to:** "🔗 Sources" tab

**Show the list:**
> "Here are our 6 active RSS sources. Users can add new sources, edit existing ones, or deactivate sources they don't want. The system supports any valid RSS feed."

**Optional:** Click "Add New Source" to show the form

---

### PART 7: Style Trainer (1 minute)
**Navigate to:** "🎨 Style Trainer" tab

**Show the interface:**
> "This is a unique feature. Users can upload 20 or more of their past newsletters, and the system creates a personalized writing style profile. When generating drafts, the AI matches the user's tone and structure."

---

### PART 8: Analytics (1 minute)
**Navigate to:** "📈 Analytics" tab

**Show metrics:**
> "The analytics dashboard tracks email sends, open rates, click-through rates, and draft acceptance. This helps users understand what content resonates with their audience."

---

### PART 9: Automation (2 minutes)
**Show:** Terminal with scheduler test results (if you ran test_scheduler_demo.py)
OR
**Show:** `core/scheduler.py` code briefly

**Say:**
> "The system includes automated scheduling. Every day at 8 AM, it automatically fetches new articles, analyzes trends, generates a draft, and sends it via email. Users can also configure fetching every 6 hours and trend analysis every 12 hours."

**Show:** logs/creatorpulse.log (optional)
> "All activities are logged for debugging and monitoring."

---

### PART 10: Technical Stack (1 minute)
**Show:** requirements.txt or mention stack

**Say:**
> "The tech stack includes Python 3.12, Streamlit for the dashboard, Supabase as our PostgreSQL database, Groq for AI generation, and standard email SMTP for delivery. Everything is modular and maintainable."

---

### CLOSING (1 minute)
**Show:** Dashboard overview again

**Say:**
> "To summarize, CreatorPulse solves the newsletter curation problem by:
> 1. Automatically aggregating content from trusted RSS sources
> 2. Intelligently scoring and ranking articles
> 3. Generating publication-ready drafts with AI
> 4. Automating the entire workflow on a daily schedule
> 5. Tracking analytics to improve over time
>
> The result is a tool that saves 2+ hours per newsletter while maintaining quality and consistency. Thank you for watching!"

---

## 📝 Key Talking Points (Don't Forget!)

✅ **Problem-Solution Fit**
- Manual curation takes 2-3 hours
- CreatorPulse reduces this to under 20 minutes

✅ **Core Features**
- 6 RSS sources (extensible)
- Smart scoring algorithm (40% recency, 30% authority, 30% content)
- AI draft generation with Groq LLM
- Writing style training
- Automated scheduling
- Full analytics

✅ **Technical Highlights**
- Python 3.12, Streamlit, Supabase, Groq
- Production-ready error handling
- Comprehensive logging
- SSL certificate handling for Windows

✅ **Future Roadmap** (mention briefly)
- Twitter/X integration
- YouTube channels
- WhatsApp delivery
- Google Trends API

---

## ⚠️ Common Issues During Recording

**If fetching fails:**
> "Some RSS feeds may have temporary issues, but the system handles this gracefully and continues with available sources."

**If no new articles:**
> "We've already fetched recent articles, so no new ones are available right now. In production, this runs daily at 8 AM to capture fresh content."

**If draft generation is slow:**
> "The AI is processing multiple articles and generating thoughtful content. This typically takes 10-30 seconds."

**If SSL errors appear:**
> "These are handled automatically by our SSL certificate workaround for Windows systems."

---

## 🎬 Recording Tips

1. **Speak clearly and at moderate pace**
2. **Pause briefly between sections**
3. **Use your mouse to point at UI elements**
4. **Don't worry about small mistakes - keep going!**
5. **Show enthusiasm about the features**
6. **Keep it under 15 minutes total**
7. **End on a strong note about time savings**

---

## ✅ Final Checklist Before Submitting

- [ ] Video is 10-15 minutes long
- [ ] Audio is clear
- [ ] All 5 dashboard tabs shown
- [ ] Live demonstration of fetch/analyze/generate
- [ ] Mentioned time savings (2-3 hours → 20 min)
- [ ] Explained technical stack
- [ ] Showed automation/scheduling
- [ ] Professional tone maintained
- [ ] No personal information visible

---

**Good luck! You've built something impressive! 🚀**
