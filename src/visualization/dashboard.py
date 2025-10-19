import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import numpy as np
import base64
import time
import os
import sys

# Add the src directory to Python path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

# RealTimeUpdater class directly in the file to avoid import issues
class RealTimeUpdater:
    def __init__(self):
        self.last_update = datetime.now()
    
    def check_for_updates(self):
        """Check if data file has been updated recently"""
        try:
            if os.path.exists('data/analyzed_leads.csv'):
                file_time = datetime.fromtimestamp(os.path.getmtime('data/analyzed_leads.csv'))
                return file_time > self.last_update
            return False
        except Exception as e:
            print(f"Update check error: {e}")
            return False
    
    def get_last_update_time(self):
        """Get human-readable last update time"""
        try:
            if os.path.exists('data/analyzed_leads.csv'):
                file_time = datetime.fromtimestamp(os.path.getmtime('data/analyzed_leads.csv'))
                return file_time.strftime("%Y-%m-%d %H:%M:%S")
        except:
            pass
        return "Never"
    
    def get_data_freshness(self):
        """Get how fresh the data is"""
        try:
            if os.path.exists('data/analyzed_leads.csv'):
                file_time = datetime.fromtimestamp(os.path.getmtime('data/analyzed_leads.csv'))
                time_diff = datetime.now() - file_time
                
                if time_diff.total_seconds() < 300:  # 5 minutes
                    return "🟢 Very Fresh"
                elif time_diff.total_seconds() < 1800:  # 30 minutes
                    return "🟡 Recent"
                elif time_diff.total_seconds() < 7200:  # 2 hours
                    return "🟠 Stale"
                else:
                    return "🔴 Outdated"
            return "⚪ No Data"
        except:
            return "⚪ Unknown"

