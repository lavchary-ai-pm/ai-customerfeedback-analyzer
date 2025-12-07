import streamlit as st
import pandas as pd
import os
from pathlib import Path
from dotenv import load_dotenv
from analyzer import analyze_feedback, format_csv_for_analysis

load_dotenv()

st.set_page_config(
    page_title="AI Product Feedback Analyzer",
    page_icon="📊",
    layout="wide"
)

# Load API key from environment or .api_key file
KEY_FILE = Path(__file__).parent / ".api_key"
def get_api_key():
    # First check environment variable
    env_key = os.environ.get("ANTHROPIC_API_KEY")
    if env_key:
        return env_key
    # Then check saved file
    if KEY_FILE.exists():
        return KEY_FILE.read_text().strip()
    return ""

api_key = get_api_key()

st.title("📊 AI Product Feedback Analyzer")
st.markdown("*Upload customer feedback and get instant AI-powered insights*")

# Sidebar
with st.sidebar:
    if not api_key:
        st.header("Settings")
        api_key_input = st.text_input("Anthropic API Key", type="password", help="Get yours at console.anthropic.com")
        if api_key_input:
            KEY_FILE.write_text(api_key_input)
            st.success("Key saved! Refresh the page.")
            api_key = api_key_input
        st.divider()
    st.header("About")
    st.markdown("""
    This tool analyzes customer feedback using AI to:
    - Categorize feedback automatically
    - Detect sentiment and urgency
    - Identify top priorities
    - Surface patterns and themes
    """)
    st.divider()
    st.markdown("**Supported formats:** CSV with a `feedback` column")

# File upload
uploaded_file = st.file_uploader("Upload your feedback CSV", type=['csv'])

# Or use sample data
use_sample = st.checkbox("Use sample data instead")

if use_sample:
    try:
        df = pd.read_csv("sample_feedback.csv")
        st.success(f"Loaded sample data: {len(df)} feedback entries")
    except FileNotFoundError:
        st.error("Sample data file not found")
        df = None
elif uploaded_file:
    df = pd.read_csv(uploaded_file)
    st.success(f"Loaded {len(df)} feedback entries")
else:
    df = None

if df is not None:
    # Show preview
    with st.expander("📋 Preview Data", expanded=False):
        st.dataframe(df.head(10), use_container_width=True)

    # Analyze button
    if st.button("🔍 Analyze Feedback", type="primary", use_container_width=True):
        if not api_key:
            st.error("Please enter your Anthropic API key in the sidebar")
        else:
            with st.spinner("AI is analyzing your feedback... (this may take 30-60 seconds)"):
                feedback_text = format_csv_for_analysis(df)
                results = analyze_feedback(feedback_text, api_key)

            if "error" in results:
                st.error(f"Analysis failed: {results['error']}")
                if "raw_response" in results:
                    with st.expander("Raw Response"):
                        st.text(results["raw_response"])
            else:
                # Store results in session state
                st.session_state.results = results
                st.session_state.df = df

# Display results if available
if "results" in st.session_state:
    results = st.session_state.results
    df = st.session_state.df

    st.divider()
    st.header("📈 Analysis Results")

    # Top metrics
    col1, col2, col3, col4 = st.columns(4)

    analyzed = results.get("analyzed_feedback", [])
    sentiments = [f["sentiment"] for f in analyzed]
    urgencies = [f["urgency"] for f in analyzed]

    with col1:
        st.metric("Total Feedback", len(analyzed))
    with col2:
        negative = sentiments.count("Negative")
        st.metric("Negative Sentiment", f"{negative} ({100*negative//max(len(sentiments),1)}%)")
    with col3:
        critical = urgencies.count("Critical") + urgencies.count("High")
        st.metric("High/Critical Issues", critical)
    with col4:
        positive = sentiments.count("Positive")
        st.metric("Positive Feedback", positive)

    # Priority section
    st.subheader("🚨 Top Priorities")
    priorities = results.get("top_priorities", [])
    for i, p in enumerate(priorities[:5], 1):
        with st.container():
            st.markdown(f"**{i}. {p.get('issue', 'Unknown')}**")
            col1, col2 = st.columns(2)
            with col1:
                st.caption(f"Why: {p.get('reason', 'N/A')}")
            with col2:
                st.caption(f"Action: {p.get('recommended_action', 'N/A')}")

    # Two columns for themes and quick wins
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📁 Themes")
        themes = results.get("themes", [])
        for theme in themes:
            name = theme.get("theme", "Unknown")
            count = theme.get("count", 0)
            breakdown = theme.get("sentiment_breakdown", {})
            neg = breakdown.get("negative", 0)
            pos = breakdown.get("positive", 0)
            neu = breakdown.get("neutral", 0)

            # Color based on sentiment
            if neg > pos:
                border_color = "#ff4b4b"
                bg_color = "#fff5f5"
                icon = "🔴"
            elif pos > neg:
                border_color = "#21c354"
                bg_color = "#f0fff4"
                icon = "🟢"
            else:
                border_color = "#ffc107"
                bg_color = "#fffdf0"
                icon = "🟡"

            st.markdown(f"""
            <div style="
                border: 2px solid {border_color};
                border-radius: 10px;
                padding: 12px 16px;
                margin-bottom: 10px;
                background-color: {bg_color};
            ">
                <div style="font-weight: 600; font-size: 16px; margin-bottom: 6px;">
                    {icon} {name}
                </div>
                <div style="font-size: 13px; color: #666;">
                    <span style="margin-right: 12px;"><strong>{count}</strong> mentions</span>
                    <span style="color: #21c354;">+{pos}</span> /
                    <span style="color: #888;">{neu}</span> /
                    <span style="color: #ff4b4b;">-{neg}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

    with col2:
        st.subheader("⚡ Quick Wins")
        quick_wins = results.get("quick_wins", [])
        for i, win in enumerate(quick_wins):
            st.markdown(f"""
            <div style="
                border: 2px solid #6c5ce7;
                border-radius: 10px;
                padding: 12px 16px;
                margin-bottom: 10px;
                background-color: #f8f7ff;
            ">
                <div style="font-size: 14px;">
                    <span style="
                        background-color: #6c5ce7;
                        color: white;
                        border-radius: 50%;
                        width: 22px;
                        height: 22px;
                        display: inline-flex;
                        align-items: center;
                        justify-content: center;
                        font-size: 12px;
                        margin-right: 10px;
                    ">{i+1}</span>
                    {win}
                </div>
            </div>
            """, unsafe_allow_html=True)

    # Strategic insights
    st.subheader("💡 Strategic Insights")
    insights = results.get("strategic_insights", [])
    for insight in insights:
        st.info(insight)

    # Detailed table
    st.subheader("📋 Detailed Analysis")
    if analyzed:
        analysis_df = pd.DataFrame(analyzed)
        # Color code by urgency
        st.dataframe(
            analysis_df,
            use_container_width=True,
            column_config={
                "urgency": st.column_config.TextColumn(
                    "Urgency",
                    help="Critical > High > Medium > Low"
                ),
                "sentiment": st.column_config.TextColumn(
                    "Sentiment",
                    help="Positive, Neutral, or Negative"
                )
            }
        )

        # Download option
        csv = analysis_df.to_csv(index=False)
        st.download_button(
            "📥 Download Analysis CSV",
            csv,
            "feedback_analysis.csv",
            "text/csv"
        )
