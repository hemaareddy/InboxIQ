"""
UI Components Module - Reusable Streamlit UI building blocks for InboxIQ.
"""

import streamlit as st
from typing import Dict, List, Optional
import datetime


# ─────────────────────────────────────────────
# COLOR / BADGE MAPS
# ─────────────────────────────────────────────

CATEGORY_COLORS = {
    "Internship": "#6C63FF",
    "College": "#3B82F6",
    "Office": "#0EA5E9",
    "Finance": "#F59E0B",
    "Personal": "#10B981",
    "Promotions": "#8B5CF6",
    "Spam": "#EF4444",
    "Miscellaneous": "#6B7280",
}

CATEGORY_ICONS = {
    "Internship": "💼",
    "College": "🎓",
    "Office": "🏢",
    "Finance": "💳",
    "Personal": "👤",
    "Promotions": "🏷️",
    "Spam": "🚫",
    "Miscellaneous": "📬",
}

PRIORITY_COLORS = {
    "High": "#EF4444",
    "Medium": "#F59E0B",
    "Low": "#10B981",
}

PRIORITY_ICONS = {
    "High": "🔴",
    "Medium": "🟡",
    "Low": "🟢",
}


def get_category_badge(category: str) -> str:
    color = CATEGORY_COLORS.get(category, "#6B7280")
    icon = CATEGORY_ICONS.get(category, "📬")
    return f'<span style="background:{color};color:white;padding:2px 10px;border-radius:20px;font-size:0.75rem;font-weight:600;">{icon} {category}</span>'


def get_priority_badge(priority: str) -> str:
    color = PRIORITY_COLORS.get(priority, "#6B7280")
    icon = PRIORITY_ICONS.get(priority, "⚪")
    return f'<span style="background:{color};color:white;padding:2px 10px;border-radius:20px;font-size:0.75rem;font-weight:600;">{icon} {priority}</span>'


