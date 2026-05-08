"""
InboxIQ - AI-style Inbox Assistant
Powered by local rule-based NLP. No API keys required.
"""

import streamlit as st
import os
import json
import sys

# ─────────────────────────────────────────────
# PAGE CONFIG — must be first Streamlit call
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="InboxIQ — Smart Inbox Assistant",
    page_icon="📬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Add project root to path
sys.path.insert(0, os.path.dirname(__file__))

from modules.email_fetcher import fetch_emails
from modules.email_processor import process_emails
from modules.local_analyzer import analyze_emails, get_analytics
from modules.explain_email import generate_explanation
from modules.ui_components import (
    render_email_card,
    render_email_detail,
    render_analytics_charts,
    render_metric_card,
    CATEGORY_ICONS,
    PRIORITY_ICONS,
    CATEGORY_COLORS,
    PRIORITY_COLORS,
)
from utils.helpers import load_demo_emails
from utils.validators import validate_email, validate_app_password, validate_email_count


# ─────────────────────────────────────────────
# LOAD CSS
# ─────────────────────────────────────────────
def load_css():
    css_path = os.path.join(os.path.dirname(__file__), "assets", "styles.css")
    try:
        with open(css_path, "r") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    except FileNotFoundError:
        pass

load_css()


# ─────────────────────────────────────────────
# SESSION STATE INITIALIZATION
# ─────────────────────────────────────────────
def init_session():
    defaults = {
        "logged_in": False,
        "demo_mode": False,
        "analyzed_emails": [],
        "analytics": {},
        "selected_email_idx": None,
        "current_view": "inbox",  # inbox | analytics | detail
        "filter_category": "All",
        "filter_priority": "All",
        "search_query": "",
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val

init_session()


# ─────────────────────────────────────────────
# GLOBAL STYLES INJECTION
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'Outfit', sans-serif !important;
}
.stApp {
    background: #050510 !important;
}
section[data-testid="stSidebar"] {
    background: #08081a !important;
    border-right: 1px solid #1a1a33;
}
.stButton > button {
    background: linear-gradient(135deg, #6C63FF 0%, #9B59B6 100%) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-family: 'Outfit', sans-serif !important;
    letter-spacing: 0.3px;
    padding: 0.5rem 1.2rem !important;
    transition: all 0.2s !important;
}
.stButton > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 20px rgba(108,99,255,0.5) !important;
}
.stTextInput input, .stNumberInput input {
    background: #0d0d1a !important;
    border: 1px solid #2a2a44 !important;
    color: #e0e0ff !important;
    border-radius: 10px !important;
}
.stSelectbox > div > div {
    background: #0d0d1a !important;
    border: 1px solid #2a2a44 !important;
    color: #e0e0ff !important;
}
h1, h2, h3, h4, h5 {
    color: #e0e0ff !important;
}
p, li, label {
    color: #a0a0cc !important;
}
.stTabs [data-baseweb="tab-list"] {
    background: #0d0d1a;
    border-radius: 12px;
    padding: 4px;
    gap: 4px;
    border: 1px solid #1a1a33;
}
.stTabs [data-baseweb="tab"] {
    color: #8080aa;
    border-radius: 8px;
    font-weight: 500;
}
.stTabs [aria-selected="true"] {
    background: #6C63FF !important;
    color: white !important;
}
div[data-testid="stMetric"] {
    background: #0d0d1a;
    border: 1px solid #1a1a33;
    border-radius: 12px;
    padding: 12px;
}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# LOGIN PAGE
# ─────────────────────────────────────────────
def render_login_page():
    # Hero section
    st.markdown("""
    <div style="text-align: center; padding: 40px 20px 20px 20px;">
        <div style="font-size: 3.5rem; margin-bottom: 10px;">📬</div>
        <h1 style="font-size: 2.8rem; font-weight: 800; background: linear-gradient(135deg, #6C63FF, #a78bfa, #60a5fa); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin: 0;">
            InboxIQ
        </h1>
        <p style="color: #7070aa; font-size: 1.1rem; margin-top: 8px; margin-bottom: 0;">
            Your AI-powered inbox assistant — no API keys, works offline
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Feature pills
    st.markdown("""
    <div style="display: flex; justify-content: center; gap: 10px; flex-wrap: wrap; margin: 20px 0 30px 0;">
        <span style="background:#6C63FF22;color:#a78bfa;border:1px solid #6C63FF44;padding:5px 14px;border-radius:20px;font-size:0.8rem;">🧠 Smart Categorization</span>
        <span style="background:#EF444422;color:#fca5a5;border:1px solid #EF444444;padding:5px 14px;border-radius:20px;font-size:0.8rem;">🔥 Urgency Detection</span>
        <span style="background:#10B98122;color:#6ee7b7;border:1px solid #10B98144;padding:5px 14px;border-radius:20px;font-size:0.8rem;">💡 Plain English Summaries</span>
        <span style="background:#F59E0B22;color:#fcd34d;border:1px solid #F59E0B44;padding:5px 14px;border-radius:20px;font-size:0.8rem;">🔒 No Data Stored</span>
    </div>
    """, unsafe_allow_html=True)

    # Login form
    col_left, col_center, col_right = st.columns([1, 2, 1])

    with col_center:
        st.markdown("""
        <div style="background: #0d0d1a; border: 1px solid #1a1a33; border-radius: 16px; padding: 32px;">
        """, unsafe_allow_html=True)

        st.markdown("### 🔐 Connect Your Gmail")

        st.markdown("""
        <div style="background:#6C63FF15;border:1px solid #6C63FF33;border-radius:10px;padding:12px 16px;margin-bottom:20px;">
            <p style="color:#a78bfa;font-size:0.82rem;margin:0;">
                🔒 <strong>Privacy First:</strong> Your credentials are used only for IMAP access 
                to fetch emails and are <strong>never stored, logged, or transmitted</strong> to any server.
                Everything runs locally on your machine.
            </p>
        </div>
        """, unsafe_allow_html=True)

        gmail_address = st.text_input(
            "Gmail Address",
            placeholder="you@gmail.com",
            help="Your Gmail email address"
        )

        app_password = st.text_input(
            "Gmail App Password",
            type="password",
            placeholder="xxxx xxxx xxxx xxxx",
            help="Generate at: Google Account → Security → 2-Step Verification → App Passwords"
        )

        num_emails = st.number_input(
            "Emails to Fetch",
            min_value=5,
            max_value=100,
            value=20,
            step=5,
            help="Number of recent emails to analyze"
        )

        with st.expander("❓ How to get a Gmail App Password"):
            st.markdown("""
            1. Go to [myaccount.google.com](https://myaccount.google.com)
            2. Navigate to **Security** → **2-Step Verification** (enable if not already)
            3. Scroll down to **App Passwords**
            4. Select app: **Mail**, device: **Other** → Type "InboxIQ"
            5. Copy the 16-character password and paste it above
            
            *Note: Your regular Gmail password will NOT work here.*
            """)

        col_btn1, col_btn2 = st.columns(2)

        with col_btn1:
            connect_clicked = st.button("🚀 Connect Gmail", use_container_width=True)

        with col_btn2:
            demo_clicked = st.button("🎮 Try Demo Mode", use_container_width=True)

        st.markdown("</div>", unsafe_allow_html=True)

        # Handle Demo Mode
        if demo_clicked:
            with st.spinner("Loading demo emails..."):
                try:
                    raw_emails = load_demo_emails()
                    if not raw_emails:
                        st.error("Could not load demo emails. Please check the demo/mock_emails.json file.")
                        return

                    processed = process_emails(raw_emails)
                    analyzed = analyze_emails(processed)
                    analytics = get_analytics(analyzed)

                    st.session_state.analyzed_emails = analyzed
                    st.session_state.analytics = analytics
                    st.session_state.logged_in = True
                    st.session_state.demo_mode = True
                    st.session_state.current_view = "inbox"
                    st.rerun()
                except Exception as e:
                    st.error(f"Failed to load demo: {str(e)}")

        # Handle Gmail Connect
        if connect_clicked:
            # Validate inputs
            valid_email, email_err = validate_email(gmail_address)
            valid_pass, pass_err = validate_app_password(app_password)
            valid_count, count_err = validate_email_count(num_emails)

            if not valid_email:
                st.error(f"📧 {email_err}")
                return
            if not valid_pass:
                st.error(f"🔑 {pass_err}")
                return
            if not valid_count:
                st.error(f"🔢 {count_err}")
                return

            # Attempt connection
            progress_bar = st.progress(0, text="Connecting to Gmail...")

            try:
                progress_bar.progress(15, text="Authenticating with Gmail IMAP...")
                raw_emails = fetch_emails(gmail_address, app_password, num_emails)

                progress_bar.progress(40, text=f"Fetched {len(raw_emails)} emails. Processing...")
                processed = process_emails(raw_emails)

                progress_bar.progress(65, text="Running AI analysis engine...")
                analyzed = analyze_emails(processed)

                progress_bar.progress(90, text="Building analytics dashboard...")
                analytics = get_analytics(analyzed)

                progress_bar.progress(100, text="Done!")

                st.session_state.analyzed_emails = analyzed
                st.session_state.analytics = analytics
                st.session_state.logged_in = True
                st.session_state.demo_mode = False
                st.session_state.current_view = "inbox"

                st.success(f"✅ Successfully analyzed {len(analyzed)} emails!")
                st.rerun()

            except ConnectionError as e:
                progress_bar.empty()
                st.error(f"🔌 Connection failed: {str(e)}")
            except ValueError as e:
                progress_bar.empty()
                st.error(f"🔑 Authentication failed: {str(e)}\n\nMake sure you're using an App Password, not your regular Gmail password.")
            except Exception as e:
                progress_bar.empty()
                st.error(f"❌ Something went wrong: {str(e)}")


# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────
def render_sidebar():
    with st.sidebar:
        st.markdown("""
        <div style="text-align: center; padding: 15px 0 10px 0;">
            <div style="font-size: 2rem;">📬</div>
            <div style="font-size: 1.3rem; font-weight: 800; color: #e0e0ff;">InboxIQ</div>
            <div style="font-size: 0.72rem; color: #6060aa;">AI Inbox Assistant</div>
        </div>
        """, unsafe_allow_html=True)

        if st.session_state.demo_mode:
            st.markdown("""
            <div style="background:#F59E0B22;border:1px solid #F59E0B44;border-radius:8px;padding:8px 12px;text-align:center;margin-bottom:12px;">
                <span style="color:#fcd34d;font-size:0.78rem;font-weight:600;">🎮 DEMO MODE</span>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("---")

        # Navigation
        st.markdown("<p style='color:#5050aa;font-size:0.75rem;font-weight:600;letter-spacing:1px;margin-bottom:8px;'>NAVIGATION</p>", unsafe_allow_html=True)

        if st.button("📥  Inbox", use_container_width=True):
            st.session_state.current_view = "inbox"
            st.session_state.selected_email_idx = None
            st.rerun()

        if st.button("📊  Analytics", use_container_width=True):
            st.session_state.current_view = "analytics"
            st.session_state.selected_email_idx = None
            st.rerun()

        st.markdown("---")

        # Filters
        st.markdown("<p style='color:#5050aa;font-size:0.75rem;font-weight:600;letter-spacing:1px;margin-bottom:8px;'>FILTERS</p>", unsafe_allow_html=True)

        categories = ["All"] + sorted(list(CATEGORY_ICONS.keys()))
        st.session_state.filter_category = st.selectbox(
            "Category",
            categories,
            index=categories.index(st.session_state.filter_category) if st.session_state.filter_category in categories else 0
        )

        priorities = ["All", "High", "Medium", "Low"]
        st.session_state.filter_priority = st.selectbox(
            "Priority",
            priorities,
            index=priorities.index(st.session_state.filter_priority) if st.session_state.filter_priority in priorities else 0
        )

        st.session_state.search_query = st.text_input(
            "🔍 Search",
            value=st.session_state.search_query,
            placeholder="Search subject or sender..."
        )

        # Quick stats
        if st.session_state.analytics:
            a = st.session_state.analytics
            st.markdown("---")
            st.markdown("<p style='color:#5050aa;font-size:0.75rem;font-weight:600;letter-spacing:1px;margin-bottom:8px;'>QUICK STATS</p>", unsafe_allow_html=True)
            st.markdown(f"""
            <div style="space-y: 4px;">
                <div style="display:flex;justify-content:space-between;padding:4px 0;border-bottom:1px solid #1a1a33;">
                    <span style="color:#7070aa;font-size:0.8rem;">Total</span>
                    <span style="color:#e0e0ff;font-weight:700;">{a['total']}</span>
                </div>
                <div style="display:flex;justify-content:space-between;padding:4px 0;border-bottom:1px solid #1a1a33;">
                    <span style="color:#7070aa;font-size:0.8rem;">🔥 Urgent</span>
                    <span style="color:#EF4444;font-weight:700;">{a['urgent']}</span>
                </div>
                <div style="display:flex;justify-content:space-between;padding:4px 0;border-bottom:1px solid #1a1a33;">
                    <span style="color:#7070aa;font-size:0.8rem;">🔴 High</span>
                    <span style="color:#F59E0B;font-weight:700;">{a['high']}</span>
                </div>
                <div style="display:flex;justify-content:space-between;padding:4px 0;">
                    <span style="color:#7070aa;font-size:0.8rem;">🟢 Low</span>
                    <span style="color:#10B981;font-weight:700;">{a['low']}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("---")

        if st.button("🚪 Logout / Switch Account", use_container_width=True):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()


# ─────────────────────────────────────────────
# INBOX VIEW
# ─────────────────────────────────────────────
def get_filtered_emails():
    emails = st.session_state.analyzed_emails
    cat_filter = st.session_state.filter_category
    pri_filter = st.session_state.filter_priority
    search = st.session_state.search_query.lower().strip()

    filtered = []
    for email in emails:
        if cat_filter != "All" and email.get("category") != cat_filter:
            continue
        if pri_filter != "All" and email.get("priority") != pri_filter:
            continue
        if search:
            subject = email.get("subject", "").lower()
            sender = email.get("sender_name", "").lower()
            sender_email = email.get("sender_email", "").lower()
            if search not in subject and search not in sender and search not in sender_email:
                continue
        filtered.append(email)
    return filtered


def render_inbox():
    filtered = get_filtered_emails()

    # Header
    col_h1, col_h2 = st.columns([3, 1])
    with col_h1:
        st.markdown(f"""
        <h2 style="color: #e0e0ff; margin: 0 0 4px 0; font-size: 1.4rem; font-weight: 700;">
            📥 Inbox
            <span style="background:#6C63FF33;color:#a78bfa;padding:3px 10px;border-radius:20px;font-size:0.75rem;margin-left:10px;">{len(filtered)} emails</span>
        </h2>
        """, unsafe_allow_html=True)

    with col_h2:
        # Refresh button
        if not st.session_state.demo_mode:
            if st.button("🔄 Refresh", use_container_width=True):
                st.info("Re-login to refresh emails.")

    if not filtered:
        st.markdown("""
        <div style="text-align:center;padding:60px 20px;color:#5050aa;">
            <div style="font-size:3rem;">🔍</div>
            <div style="font-size:1.1rem;font-weight:600;margin-top:10px;">No emails match your filters</div>
            <div style="font-size:0.85rem;margin-top:6px;">Try adjusting your category or priority filters</div>
        </div>
        """, unsafe_allow_html=True)
        return

    # Sort: High priority first, then by urgency score
    filtered_sorted = sorted(
        filtered,
        key=lambda e: (
            {"High": 0, "Medium": 1, "Low": 2}.get(e.get("priority", "Low"), 2),
            -e.get("urgency_score", 0)
        )
    )

    for i, email in enumerate(filtered_sorted):
        clicked = render_email_card(email, i, selected=(st.session_state.selected_email_idx == i))
        if clicked:
            st.session_state.selected_email_idx = i
            st.session_state.current_view = "detail"
            st.session_state._detail_email = email
            st.rerun()


# ─────────────────────────────────────────────
# EMAIL DETAIL VIEW
# ─────────────────────────────────────────────
def render_detail():
    email = st.session_state.get("_detail_email")
    if not email:
        st.error("Email not found. Please go back to inbox.")
        if st.button("← Back to Inbox"):
            st.session_state.current_view = "inbox"
            st.rerun()
        return

    if st.button("← Back to Inbox"):
        st.session_state.current_view = "inbox"
        st.session_state.selected_email_idx = None
        st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    # Generate explanation
    analysis = {k: email.get(k) for k in [
        "category", "priority", "urgency_detected", "urgency_keywords", "urgency_score"
    ]}
    explanation = generate_explanation(email, analysis)

    render_email_detail(email, explanation)


# ─────────────────────────────────────────────
# MAIN ROUTER
# ─────────────────────────────────────────────
def main():
    if not st.session_state.logged_in:
        render_login_page()
        return

    render_sidebar()

    view = st.session_state.current_view

    if view == "analytics":
        render_analytics_charts(st.session_state.analytics, st.session_state.analyzed_emails)
    elif view == "detail":
        render_detail()
    else:
        render_inbox()


if __name__ == "__main__":
    main()
