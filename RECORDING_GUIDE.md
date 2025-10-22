# 🚀 QUICK START GUIDE - Running CreatorPulse for Video Demo

## ⚡ PRE-RECORDING CHECKLIST (5 minutes before recording)

### 1. Start Fresh Terminal
```powershell
# Open PowerShell in project folder
cd C:\Users\vishw\OneDrive\Desktop\creatorpulse2

# Activate virtual environment
venv\Scripts\activate

# Verify you're in the right place
ls
```

### 2. Verify Environment Variables
```powershell
# Quick check that .env exists
Get-Content .env | Select-String "SUPABASE_URL"
```

**You should see:** Your Supabase URL printed
**If not:** Your .env file is missing - don't record yet!

### 3. Start Streamlit Dashboard
```powershell
# Start the app
streamlit run app.py
```

**Expected output:**
```
You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://192.168.x.x:8501
```

**Browser will auto-open to:** `http://localhost:8501`

### 4. Prepare Your Workspace

**Terminal Layout:**
- Terminal 1: Running Streamlit (keep this visible in background)
- Terminal 2: For running demo commands (open a second terminal)

**Browser:**
- Tab 1: Streamlit Dashboard at localhost:8501
- Close all other tabs!

**VS Code:**
- Open project folder: `C:\Users\vishw\OneDrive\Desktop\creatorpulse2`
- Have `core/` folder expanded in sidebar
- Have VIDEO_SCRIPT_5MIN.md open for reference

---

## 🎬 RECORDING FLOW - What to Show & In What Order

### PHASE 1: Project Structure (30 seconds)
**Show:** VS Code with folder structure

**Actions:**
1. Show project root with folders visible
2. Expand `core/` folder
3. Point to each file as you mention it:
   - fetcher.py
   - scorer.py
   - draft_generator.py
   - email_sender.py
   - scheduler.py
   - style_trainer.py

**Say the architecture script from VIDEO_SCRIPT_5MIN.md**

---

### PHASE 2: Code Walkthrough (2 minutes)