def render_metric_card(label: str, value: str, icon: str, color: str = "#6C63FF"):
    """Render a styled metric card."""
    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg, {color}18, {color}08);
        border: 1px solid {color}30;
        border-left: 4px solid {color};
        border-radius: 12px;
        padding: 16px 20px;
        text-align: center;
    ">
        <div style="font-size: 2rem; margin-bottom: 4px;">{icon}</div>
        <div style="font-size: 1.8rem; font-weight: 800; color: {color}; line-height: 1;">{value}</div>
        <div style="font-size: 0.8rem; color: #888; margin-top: 4px; font-weight: 500;">{label}</div>
    </div>
    """, unsafe_allow_html=True)


def render_email_card(email: Dict, index: int, selected: bool = False) -> bool:
    """
    Render a single email card. Returns True if the card was clicked.
    """
    subject = email.get("subject", "(No Subject)")
    sender = email.get("sender_name", "Unknown")
    sender_email = email.get("sender_email", "")
    timestamp = email.get("timestamp", "")
    summary = email.get("summary", "")
    category = email.get("category", "Miscellaneous")
    priority = email.get("priority", "Low")
    urgency = email.get("urgency_detected", False)

    border_color = PRIORITY_COLORS.get(priority, "#6B7280")
    cat_color = CATEGORY_COLORS.get(category, "#6B7280")
    bg = "#1a1a2e" if selected else "#0d0d1a"
    border_left = f"4px solid {border_color}"

    # Format timestamp
    ts_display = ""
    try:
        dt = datetime.datetime.strptime(timestamp, "%Y-%m-%d %H:%M:%S")
        ts_display = dt.strftime("%b %d, %I:%M %p")
    except Exception:
        ts_display = timestamp[:16] if timestamp else ""

    urgency_indicator = "🔥 " if urgency else ""

    card_html = f"""
    <div style="
        background: {bg};
        border: 1px solid #222244;
        border-left: {border_left};
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 10px;
        cursor: pointer;
        transition: all 0.2s;
        {'box-shadow: 0 0 0 2px ' + border_color + '44;' if selected else ''}
    ">
        <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 8px;">
            <div style="font-weight: 700; color: #e0e0ff; font-size: 0.92rem; flex: 1; padding-right: 10px; line-height: 1.3;">
                {urgency_indicator}{subject[:80]}{'...' if len(subject) > 80 else ''}
            </div>
            <div style="font-size: 0.72rem; color: #666; white-space: nowrap;">{ts_display}</div>
        </div>
        <div style="color: #9090bb; font-size: 0.8rem; margin-bottom: 10px;">
            👤 {sender} &nbsp;·&nbsp; <span style="color: #555;">{sender_email}</span>
        </div>
        <div style="color: #7070aa; font-size: 0.8rem; margin-bottom: 12px; line-height: 1.4; font-style: italic;">
            {summary[:120]}{'...' if len(summary) > 120 else ''}
        </div>
        <div style="display: flex; gap: 6px; flex-wrap: wrap;">
            <span style="background:{cat_color};color:white;padding:2px 9px;border-radius:20px;font-size:0.7rem;font-weight:600;">
                {CATEGORY_ICONS.get(category, '📬')} {category}
            </span>
            <span style="background:{border_color};color:white;padding:2px 9px;border-radius:20px;font-size:0.7rem;font-weight:600;">
                {PRIORITY_ICONS.get(priority, '⚪')} {priority}
            </span>
        </div>
    </div>
    """
    st.markdown(card_html, unsafe_allow_html=True)
    return st.button(f"Open →", key=f"open_email_{index}", use_container_width=False)


def render_email_detail(email: Dict, explanation: Dict):
    """Render the full email detail view."""
    subject = email.get("subject", "(No Subject)")
    sender = email.get("sender_name", "Unknown")
    sender_email = email.get("sender_email", "")
    timestamp = email.get("timestamp", "")
    body = email.get("body", "")
    category = email.get("category", "Miscellaneous")
    priority = email.get("priority", "Low")
    summary = email.get("summary", "")
    reason = email.get("reason", "")
    urgency_keywords = email.get("urgency_keywords", [])
    suggested_action = email.get("suggested_action", "")
    urgency_detected = email.get("urgency_detected", False)
    detected_dates = email.get("detected_dates", [])
    detected_amounts = email.get("detected_amounts", [])

    cat_color = CATEGORY_COLORS.get(category, "#6B7280")
    pri_color = PRIORITY_COLORS.get(priority, "#6B7280")

    # Header
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #0d0d1a, #1a1a2e); border: 1px solid #222244; border-radius: 16px; padding: 24px; margin-bottom: 20px;">
        <h2 style="color: #e0e0ff; margin: 0 0 12px 0; font-size: 1.2rem; line-height: 1.4;">{subject}</h2>
        <div style="color: #9090bb; font-size: 0.85rem; margin-bottom: 12px;">
            👤 <strong style="color: #c0c0ee;">{sender}</strong> &lt;{sender_email}&gt; · {timestamp}
        </div>
        <div style="display: flex; gap: 8px; flex-wrap: wrap;">
            <span style="background:{cat_color};color:white;padding:3px 12px;border-radius:20px;font-size:0.78rem;font-weight:700;">
                {CATEGORY_ICONS.get(category, '📬')} {category}
            </span>
            <span style="background:{pri_color};color:white;padding:3px 12px;border-radius:20px;font-size:0.78rem;font-weight:700;">
                {PRIORITY_ICONS.get(priority, '⚪')} {priority} Priority
            </span>
            {'<span style="background:#EF444422;color:#EF4444;border:1px solid #EF444444;padding:3px 12px;border-radius:20px;font-size:0.78rem;font-weight:700;">🔥 URGENT</span>' if urgency_detected else ''}
        </div>
    </div>
    """, unsafe_allow_html=True)

    tabs = st.tabs(["📊 AI Analysis", "📧 Email Body", "💡 Plain English", "⚡ Action Steps"])

    # Tab 1: AI Analysis
    with tabs[0]:
        st.markdown("#### 🧠 Smart Summary")
        st.info(summary)

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("#### 📌 Classification Reason")
            st.markdown(f"<div style='background:#0d0d1a;border:1px solid #222244;border-radius:10px;padding:14px;color:#9090bb;font-size:0.85rem;'>{reason}</div>", unsafe_allow_html=True)

        with col2:
            st.markdown("#### ✅ Suggested Action")
            st.markdown(f"<div style='background:#0d0d1a;border:1px solid {pri_color}44;border-radius:10px;padding:14px;color:#e0e0ff;font-size:0.85rem;border-left:3px solid {pri_color};'>{suggested_action}</div>", unsafe_allow_html=True)

        if urgency_keywords:
            st.markdown("#### 🚨 Urgency Keywords Detected")
            kw_html = " ".join(
                f'<span style="background:#EF444422;color:#EF4444;border:1px solid #EF444444;padding:3px 10px;border-radius:6px;font-size:0.78rem;margin:2px;display:inline-block;">{kw}</span>'
                for kw in urgency_keywords
            )
            st.markdown(kw_html, unsafe_allow_html=True)

        if detected_dates or detected_amounts:
            st.markdown("#### 📅 Detected Information")
            info_col1, info_col2 = st.columns(2)
            with info_col1:
                if detected_dates:
                    st.markdown("**📅 Dates Mentioned**")
                    for d in detected_dates[:4]:
                        st.markdown(f"• `{d}`")
            with info_col2:
                if detected_amounts:
                    st.markdown("**💰 Amounts Mentioned**")
                    for a in detected_amounts[:4]:
                        st.markdown(f"• `{a}`")

    # Tab 2: Email Body
    with tabs[1]:
        st.markdown("#### 📧 Email Content")
        st.markdown(
            f'<div style="background:#050510;border:1px solid #222244;border-radius:12px;padding:20px;color:#c0c0ee;font-size:0.85rem;line-height:1.7;white-space:pre-wrap;max-height:400px;overflow-y:auto;">{body}</div>',
            unsafe_allow_html=True
        )

    # Tab 3: Plain English Explanation
    with tabs[2]:
        if explanation.get("warning"):
            st.error(explanation["warning"])

        st.markdown("#### 📖 What Is This Email About?")
        st.markdown(
            f'<div style="background:#0d0d1a;border:1px solid #222244;border-radius:10px;padding:16px;color:#c0c0ee;line-height:1.7;">{explanation.get("plain_english", "")}</div>',
            unsafe_allow_html=True
        )

        st.markdown("#### 🎯 What Do They Want From You?")
        st.markdown(
            f'<div style="background:#0d0d1a;border:1px solid {cat_color}33;border-left:3px solid {cat_color};border-radius:10px;padding:16px;color:#e0e0ff;line-height:1.7;">{explanation.get("what_they_want", "")}</div>',
            unsafe_allow_html=True
        )

        if explanation.get("key_details"):
            st.markdown("#### 🔎 Key Details Extracted")
            for label, value in explanation["key_details"]:
                col_l, col_r = st.columns([1, 2])
                with col_l:
                    st.markdown(f"**{label}**")
                with col_r:
                    st.markdown(f"`{value}`")

        if explanation.get("simplified_body") and explanation["simplified_body"] != body:
            with st.expander("📝 Simplified Version (Jargon Removed)"):
                st.markdown(
                    f'<div style="background:#050510;border:1px solid #222244;border-radius:10px;padding:16px;color:#c0c0ee;font-size:0.85rem;line-height:1.7;white-space:pre-wrap;">{explanation["simplified_body"][:2000]}</div>',
                    unsafe_allow_html=True
                )

    # Tab 4: Action Steps
    with tabs[3]:
        st.markdown("#### ⚡ Step-by-Step Action Plan")
        steps = explanation.get("action_steps", [])
        if steps:
            for i, step in enumerate(steps, 1):
                st.markdown(
                    f'<div style="background:#0d0d1a;border:1px solid #222244;border-radius:10px;padding:12px 16px;margin-bottom:8px;color:#e0e0ff;"><span style="background:{cat_color};color:white;border-radius:50%;width:24px;height:24px;display:inline-flex;align-items:center;justify-content:center;font-weight:700;font-size:0.8rem;margin-right:10px;">{i}</span>{step}</div>',
                    unsafe_allow_html=True
                )
        else:
            st.info("No specific steps needed for this email.")


