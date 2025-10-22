# app.py
import streamlit as st
import pandas as pd
from supabase import create_client
import os
from dotenv import load_dotenv
from datetime import datetime, timedelta
import sys
import os
from core.email_sender import EmailSender
from core.style_trainer import StyleTrainer
from core.feedback import record_draft_review
from core.analytics import recorder as analytics_recorder

# Add the project root to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.draft_generator import NewsletterGenerator
from core.fetcher import run_fetcher
from core.scorer import TrendScorer

# Page configuration
st.set_page_config(
    page_title="CreatorPulse Dashboard",
    page_icon="📰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize Supabase connection
@st.cache_resource
def init_connection():
    load_dotenv()
    return create_client(
        os.getenv('SUPABASE_URL'),
        os.getenv('SUPABASE_KEY')
    )

supabase = init_connection()

def main():
    st.title("📰 CreatorPulse Dashboard")
    st.caption("Your AI-powered newsletter curation assistant")
    
    # Sidebar actions
    st.sidebar.header("Quick Actions")
    
    if st.sidebar.button("🔄 Fetch Latest Articles", use_container_width=True):
        with st.spinner("Fetching latest articles from RSS feeds..."):
            new_articles = run_fetcher()
            if new_articles:
                st.sidebar.success(f"Fetched {new_articles} new articles!")
            else:
                st.sidebar.info("No new articles found.")
    
    if st.sidebar.button("🧠 Analyze Trends", use_container_width=True):
        with st.spinner("Analyzing trends and scoring articles..."):
            scorer = TrendScorer()
            trends = scorer.score_all_articles()
            if trends:
                st.sidebar.success(f"Analyzed {len(trends)} articles!")
            else:
                st.sidebar.info("No articles to analyze.")
    
    # Newsletter generation in sidebar
    st.sidebar.header("Newsletter Generation")
    user_style = st.sidebar.selectbox(
        "Writing Style",
        ["professional", "casual", "technical", "conversational"],
        help="Choose the tone for your newsletter"
    )
    
    # Allow optional style profile selection
    style_profile_id = st.sidebar.text_input("Style Profile ID (optional)", 
                                          value="", 
                                          key="style_profile_id",
                                          help="Enter a style profile ID to use your trained writing style")
    
    if st.sidebar.button("📝 Generate Newsletter Draft", use_container_width=True, type="primary"):
        with st.spinner("Generating newsletter draft with AI..."):
            generator = NewsletterGenerator()
            style_profile_id = style_profile_id.strip() if style_profile_id else None
            draft_content = generator.generate_draft(user_style=user_style, style_profile_id=style_profile_id)
            
            if draft_content and "No articles available" not in draft_content:
                st.sidebar.success("Newsletter draft generated!")
                # Store the draft in session state to display it
                st.session_state.current_draft = draft_content
                st.session_state.draft_generated = True
                st.session_state.draft_generated_at = datetime.now().isoformat()
            else:
                st.sidebar.error("Failed to generate draft. Check if you have articles.")
    
    # Main content area with all tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs(["📊 Dashboard", "📝 Newsletter Drafts", "📈 Analytics", "🔗 Sources", "🎨 Style Trainer"])
    
    with tab1:
        display_dashboard()
    
    with tab2:
        display_newsletter_drafts()
    
    with tab3:
        display_analytics()

    with tab4:
        display_source_management()

    with tab5:
        display_style_trainer()

def display_dashboard():
    """Display main dashboard with articles and trends"""
    st.subheader("Latest Activity")
    
    # System stats
    col1, col2, col3, col4 = st.columns(4)
    
    # Get total articles count
    articles_response = supabase.table('raw_articles').select('id', count='exact').execute()
    total_articles = articles_response.count or 0
    
    # Get total sources count
    sources_response = supabase.table('sources').select('id', count='exact').eq('is_active', True).execute()
    total_sources = sources_response.count or 0
    
    # Get today's articles count
    today = datetime.now().date()
    today_articles_response = supabase.table('raw_articles') \
        .select('id', count='exact') \
        .gte('fetched_at', today.isoformat()) \
        .execute()
    today_articles = today_articles_response.count or 0
    
    # Get drafts count
    drafts_response = supabase.table('drafts').select('id', count='exact').execute()
    total_drafts = drafts_response.count or 0
    
    with col1:
        st.metric("Total Articles", total_articles)
    
    with col2:
        st.metric("Active Sources", total_sources)
    
    with col3:
        st.metric("Today's Articles", today_articles)
    
    with col4:
        st.metric("Saved Drafts", total_drafts)
    
    # Two columns for articles and trends
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📈 Top Trending Articles")
        display_top_articles()
    
    with col2:
        st.subheader("🚀 Recent Activity")
        display_recent_activity()

def display_top_articles():
    """Display top-scored articles"""
    try:
        # Get top articles from trends table with articles and source info
        response = supabase.table('trends') \
            .select('*, raw_articles!inner(*, sources(name))') \
            .order('score', desc=True) \
            .limit(10) \
            .execute()
        
        articles = [trend['raw_articles'] for trend in response.data]
        
        if not articles:
            st.info("No articles found. Fetch some articles first!")
            return
        
        for i, article in enumerate(articles[:5], 1):
            with st.container():
                st.write(f"**{i}. {article['title']}**")
                st.caption(f"Source: {article['sources']['name']} • {article['published_at'][:10] if article['published_at'] else 'Unknown date'}")
                
                if article['content']:
                    preview = article['content'][:100] + "..." if len(article['content']) > 100 else article['content']
                    st.write(preview)
                
                col1, col2 = st.columns([3, 1])
                with col2:
                    st.link_button("Read", article['url'])
                
                st.divider()
                
    except Exception as e:
        st.error(f"Error loading articles: {e}")

def display_recent_activity():
    """Display recent system activity"""
    try:
        # Recent articles
        recent_articles = supabase.table('raw_articles') \
            .select('*, sources(name)') \
            .order('fetched_at', desc=True) \
            .limit(5) \
            .execute()
        
        st.write("**Latest Articles:**")
        for article in recent_articles.data:
            st.write(f"🆕 **{article['title']}**")
            st.caption(f"From {article['sources']['name']}")
        
        st.divider()
        
        # Recent drafts
        recent_drafts = supabase.table('drafts') \
            .select('*') \
            .order('generated_at', desc=True) \
            .limit(3) \
            .execute()
        
        st.write("**Recent Drafts:**")
        for draft in recent_drafts.data:
            st.write(f"📝 Draft from {draft['generated_at'][:16]}")
            st.caption(f"Status: {draft.get('status', 'draft')}")
            
    except Exception as e:
        st.info("No recent activity to display")

def display_newsletter_drafts():
    """Clean drafts management with send functionality"""
    # Show current draft if just generated
    if hasattr(st.session_state, 'draft_generated') and st.session_state.draft_generated:
        st.subheader("New Draft")
        # Editable textarea for the generated draft
        edit_key = "current_draft_edit"
        if edit_key not in st.session_state:
            st.session_state[edit_key] = st.session_state.current_draft

        draft_text = st.text_area("Edit Draft", value=st.session_state.get(edit_key, ''), height=400, key=edit_key)

        col1, col2, col3 = st.columns(3)
        with col1:
            st.download_button(
                "📥 Download",
                draft_text,
                file_name=f"newsletter_{datetime.now().strftime('%Y%m%d')}.md"
            )
        with col2:
            # Send newsletter button
            subject = st.text_input("Email Subject", 
                                   value=extract_subject(st.session_state.current_draft),
                                   key="new_draft_subject")
            if st.button("📤 Send Newsletter", use_container_width=True):
                # Use edited content when sending
                edited_content = st.session_state.get(edit_key, draft_text)
                with st.spinner("Sending newsletter..."):
                    try:
                        sender = EmailSender()
                        sent_count = sender.send_newsletter(
                            edited_content,
                            subject
                        )
                        st.success(f"Newsletter sent to {sent_count} subscribers!")
                        # Optionally, save the finalized draft to DB
                        try:
                            save_draft_to_db(edited_content)
                        except Exception:
                            pass
                    except Exception as e:
                        st.error(f"Failed to send: {e}")
        with col2:
            # Save draft button
            if st.button("💾 Save Draft", key="save_current_draft"):
                edited_content = st.session_state.get(edit_key, draft_text)
                try:
                    save_draft_to_db(edited_content)
                    st.success("Draft saved successfully")
                    # Reset session state to reflect saved draft
                    st.session_state.draft_generated = False
                except Exception as e:
                    st.error(f"Failed to save draft: {e}")
        # Feedback buttons for the new draft
        with st.expander("Review / Feedback"):
            col_ok, col_not = st.columns(2)
            with col_ok:
                if st.button("👍 Accept as-is"):
                    # record accepted review
                    gen_at = st.session_state.get('draft_generated_at')
                    review_time = None
                    try:
                        from datetime import datetime as _dt
                        if gen_at:
                            review_time = (_dt.utcnow() - _dt.fromisoformat(gen_at)).total_seconds()
                    except Exception:
                        review_time = None

                    record_draft_review(None, user_id=os.getenv('CP_USER_ID'), accepted=True, review_time_seconds=review_time)
                    st.success("Recorded acceptance")
            with col_not:
                if st.button("👎 Needs edits"):
                    gen_at = st.session_state.get('draft_generated_at')
                    review_time = None
                    try:
                        from datetime import datetime as _dt
                        if gen_at:
                            review_time = (_dt.utcnow() - _dt.fromisoformat(gen_at)).total_seconds()
                    except Exception:
                        review_time = None

                    record_draft_review(None, user_id=os.getenv('CP_USER_ID'), accepted=False, review_time_seconds=review_time)
                    st.info("Recorded rejection")
        with col3:
            if st.button("🔄 New Draft"):
                st.session_state.draft_generated = False
                st.rerun()
        
        st.divider()
    
    # Show saved drafts with send options
    st.subheader("Saved Drafts")
    try:
        drafts = supabase.table('drafts').select('*').order('generated_at', desc=True).execute().data
        
        if drafts:
            for draft in drafts:
                with st.expander(f"Draft - {draft['generated_at'][:16]}"):
                    edit_key = f"edit_{draft['id']}"
                    if edit_key not in st.session_state:
                        st.session_state[edit_key] = draft['content']

                    edited = st.text_area("Edit Draft", value=st.session_state.get(edit_key, ''), height=300, key=edit_key)

                    col1, col2 = st.columns(2)
                    with col1:
                        st.download_button(
                            "📥 Download",
                            edited,
                            file_name=f"draft_{draft['generated_at'][:10]}.md",
                            key=f"dl_{draft['id']}"
                        )
                        if st.button("💾 Save Changes", key=f"save_{draft['id']}"):
                            try:
                                supabase.table('drafts').update({'content': edited, 'updated_at': datetime.now().isoformat()}).eq('id', draft['id']).execute()
                                st.success("Draft updated")
                            except Exception as e:
                                st.error(f"Failed to update draft: {e}")
                    with col2:
                        subject = st.text_input("Subject", 
                                              value=extract_subject(edited),
                                              key=f"subj_{draft['id']}")
                        if st.button("📤 Send", key=f"send_{draft['id']}"):
                            with st.spinner("Sending..."):
                                try:
                                    sender = EmailSender()
                                    sent_count = sender.send_newsletter(edited, subject)
                                    st.success(f"Sent to {sent_count} subscribers!")
                                except Exception as e:
                                    st.error(f"Send failed: {e}")
                    # Feedback buttons for saved draft
                    with st.container():
                        col_ok, col_not = st.columns([1,1])
                        with col_ok:
                            if st.button("👍", key=f"ok_{draft['id']}"):
                                record_draft_review(draft['id'], user_id=os.getenv('CP_USER_ID'), accepted=True, review_time_seconds=None)
                                st.success("Recorded acceptance")
                        with col_not:
                            if st.button("👎", key=f"nok_{draft['id']}"):
                                record_draft_review(draft['id'], user_id=os.getenv('CP_USER_ID'), accepted=False, review_time_seconds=None)
                                st.info("Recorded rejection")
        else:
            st.info("No saved drafts")
            
    except Exception as e:
        st.info("No drafts available")

def display_analytics():
    """Display newsletter performance analytics"""
    st.subheader("📈 Newsletter Analytics")
    
    # Time range selector
    time_range = st.selectbox(
        "Time Range",
        [7, 14, 30, 90],
        format_func=lambda x: f"Last {x} days",
        index=2  # Default to 30 days
    )
    
    if st.button("🔄 Refresh Analytics", key="refresh_analytics", use_container_width=True):
        st.rerun()
    
    try:
        # Get comprehensive KPIs
        kpis = analytics_recorder.get_kpis(days_back=time_range)
        
        # Content Generation Stats
        st.subheader("📊 Content Generation")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric(
                "Drafts Generated", 
                kpis.get('drafts_generated', 0),
                help="Total number of newsletter drafts generated"
            )
        with col2:
            st.metric(
                "Avg Review Time", 
                f"{kpis.get('avg_review_time_seconds', 0):.1f}s" if kpis.get('avg_review_time_seconds') else 'N/A',
                help="Average time spent reviewing drafts"
            )
        with col3:
            st.metric(
                "Acceptance Rate", 
                f"{kpis.get('draft_acceptance_rate_pct', 0):.1f}%" if kpis.get('draft_acceptance_rate_pct') else 'N/A',
                help="Percentage of drafts accepted without edits"
            )
        with col4:
            st.metric(
                "Review Events", 
                kpis.get('total_review_events', 0),
                help="Total number of draft reviews"
            )
        
        # Delivery Stats
        st.subheader("📧 Newsletter Delivery")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric(
                "Newsletters Sent",
                kpis.get('total_newsletters', 0),
                help="Total newsletters delivered"
            )
        with col2:
            st.metric(
                "Total Emails",
                kpis.get('total_emails_sent', 0),
                help="Total individual emails delivered"
            )
        with col3:
            st.metric(
                "Active Subscribers",
                kpis.get('total_subscribers', 0),
                delta=f"+{kpis.get('new_subscribers', 0)}",
                help="Current active subscribers (with new subscribers this period)"
            )
        with col4:
            growth = kpis.get('subscriber_growth', 0) * 100
            st.metric(
                "Subscriber Growth",
                f"{growth:.1f}%" if growth else 'N/A',
                help="Subscriber growth rate this period"
            )
        
        # Top Performing Content
        st.subheader("🎯 Top Performing Content")
        top_articles = kpis.get('top_articles', [])
        if top_articles:
            total_usage = kpis.get('total_article_usage', 0) or 0
            for article in top_articles:
                with st.container():
                    col1, col2, col3 = st.columns([3, 1, 1])
                    with col1:
                        st.write(f"**{article['title']}**")
                        st.caption(f"Source: {article['source']}")
                    with col2:
                        # Show inclusions (count only)
                        st.metric("Inclusions", article.get('usage_count', 0))
                    with col3:
                        st.link_button("Read", article['url'])
        else:
            st.info("No content performance data available yet. Generate some newsletters to see analytics.")
            
    except Exception as e:
        st.error(f"Error loading analytics: {str(e)}")
        st.info("Send/generate some newsletters first to see analytics data!")
        
        # Trending Topics from Trends Table
        st.subheader("🔥 Current Trends")
        try:
            trends_response = supabase.table('trends') \
                .select('*, raw_articles(title, url), raw_articles(sources(name))') \
                .order('rank') \
                .execute()
            
            trends = trends_response.data
            if trends:
                for trend in trends:
                    col1, col2, col3 = st.columns([3, 1, 1])
                    with col1:
                        if trend.get('raw_articles'):
                            st.write(f"**{trend['rank']}. {trend['raw_articles']['title']}**")
                            st.caption(f"Trend: {trend['trending_topic']} • Score: {trend['score']}")
                        else:
                            st.write(f"**{trend['rank']}. {trend['trending_topic']}**")
                            st.caption(f"Score: {trend['score']}")
                    with col2:
                        if trend.get('raw_articles') and trend['raw_articles'].get('url'):
                            st.link_button("Read", trend['raw_articles']['url'])
                    with col3:
                        st.metric("Rank", trend['rank'])
                    st.divider()
            else:
                st.info("No trends data available. Generate a newsletter first!")
                
        except Exception as e:
            st.info("Trends data not available yet")
            
    except Exception as e:
        st.error(f"Error loading analytics: {e}")
        st.info("Send/generate some newsletters first to see analytics data!")


def display_style_trainer():
    """UI for uploading/pasting 20+ past newsletters/posts to create a style profile."""
    st.subheader("🎨 Writing Style Trainer")
    st.write("Train your AI to match your writing style by providing at least 20 examples of your past content.")
    
    # Create two columns
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.write("### 1. Provide Your Content")
        st.write("Upload files or paste your content below. Each piece should be a complete newsletter/post.")
        
        uploaded = st.file_uploader("📁 Upload text files (multiple)", type=['txt', 'csv'], accept_multiple_files=True)
        paste = st.text_area("📝 Or paste content here", 
                            help="Separate multiple posts with a line containing three dashes (---)",
                            height=200,
                            placeholder="Paste your newsletter content here...\n\n---\n\nNext newsletter content here...")

    with col2:
        st.write("### 2. Style Profile Details")
        profile_name = st.text_input("Profile Name", 
                                   value="My Newsletter Style",
                                   help="Give this writing style a memorable name (e.g., 'Technical Newsletter', 'Casual Weekly')")
        
        st.write("### Quick Tips")
        st.info("• Each file or section should be a complete post\n"
                "• More examples = better style matching\n"
                "• Include variety in topics but consistent in style\n"
                "• Minimum 20 examples required")

    docs = []
    # Extract texts from uploaded files
    if uploaded:
        for f in uploaded:
            try:
                raw = f.read()
                if isinstance(raw, bytes):
                    raw = raw.decode('utf-8', errors='ignore')
                # Split by double newlines to get multiple posts if present
                parts = [p.strip() for p in raw.split('\n\n') if p.strip()]
                docs.extend(parts)
            except Exception as e:
                st.warning(f"Failed to read {f.name}: {e}")

    if paste:
        parts = [p.strip() for p in paste.split('\n---\n') if p.strip()]
        docs.extend(parts)

    # Progress indicator and action section
    doc_count = len(docs)
    progress = min(doc_count/20, 1.0)
    
    st.write("### 3. Create Your Style Profile")
    col1, col2 = st.columns([2, 1])
    with col1:
        st.progress(progress, text=f"Documents collected: {doc_count}/20+ required")
    with col2:
        if doc_count >= 20:
            st.success(f"✅ Ready to train!")
        else:
            remaining = 20 - doc_count
            st.warning(f"Need {remaining} more")
    
    # Always show the button, but disable it if not enough documents
    train_button = st.button(
        "🎨 Train on Your Writing Style", 
        type="primary", 
        use_container_width=True,
        disabled=doc_count < 20,
        help="Upload or paste at least 20 documents to enable training"
    )
    
    if train_button:
        with st.spinner("Processing documents and creating style profile..."):
            try:
                trainer = StyleTrainer()
                user_id = os.getenv('CP_USER_ID') or 'local_user'
                profile_id, style_prompt = trainer.create_style_profile(
                    user_id, 
                    docs, 
                    profile_name=profile_name
                )
                
                if profile_id:
                    st.success(f"✨ Style profile created successfully! Profile ID: {profile_id}")
                    
                    # Show details in an expander
                    with st.expander("View Style Profile Details"):
                        st.write("### Generated Style Analysis")
                        st.code(style_prompt)
                        st.write("### How to Use")
                        st.info("Copy this Profile ID: `" + str(profile_id) + "`\n\n"
                               "Paste it in the 'Style Profile ID' field when generating newsletters "
                               "to apply this writing style.")
                else:
                    st.info("Profile analysis complete but could not be saved to database. "
                           "You can still use the style prompt below:")
                    st.code(style_prompt)
            except Exception as e:
                st.error(f"Failed to create style profile: {str(e)}")
                    
    else:
        remaining = 20 - doc_count
        st.warning(f"Need {remaining} more example{'s' if remaining != 1 else ''} "
                  f"to create a reliable style profile.")


def extract_subject(content):
    """Extract subject from draft content"""
    lines = content.split('\n')
    for line in lines:
        if line.strip().startswith('Subject:') or line.strip().startswith('# '):
            return line.replace('Subject:', '').replace('#', '').strip()
    return f"CreatorPulse Newsletter - {datetime.now().strftime('%B %d, %Y')}"

def save_draft_to_db(content):
    """Save draft to database"""
    try:
        draft_data = {
            'content': content,
            'generated_at': datetime.now().isoformat(),
            'status': 'saved'
        }
        supabase.table('drafts').insert(draft_data).execute()
        st.success("Draft saved successfully!")
    except Exception as e:
        st.error(f"Failed to save draft: {e}")

def delete_draft(draft_id):
    """Delete a draft from database"""
    try:
        supabase.table('drafts').delete().eq('id', draft_id).execute()
        st.success("Draft deleted!")
    except Exception as e:
        st.error(f"Failed to delete draft: {e}")

def display_source_management():
    """Display source management UI"""
    st.subheader("🔗 Content Source Management")
    
    # Add new source form
    with st.expander("➕ Add New Source", expanded=False):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Source Name", placeholder="e.g., TechCrunch")
            url = st.text_input("Website URL", placeholder="https://techcrunch.com")
        with col2:
            rss_url = st.text_input("RSS Feed URL", placeholder="https://techcrunch.com/feed")
            category = st.selectbox("Category", ["AI", "Tech News", "Business", "Development", "Other"])
        
        if st.button("Add Source", use_container_width=True):
            if name and url and rss_url:
                try:
                    add_new_source(name, url, rss_url, category)
                    st.success(f"Added {name} successfully!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Failed to add source: {e}")
            else:
                st.warning("Please fill in all required fields")
    
    # Source list and management
    st.subheader("Active Sources")
    
    try:
        # Get all sources with their last fetch time and article counts
        sources = supabase.table('sources').select('*').execute().data
        
        for source in sources:
            with st.container():
                col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
                
                with col1:
                    st.write(f"**{source['name']}**")
                    st.caption(f"Category: {source['category']}")
                    if source.get('description'):
                        st.write(source['description'])
                
                with col2:
                    # Get article count for this source
                    try:
                        articles = supabase.table('raw_articles').select('id', count='exact').eq('source_id', source['id']).execute()
                        article_count = articles.count if articles else 0
                        st.metric("Articles", article_count)
                    except:
                        st.metric("Articles", "N/A")
                
                with col3:
                    active = source.get('is_active', True)
                    if st.toggle("Active", value=active, key=f"toggle_{source['id']}"):
                        if not active:  # Was inactive, now active
                            supabase.table('sources').update({'is_active': True}).eq('id', source['id']).execute()
                            st.success("Source activated")
                    else:
                        if active:  # Was active, now inactive
                            supabase.table('sources').update({'is_active': False}).eq('id', source['id']).execute()
                            st.info("Source deactivated")
                
                with col4:
                    if st.button("🔄 Fetch", key=f"fetch_{source['id']}", use_container_width=True):
                        with st.spinner("Fetching articles..."):
                            try:
                                from core.fetcher import RSSFetcher
                                fetcher = RSSFetcher()
                                new_count = fetcher._fetch_source_optimized(source, datetime.now() - timedelta(days=7))
                                st.success(f"Fetched {new_count} new articles!")
                            except Exception as e:
                                st.error(f"Fetch failed: {str(e)}")
                
                # Source details expander
                with st.expander("Source Details", expanded=False):
                    st.write("**Website:** " + source['url'])
                    st.write("**RSS Feed:** " + source['rss_feed_url'])
                    st.write("**Last Updated:** " + (source.get('updated_at', 'Never') or 'Never'))
                    
                    # Delete source button (with confirmation)
                    if st.button("🗑️ Delete Source", key=f"del_{source['id']}", type="primary"):
                        if st.button("⚠️ Confirm Delete", key=f"confirm_del_{source['id']}", type="primary"):
                            try:
                                supabase.table('sources').delete().eq('id', source['id']).execute()
                                st.success("Source deleted!")
                                st.rerun()
                            except Exception as e:
                                st.error(f"Failed to delete: {e}")
                
                st.divider()
                
    except Exception as e:
        st.error(f"Error loading sources: {e}")
        st.info("Make sure your database is properly configured")

def add_new_source(name, url, rss_url, category):
    """Add new source to database"""
    try:
        source_data = {
            'name': name,
            'url': url,
            'rss_feed_url': rss_url,
            'category': category,
            'is_active': True,
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat()
        }
        supabase.table('sources').insert(source_data).execute()
    except Exception as e:
        st.error(f"Failed to add source: {e}")

if __name__ == "__main__":
    main()