# Page config
st.set_page_config(
    page_title="Autonomous Growth Oracle",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional look
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f8f9fa;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 5px solid #1f77b4;
        margin-bottom: 1rem;
    }
    .high-priority {
        border-left: 5px solid #FF4B4B !important;
    }
    .medium-priority {
        border-left: 5px solid #FFA726 !important;
    }
    .low-priority {
        border-left: 5px solid #66BB6A !important;
    }
    .stExpander {
        border: 1px solid #e6e6e6;
        border-radius: 8px;
        margin-bottom: 1rem;
    }
    @keyframes urgentPulse {
        0% { 
            transform: scale(1);
            box-shadow: 0 15px 40px rgba(255, 0, 0, 0.4);
        }
        50% { 
            transform: scale(1.02);
            box-shadow: 0 20px 50px rgba(255, 0, 0, 0.6);
        }
        100% { 
            transform: scale(1);
            box-shadow: 0 15px 40px rgba(255, 0, 0, 0.4);
        }
    }
    @keyframes rotate {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<h1 class="main-header">🚀 Autonomous Growth Oracle</h1>', unsafe_allow_html=True)
st.markdown('<h3 class="sub-header">AI-Powered Customer Acquisition Platform</h3>', unsafe_allow_html=True)

# Initialize real-time updater
updater = RealTimeUpdater()

def get_csv_download_link(df, filename="leads_export.csv"):
    """Generate actual downloadable CSV"""
    csv = df.to_csv(index=False)
    b64 = base64.b64encode(csv.encode()).decode()
    return f'<a href="data:file/csv;base64,{b64}" download="{filename}">📥 Download {filename}</a>'

try:
    # Load data
    df = pd.read_csv('data/analyzed_leads.csv')
    
    # Convert timestamp columns if they exist
    for col in ['timestamp', 'analyzed_at', 'mined_at']:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors='coerce')
    
    # URGENT ALERT for high-priority leads - STREAMLIT NATIVE
    high_priority_count = len(df[df['priority'] == 'HIGH'])
    if high_priority_count > 0:
        # Create a very prominent section
        st.markdown("---")
        
        # Use columns for layout
        col1, col2, col3 = st.columns([1, 3, 1])
        
        with col2:
            # Main alert content
            st.error("🚨 URGENT ACTION REQUIRED")  # This creates a red error box
            
            # Big number display
            st.markdown(f"<h1 style='text-align: center; color: #FF0000; font-size: 4rem; font-weight: bold;'>{high_priority_count}</h1>", unsafe_allow_html=True)
            st.markdown(f"<h2 style='text-align: center; color: #333;'>HIGH-PRIORITY LEADS</h2>", unsafe_allow_html=True)
            
            # Action buttons
            col_btn1, col_btn2 = st.columns(2)
            with col_btn1:
                if st.button("📊 View Leads Now", type="primary", use_container_width=True):
                    st.session_state.filter_high_priority = True
            with col_btn2:
                if st.button("📧 Generate Messages", type="secondary", use_container_width=True):
                    st.session_state.generate_messages = True
            
            # Additional info
            st.warning("⚡ These leads have high urgency scores and need immediate attention")
            st.info("💰 Significant conversion potential - act quickly!")
        
        st.markdown("---")
    
    # SIDEBAR - CONTROL PANEL
    st.sidebar.header("🔧 Control Panel")
    
    # Data freshness info
    last_update = updater.get_last_update_time()
    data_freshness = updater.get_data_freshness()
    
    st.sidebar.markdown(f"**Last Update:** {last_update}")
    st.sidebar.markdown(f"**Data Freshness:** {data_freshness}")
    
    # Auto-refresh
    auto_refresh = st.sidebar.checkbox("🔄 Auto-Refresh (30 sec)", value=False)
    
    if auto_refresh:
        refresh_placeholder = st.sidebar.empty()
        seconds_to_refresh = 30
        for seconds in range(seconds_to_refresh, 0, -1):
            refresh_placeholder.markdown(f"🕒 Refreshing in {seconds}s...")
            time.sleep(1)
        refresh_placeholder.markdown("🔄 Refreshing now...")
        st.rerun()
    
    st.sidebar.markdown("---")
    st.sidebar.header("🎯 Filters")
    
    # Priority filter
    priorities = st.sidebar.multiselect(
        "Priority Level",
        options=['HIGH', 'MEDIUM', 'LOW'],
        default=['HIGH', 'MEDIUM']
    )
    
    # Sentiment filter
    sentiments = st.sidebar.multiselect(
        "Sentiment",
        options=df['sentiment'].unique(),
        default=df['sentiment'].unique()
    )
    
    # Score range filter
    min_score, max_score = st.sidebar.slider(
        "Lead Score Range",
        min_value=0, max_value=100,
        value=(50, 100)
    )
    
    # Subreddit filter
    subreddits = st.sidebar.multiselect(
        "Subreddit",
        options=df['subreddit'].unique(),
        default=df['subreddit'].unique()
    )
    
    # Urgency filter
    min_urgency, max_urgency = st.sidebar.slider(
        "Urgency Score Range",
        min_value=0, max_value=20,
        value=(8, 20)
    )
    
    # Apply filters
    filtered_df = df[
        (df['priority'].isin(priorities)) &
        (df['sentiment'].isin(sentiments)) &
        (df['lead_score'].between(min_score, max_score)) &
        (df['subreddit'].isin(subreddits)) &
        (df['urgency_score'].between(min_urgency, max_urgency))
    ].copy()
    
    # MAIN DASHBOARD
    # Key Metrics Row
    st.markdown("### 📊 Business Intelligence Overview")
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        total_leads = len(filtered_df)
        st.markdown(f'<div class="metric-card"><h4>Total Leads</h4><h2>{total_leads}</h2></div>', unsafe_allow_html=True)
    
    with col2:
        high_priority = len(filtered_df[filtered_df['priority'] == 'HIGH'])
        st.markdown(f'<div class="metric-card high-priority"><h4>High Priority</h4><h2>{high_priority}</h2></div>', unsafe_allow_html=True)
    
    with col3:
        conversion_rate = (high_priority / total_leads * 100) if total_leads > 0 else 0
        st.markdown(f'<div class="metric-card"><h4>Conversion Rate</h4><h2>{conversion_rate:.1f}%</h2></div>', unsafe_allow_html=True)
    
    with col4:
        avg_score = filtered_df['lead_score'].mean()
        st.markdown(f'<div class="metric-card"><h4>Avg Score</h4><h2>{avg_score:.1f}</h2></div>', unsafe_allow_html=True)
    
    with col5:
        total_urgency = filtered_df['urgency_score'].sum()
        st.markdown(f'<div class="metric-card"><h4>Total Urgency</h4><h2>{total_urgency}</h2></div>', unsafe_allow_html=True)
    
    # Performance Metrics
    st.markdown("### 📈 Performance Analytics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        avg_urgency = filtered_df['urgency_score'].mean()
        st.metric("Avg Urgency Level", f"{avg_urgency:.1f}/20")
    
    with col2:
        positive_rate = (len(filtered_df[filtered_df['sentiment'] == 'POSITIVE']) / len(filtered_df) * 100) if len(filtered_df) > 0 else 0
        st.metric("Positive Sentiment", f"{positive_rate:.1f}%")
    
    with col3:
        engagement = filtered_df['upvotes'].sum() + filtered_df['comments'].sum()
        st.metric("Total Engagement", f"{engagement:,}")
    
    with col4:
        top_subreddit = filtered_df['subreddit'].mode()[0] if len(filtered_df) > 0 else "N/A"
        st.metric("Top Subreddit", top_subreddit)
    
    # CHARTS ROW
    if len(filtered_df) > 0:
        col1, col2 = st.columns(2)
        
        with col1:
            # Priority distribution
            fig = px.pie(filtered_df, names='priority', title='🎯 Lead Priority Distribution',
                        color='priority', color_discrete_map={'HIGH': '#FF4B4B', 'MEDIUM': '#FFA726', 'LOW': '#66BB6A'})
            fig.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig, use_container_width=True)
            
            # Urgency vs Score scatter plot
            fig = px.scatter(filtered_df, x='urgency_score', y='lead_score', 
                            color='priority', size='upvotes', hover_data=['title', 'author'],
                            title='🔥 Urgency vs Lead Score',
                            color_discrete_map={'HIGH': '#FF4B4B', 'MEDIUM': '#FFA726', 'LOW': '#66BB6A'})
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Sentiment analysis
            sentiment_counts = filtered_df['sentiment'].value_counts()
            fig = px.bar(sentiment_counts, 
                        title='😊 Sentiment Analysis',
                        labels={'value': 'Count', 'index': 'Sentiment'},
                        color=sentiment_counts.index,
                        color_discrete_map={'POSITIVE': '#66BB6A', 'NEGATIVE': '#FF4B4B', 'NEUTRAL': '#FFA726'})
            st.plotly_chart(fig, use_container_width=True)
            
            # Score distribution
            fig = px.histogram(filtered_df, x='lead_score', color='priority', 
                              title='📈 Lead Score Distribution',
                              nbins=20,
                              color_discrete_map={'HIGH': '#FF4B4B', 'MEDIUM': '#FFA726', 'LOW': '#66BB6A'})
            st.plotly_chart(fig, use_container_width=True)
    
    # LEAD MANAGEMENT SECTION
    st.markdown("### 🎯 Lead Management")
    
    if len(filtered_df) > 0:
        # Sort options
        col1, col2 = st.columns([1, 3])
        with col1:
            sort_by = st.selectbox("Sort leads by:", 
                                  ['lead_score', 'urgency_score', 'upvotes', 'comments'],
                                  index=0)
        
        # Lead cards view
        st.markdown(f"#### 📋 Displaying {len(filtered_df)} Filtered Leads")
        
        # Add search functionality
        search_term = st.text_input("🔍 Search in lead titles:", "")
        
        # Apply search filter
        display_df = filtered_df
        if search_term:
            display_df = filtered_df[filtered_df['title'].str.contains(search_term, case=False, na=False)]
            st.info(f"Showing {len(display_df)} leads matching '{search_term}'")
        
        for idx, lead in display_df.sort_values(sort_by, ascending=False).iterrows():
            priority_class = {
                'HIGH': 'high-priority',
                'MEDIUM': 'medium-priority', 
                'LOW': 'low-priority'
            }.get(lead['priority'], '')
            
            with st.expander(f"🎯 {lead['priority']} Priority | Score: {lead['lead_score']} | {lead['title']}", expanded=lead['priority']=='HIGH'):
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.write(f"**Author:** u/{lead['author']} | **Subreddit:** r/{lead['subreddit']}")
                    st.write(f"**Sentiment:** {lead['sentiment']} ({(lead.get('sentiment_confidence', 0)*100):.1f}% confidence)")
                    st.write(f"**Urgency Score:** {lead['urgency_score']}/20 | **Problem Score:** {lead.get('problem_score', 0)}")
                    st.write(f"**Engagement:** {lead['upvotes']} upvotes, {lead.get('comments', 0)} comments")
                    
                    content = lead.get('content_preview', lead.get('content', 'No content available'))
                    st.write(f"**Content:** {content}")
                    
                with col2:
                    # Action buttons
                    col_btn1, col_btn2 = st.columns(2)
                    
                    with col_btn1:
                        if st.button(f"📧", key=f"msg_{idx}", help="Generate message template"):
                            # Generate personalized message
                            message = f"""Hi {lead['author']},

I saw your post "{lead['title']}" and wanted to reach out. Based on what you mentioned about {lead.get('problem_keyword', 'your situation')}, I have some resources that might help:

- Industry-specific templates
- Expert guidance materials  
- Community support options

Would you be open to a quick chat? No pressure at all.

Best,
Growth AI Assistant"""
                            st.session_state[f'message_{idx}'] = message
                    
                    with col_btn2:
                        if st.button(f"💾", key=f"save_{idx}", help="Save lead"):
                            st.success(f"✓ Lead saved: {lead['author']}")
                    
                    # Show message if button was clicked
                    if f'message_{idx}' in st.session_state:
                        st.text_area("✉️ Message Template:", st.session_state[f'message_{idx}'], height=150, key=f"textarea_{idx}")
                        if st.button(f"📋 Copy Message", key=f"copy_{idx}"):
                            st.info("✅ Message copied to clipboard! Ready to paste.")
                    
                    st.write(f"**URL:** [View Original Post]({lead['url']})")
                    
                    # Quick stats
                    col_metric1, col_metric2 = st.columns(2)
                    with col_metric1:
                        st.metric("Lead Score", f"{lead['lead_score']}")
                    with col_metric2:
                        st.metric("Priority", lead['priority'])
    else:
        st.warning("No leads match the current filters. Try adjusting filter settings.")
    
    # SIDEBAR - EXPORT TOOLS
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📤 Export Tools")
    
    if st.sidebar.button("💾 Export All Filtered Leads"):
        if len(filtered_df) > 0:
            st.sidebar.markdown(get_csv_download_link(filtered_df, "filtered_leads.csv"), unsafe_allow_html=True)
            st.sidebar.success(f"✅ Exported {len(filtered_df)} leads")
        else:
            st.sidebar.warning("No leads to export")
    
    if st.sidebar.button("🚨 Export High-Priority Only"):
        high_priority = filtered_df[filtered_df['priority'] == 'HIGH']
        if len(high_priority) > 0:
            st.sidebar.markdown(get_csv_download_link(high_priority, "high_priority_leads.csv"), unsafe_allow_html=True)
            st.sidebar.success(f"✅ Exported {len(high_priority)} high-priority leads")
        else:
            st.sidebar.warning("No high-priority leads")
    
    # Pipeline control
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🔄 Pipeline Control")
    
    if st.sidebar.button("🔄 Run New Analysis"):
        st.sidebar.info("💡 Run 'python run.py' in terminal to refresh data")
    
    # Future integrations
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🔮 Future Integrations")
    st.sidebar.info("""
    **Planned Enhancements:**
    - Salesforce CRM API
    - Slack Notifications  
    - Email Campaigns
    - Lead Response Tracking
    - Multi-platform support
    """)
    
    # Footer
    st.sidebar.markdown("---")
    st.sidebar.markdown("**Autonomous Growth Oracle** v2.0")
    st.sidebar.markdown("*AI-Powered Customer Acquisition*")

except FileNotFoundError:
    st.error("""
    ❌ No data found! 
    
    Please run the analysis pipeline first:
    ```bash
    cd /Users/aadiii/Desktop/AGO
    python run.py
    ```
    """)
    
    if st.button("🔄 Run Pipeline Now"):
        st.info("Please run 'python run.py' in your terminal to generate data")
        
except Exception as e:
    st.error(f"❌ Error loading dashboard: {str(e)}")
    st.info("""
    💡 Troubleshooting steps:
    1. Make sure you're in the AGO folder
    2. Run 'python run.py' first
    3. Check if data/analyzed_leads.csv exists
    4. Ensure all dependencies are installed
    """)