def render_analytics_charts(analytics: Dict, analyzed_emails: List[Dict]):
    """Render analytics section with charts."""
    import streamlit as st

    st.markdown("### 📊 Inbox Analytics")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        render_metric_card("Total Emails", str(analytics["total"]), "📬", "#6C63FF")
    with col2:
        render_metric_card("Urgent", str(analytics["urgent"]), "🔥", "#EF4444")
    with col3:
        render_metric_card("High Priority", str(analytics["high"]), "🔴", "#F59E0B")
    with col4:
        render_metric_card("Low Priority", str(analytics["low"]), "🟢", "#10B981")

    st.markdown("<br>", unsafe_allow_html=True)

    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown("#### 📁 Category Distribution")
        cats = analytics.get("categories", {})
        if cats:
            try:
                import plotly.graph_objects as go
                labels = list(cats.keys())
                values = list(cats.values())
                colors = [CATEGORY_COLORS.get(l, "#6B7280") for l in labels]
                fig = go.Figure(data=[go.Pie(
                    labels=labels, values=values,
                    marker=dict(colors=colors, line=dict(color="#0d0d1a", width=2)),
                    hole=0.4,
                    textfont=dict(color="white", size=12),
                )])
                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#e0e0ff"),
                    showlegend=True,
                    legend=dict(font=dict(color="#e0e0ff")),
                    margin=dict(t=10, b=10, l=10, r=10),
                )
                st.plotly_chart(fig, use_container_width=True)
            except ImportError:
                for cat, count in cats.items():
                    st.markdown(f"**{CATEGORY_ICONS.get(cat, '📬')} {cat}**: {count}")

    with col_b:
        st.markdown("#### ⚡ Priority Breakdown")
        pris = analytics.get("priorities", {})
        if pris:
            try:
                import plotly.graph_objects as go
                labels = list(pris.keys())
                values = list(pris.values())
                colors = [PRIORITY_COLORS.get(l, "#6B7280") for l in labels]
                fig = go.Figure(data=[go.Bar(
                    x=labels, y=values,
                    marker=dict(color=colors, line=dict(color="#0d0d1a", width=1)),
                    text=values, textposition="auto",
                    textfont=dict(color="white"),
                )])
                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#e0e0ff"),
                    xaxis=dict(color="#e0e0ff"),
                    yaxis=dict(color="#e0e0ff", gridcolor="#222244"),
                    margin=dict(t=10, b=10, l=10, r=10),
                )
                st.plotly_chart(fig, use_container_width=True)
            except ImportError:
                for pri, count in pris.items():
                    st.markdown(f"**{PRIORITY_ICONS.get(pri, '⚪')} {pri}**: {count}")
