# CreatorPulse: Product Brief

## Foreword

In today’s attention economy, **consistency and speed** are the currency of content creators.  
Creators and curators who share timely updates—without sacrificing quality—see exponential gains in reach, trust, and opportunities. Yet the research process remains stubbornly manual: hours spent scanning multiple sources, collecting insights, and shaping them into shareable formats.  
This *hidden workload* drains energy, throttles cadence, and leaves promising ideas stranded in browser tabs.

The impact extends beyond individuals. When curators stall, audiences lose timely insights, brands miss chances for authentic engagement, and entire knowledge niches remain underserved.

**CreatorPulse** addresses this bottleneck head-on. By aggregating trusted sources, surfacing emerging trends, and packaging them into ready-to-send newsletters, it returns stolen hours to creators—hours that can be reinvested in deeper work, community building, or simply rest.

The result: more consistent publishing, richer content, and a healthier ecosystem of ideas.

---

## 1. App Overview & Objectives

**CreatorPulse** is a daily feed curator and newsletter drafting tool.  
It delivers bundled insights, trend highlights, and a draft newsletter that users can quickly review and send via email.

### Launch Objectives

- ⏱ **Cut newsletter drafting time** from 2–3 hours to **< 20 minutes**  
- ✅ **Achieve ≥ 70% draft-acceptance rate** within 90 days  
- 📈 **Lift open rates and engagement** for at least 60% of active users  

---

## 2. Target Audience

| Persona | Key Need | Why They’ll Buy First |
|----------|-----------|----------------------|
| **Independent Creator / Curator** (Substack, Beehiiv, etc.) | Time savings; consistent curation; voice fidelity | Direct pain, quick ROI on consistency & engagement |
| **Agency / Brand Newsletter Manager** (handles multiple clients) | Scalable feed aggregation; usage-based billing | Reduces manual monitoring; cost aligns with output |

---

## 3. Jobs To Be Done

As a content curator (or an agency professional managing multiple newsletters), I want to:

- Aggregate insights from my chosen sources (handles, newsletters, YouTube channels)  
- Tap into emerging trends without scanning dozens of feeds manually  
- Receive a **voice-matched draft newsletter** that feels 70%+ “ready to send”  
- Review, tweak, and approve in **under 20 minutes**  
- Deliver the final draft via email, without complex dashboards  
- Track clear engagement analytics (opens, CTR) to prove ROI  

---

## 4. Core Features (MVP)

### ✅ Source Connections (IMPLEMENTED)
- ✅ **RSS Feed Aggregation** - Supports multiple RSS sources (OpenAI, TechCrunch, The Verge, Ars Technica, MIT Tech Review, AI News)
- ✅ **Source Management UI** - Add, edit, activate/deactivate sources via dashboard
- 🔮 Twitter handles / hashtags (Future v2+)
- 🔮 YouTube channels (Future v2+)

### ✅ Research & Trend Engine (IMPLEMENTED)
- ✅ **Smart Scoring Algorithm** - Articles scored on Recency (40%), Authority (30%), Content Quality (30%)
- ✅ **Automated Crawling** - Scheduled fetching every 6 hours
- ✅ **Trend Storage** - Top trending articles stored and tracked
- 🔮 Advanced spike detection (Future v2+)
- 🔮 Google Alerts/Trends API integration (Future v2+)  

### ✅ Writing Style Trainer (IMPLEMENTED)
- ✅ **Upload Training Documents** - Accepts 20+ past newsletters/posts
- ✅ **Style Profile Creation** - Generates personalized style profiles stored in database
- ✅ **Voice Matching** - Uses style profiles in draft generation for consistent tone
- ✅ **In-Context Learning** - Leverages Groq LLM with style examples

### ✅ Newsletter Draft Generator (IMPLEMENTED)
- ✅ **AI-Powered Generation** - Auto-drafted newsletter with Groq LLM (llama-3.3-70b-versatile)
- ✅ **Smart Article Selection** - Round-robin source picking ensures diversity
- ✅ **Curated Content** - Includes intro, article summaries, links, and commentary
- ✅ **Configurable Length** - Default 5 articles, customizable
- ✅ **Trend Highlights** - Top trending articles featured prominently

### ✅ Morning Delivery (IMPLEMENTED)
- ✅ **Automated Scheduling** - Daily 08:00 delivery via scheduler
- ✅ **Email Delivery** - SMTP integration (MailerSend/SendGrid)
- ✅ **Draft Preview** - Review before sending via dashboard
- 🔮 WhatsApp delivery (Future v2+)

### ✅ Feedback Loop (IMPLEMENTED)
- ✅ **Draft Reviews** - Track acceptance/rejection of drafts
- ✅ **Analytics Tracking** - Records email sends, opens, clicks
- ✅ **Engagement Metrics** - Dashboard shows KPIs and trends
- ✅ **Continuous Improvement** - Feedback informs future generations

### ✅ Responsive Web Dashboard (IMPLEMENTED)
- ✅ **Full Streamlit App** - 5 main sections (Dashboard, Drafts, Analytics, Sources, Style Trainer)
- ✅ **Source Management** - Add/edit/delete RSS sources
- ✅ **Usage Analytics** - View opens, clicks, engagement rates
- ✅ **Draft History** - Browse and resend past drafts
- ✅ **Real-time Stats** - Article counts, source status, today's activity

---

## 5. Success Metrics (KPIs)

| Metric | Target (90 days) |
|---------|------------------|
| Avg. review time per accepted draft | ≤ 20 min |
| Draft acceptance rate | ≥ 70% |
| Median engagement uplift (open rates/CTR) | ≥ 2× baseline |

---

## 6. Potential Challenges & Mitigations

| Risk | Mitigation |
|------|-------------|
| API rate limits (Twitter/YouTube/newsletters) | Caching, delta crawls, back-off queues |
| Voice mismatch edges | Human-in-loop feedback + quick retrain path |
| Trend false positives | Ensemble detection + manual override flag |
| Email deliverability issues | Verified sender domains, batch sending |

---

## 7. Technology Stack

### Backend
- **Python 3.12** - Core language
- **Supabase (PostgreSQL)** - Database and real-time backend
- **Groq API** - LLM for draft generation (llama-3.3-70b-versatile)
- **Feedparser** - RSS feed parsing
- **Schedule** - Task automation and scheduling

### Frontend
- **Streamlit** - Interactive web dashboard
- **Pandas** - Data analysis and display

### Infrastructure
- **SMTP Email** - MailerSend/SendGrid integration
- **dotenv** - Environment configuration
- **Logging** - Comprehensive error tracking

## 8. Future Expansion (v2+)

- 🔮 Twitter/X handles and hashtag monitoring
- 🔮 YouTube channel integration
- 🔮 WhatsApp delivery option
- 🔮 Google Trends & Alerts API integration
- 🔮 Advanced spike detection algorithms
- 🔮 Firecrawl for dynamic content scraping
- 🔮 Auto-scheduler for newsletter send (Beehiiv/Substack API)
- 🔮 Multi-language draft generation
- 🔮 Browser extension for in-context content clipping
- 🔮 Connect to social media (X/LinkedIn) for drafting and publishing posts  

---

### 📘 Document Index
- Foreword  
- 1. App Overview & Objectives  
- 2. Target Audience  
- 3. Jobs To Be Done  
- 4. Core Features (MVP)  
- 5. Success Metrics (KPIs)  
- 6. Potential Challenges & Mitigations  
- 7. Future Expansion (v2+)