**For each module, do this:**
1. **Open the file** (double-click in VS Code)
2. **Scroll to the key function** (see line numbers below)
3. **Point at the screen** and explain (don't read line by line)
4. **Close file and move to next**

**Files & Line Numbers:**
- `core/fetcher.py` → Scroll to line 99 (`_fetch_source_optimized`)
- `core/scorer.py` → Scroll to line 52 (scoring constants)
- `core/draft_generator.py` → Scroll to line 245 (`_generate_with_llm`)
- `core/scheduler.py` → Scroll to line 36 (schedule setup)
- `core/email_sender.py` → Quick scroll, don't linger
- `core/style_trainer.py` → Quick scroll, don't linger

**Timing:** 20-25 seconds per module

---

### PHASE 3: Live Demo (1.5 minutes)

**Switch to:** Browser with Streamlit dashboard

#### Step 1: Dashboard Overview (15 sec)
**Show:** Main dashboard with metrics
**Say:** "Here's the dashboard showing 72 articles from 6 sources"

#### Step 2: Fetch Articles (20 sec)
**Action:** Click "🔄 Fetch Latest Articles" in sidebar
**While loading:** "Connecting to all 6 RSS feeds now..."
**Result:** Shows "Fetched X new articles!" or "No new articles"

#### Step 3: Navigate to Sources Tab (10 sec)
**Action:** Click "🔗 Sources" tab
**Show:** List of 6 sources
**Say:** "Here are our active RSS feeds - users can add any feed"

#### Step 4: Analyze Trends (15 sec)
**Action:** Click "🧠 Analyze Trends" button in sidebar
**While loading:** "Scoring articles with our algorithm..."
**Result:** Shows "Analyzed X articles!"

#### Step 5: Generate Newsletter (30 sec)
**Action:** 
1. Select "Professional" style in sidebar
2. Click "📝 Generate Newsletter Draft"
**While loading:** "AI is selecting top articles and writing the draft..."
**When complete:** Click "📝 Newsletter Drafts" tab
**Show:** The generated newsletter (scroll through it briefly)
**Say:** "This complete newsletter would normally take 2-3 hours to research and write"

#### Step 6: Quick Tour of Other Tabs (20 sec)
**Analytics Tab:** Click, show KPIs, mention tracking
**Style Trainer Tab:** Click, show upload interface

---

### PHASE 4: Technical Highlights (45 sec)

**Show:** Terminal or requirements.txt

**Option A - Show requirements.txt:**
```powershell
# In second terminal
Get-Content requirements.txt
```

**Option B - Show running logs:**
```powershell
# Show last 20 lines of log
Get-Content logs\creatorpulse.log -Tail 20
```

**Say the technical highlights from VIDEO_SCRIPT_5MIN.md**

---

### PHASE 5: Closing (30 sec)
**Show:** Dashboard overview again
**Say the closing remarks from VIDEO_SCRIPT_5MIN.md**

---

## 🎯 DEMO COMMANDS CHEAT SHEET

Keep this terminal window open during recording:

```powershell
# Terminal 2 - Demo Commands

# 1. Show project structure
ls

# 2. Show environment is active
where python
# Should show: ...\creatorpulse2\venv\Scripts\python.exe

# 3. Show logs (if time)
Get-Content logs\creatorpulse.log -Tail 20

# 4. Show requirements
Get-Content requirements.txt

# 5. Quick database check (optional)
python -c "from supabase import create_client; import os; from dotenv import load_dotenv; load_dotenv(); client = create_client(os.getenv('SUPABASE_URL'), os.getenv('SUPABASE_KEY')); print(f'Articles: {client.table(\"raw_articles\").select(\"id\", count=\"exact\").execute().count}')"
```

---

## ⚠️ TROUBLESHOOTING - If Something Goes Wrong During Demo

### If Streamlit won't start:
```powershell
# Kill any existing Streamlit processes
Get-Process | Where-Object {$_.ProcessName -like "*streamlit*"} | Stop-Process

# Try again
streamlit run app.py
```

### If "Fetch Articles" shows SSL errors:
**Say:** "We handle SSL certificate issues gracefully and continue with available sources"
**Then:** Click "Analyze Trends" anyway - it will work with existing articles

### If Newsletter generation fails:
**Say:** "Let me show you a previously generated draft"
**Then:** Navigate to Newsletter Drafts tab - there should be drafts from earlier

### If nothing is working:
**Stay calm!** Say:
> "I've demonstrated the working system earlier. Let me walk through the code architecture instead."

Then focus on code walkthrough and explain what WOULD happen.

---

## 📋 FINAL PRE-RECORDING CHECKLIST

**5 Minutes Before Recording:**
- [ ] Streamlit is running at localhost:8501
- [ ] Dashboard loads and shows data
- [ ] VS Code is open with core/ folder visible
- [ ] VIDEO_SCRIPT_5MIN.md is open for reference
- [ ] Second terminal is ready for commands
- [ ] All other browser tabs closed
- [ ] Microphone tested
- [ ] Desktop is clean (no embarrassing icons!)
- [ ] Notifications are OFF (Windows Focus Assist)

**Test Run (3 minutes):**
- [ ] Click "Fetch Articles" - works or gracefully fails
- [ ] Click "Analyze Trends" - works
- [ ] Click "Generate Newsletter" - works (this is most important!)
- [ ] Navigate between all 5 tabs - all load

**If all checks pass:** START RECORDING! 🎬

---

## 🎥 RECORDING SETUP

**Screen Recording Software Suggestions:**
- **OBS Studio** (free, professional)
- **Windows Game Bar** (built-in, press Win+G)
- **Loom** (easy, web-based)

**Resolution:** 1920x1080 if possible (1280x720 minimum)
**Frame Rate:** 30 FPS is fine
**Audio:** Make sure mic is close and clear

---

## 🚀 THE ACTUAL STARTUP SEQUENCE

**Open these in order:**

1. **PowerShell Terminal 1**
```powershell
cd C:\Users\vishw\OneDrive\Desktop\creatorpulse2
venv\Scripts\activate
streamlit run app.py
```
*(Leave this running)*

2. **PowerShell Terminal 2**
```powershell
cd C:\Users\vishw\OneDrive\Desktop\creatorpulse2
venv\Scripts\activate
```
*(Keep this ready for commands)*

3. **VS Code**
```powershell
code .
```
*(Opens project in VS Code)*

4. **Browser**
- Streamlit auto-opens at localhost:8501
- Close other tabs

**Total startup time: 1-2 minutes**

---

## ✅ YOU'RE READY WHEN:

✅ Streamlit dashboard shows data (articles, sources)
✅ VS Code shows project structure
✅ Both terminals are ready
✅ VIDEO_SCRIPT_5MIN.md is open
✅ You've done one quick test click-through

**NOW START RECORDING! 🎬**

---

## 💡 PRO TIPS

1. **Practice once without recording** - Get familiar with clicking through
2. **Don't panic on errors** - Explain gracefully and move on
3. **Keep energy high** - You built something cool!
4. **Time yourself** - Aim for 5-6 minutes total
5. **Smile!** - Confidence shows in your voice

---

**YOU'VE GOT THIS! 🚀**

Good luck with your video! The project is solid and ready to demo.
