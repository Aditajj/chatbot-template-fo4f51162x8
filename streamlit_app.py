import streamlit as st
from openai import OpenAI
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import time

# Page configuration
st.set_page_config(
    page_title="AI Chatbot Dashboard",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for animations
st.markdown("""
<style>
    /* Main animations */
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }

    @keyframes slideIn {
        from { transform: translateX(-100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }

    @keyframes pulse {
        0%, 100% { transform: scale(1); }
        50% { transform: scale(1.05); }
    }

    @keyframes glow {
        0%, 100% { box-shadow: 0 0 5px rgba(255, 75, 145, 0.5); }
        50% { box-shadow: 0 0 20px rgba(255, 75, 145, 0.8), 0 0 30px rgba(138, 43, 226, 0.6); }
    }

    @keyframes gradient {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }

    /* Metric card styling */
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 15px;
        color: white;
        animation: fadeIn 0.6s ease-out;
        transition: all 0.3s ease;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }

    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 12px 20px rgba(0, 0, 0, 0.2);
        animation: glow 2s infinite;
    }

    .metric-value {
        font-size: 2.5em;
        font-weight: bold;
        animation: pulse 2s infinite;
    }

    .metric-label {
        font-size: 1.1em;
        opacity: 0.9;
        margin-top: 10px;
    }

    /* Gradient background */
    .stApp {
        background: linear-gradient(-45deg, #ee7752, #e73c7e, #23a6d5, #23d5ab);
        background-size: 400% 400%;
        animation: gradient 15s ease infinite;
    }

    /* Chat message styling */
    .stChatMessage {
        animation: slideIn 0.5s ease-out;
        border-radius: 10px;
        margin-bottom: 10px;
    }

    /* Title animation */
    h1 {
        animation: fadeIn 1s ease-out;
        background: linear-gradient(45deg, #FF6B6B, #4ECDC4, #45B7D1, #FFA07A);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-weight: bold;
    }

    /* Sidebar styling */
    .css-1d391kg {
        background: linear-gradient(180deg, #2c3e50 0%, #3498db 100%);
    }

    /* Button animation */
    .stButton>button {
        background: linear-gradient(45deg, #FF6B6B, #4ECDC4);
        color: white;
        border: none;
        border-radius: 25px;
        padding: 10px 25px;
        font-weight: bold;
        transition: all 0.3s ease;
        animation: fadeIn 0.8s ease-out;
    }

    .stButton>button:hover {
        transform: scale(1.05);
        box-shadow: 0 5px 15px rgba(0, 0, 0, 0.3);
    }

    /* Loading animation */
    @keyframes spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }

    .loading {
        animation: spin 1s linear infinite;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "message_count" not in st.session_state:
    st.session_state.message_count = 0
if "start_time" not in st.session_state:
    st.session_state.start_time = datetime.now()
if "response_times" not in st.session_state:
    st.session_state.response_times = []
if "chart_data" not in st.session_state:
    # Generate initial chart data
    dates = pd.date_range(start=datetime.now() - timedelta(days=7), end=datetime.now(), freq='D')
    st.session_state.chart_data = pd.DataFrame({
        'Date': dates,
        'Messages': np.random.randint(10, 100, size=len(dates)),
        'Response Time (s)': np.random.uniform(0.5, 2.5, size=len(dates))
    })

# Sidebar
with st.sidebar:
    st.markdown("### 🔑 Configuration")
    openai_api_key = st.text_input("OpenAI API Key", type="password")

    st.markdown("---")
    st.markdown("### 📊 Quick Stats")

    # Animated metrics in sidebar
    col1, col2 = st.columns(2)
    with col1:
        st.metric("💬 Total", st.session_state.message_count)
    with col2:
        avg_response = np.mean(st.session_state.response_times) if st.session_state.response_times else 0
        st.metric("⚡ Avg Time", f"{avg_response:.2f}s")

    st.markdown("---")
    if st.button("🔄 Reset Chat"):
        st.session_state.messages = []
        st.session_state.message_count = 0
        st.session_state.response_times = []
        st.rerun()

    st.markdown("---")
    st.markdown("### ℹ️ About")
    st.markdown("AI-powered chatbot with real-time analytics dashboard")

# Main content
st.title("🚀 AI Chatbot Dashboard")

# Dashboard tabs
tab1, tab2, tab3 = st.tabs(["💬 Chat", "📊 Analytics", "📈 Live Stats"])

with tab1:
    if not openai_api_key:
        st.info("🗝️ Please enter your OpenAI API key in the sidebar to continue.", icon="🔑")
    else:
        # Create an OpenAI client
        client = OpenAI(api_key=openai_api_key)

        # Display chat messages
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        # Chat input
        if prompt := st.chat_input("💭 What's on your mind?"):
            # Store and display user message
            st.session_state.messages.append({"role": "user", "content": prompt})
            st.session_state.message_count += 1

            with st.chat_message("user"):
                st.markdown(prompt)

            # Generate response
            start = time.time()
            stream = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": m["role"], "content": m["content"]}
                    for m in st.session_state.messages
                ],
                stream=True,
            )

            with st.chat_message("assistant"):
                response = st.write_stream(stream)

            # Track metrics
            response_time = time.time() - start
            st.session_state.response_times.append(response_time)
            st.session_state.messages.append({"role": "assistant", "content": response})
            st.session_state.message_count += 1

            st.rerun()

with tab2:
    st.markdown("## 📊 Analytics Dashboard")

    # Top metrics row
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown(f"""
        <div class="metric-card" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);">
            <div class="metric-value">{st.session_state.message_count}</div>
            <div class="metric-label">Total Messages</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        avg_response = np.mean(st.session_state.response_times) if st.session_state.response_times else 0
        st.markdown(f"""
        <div class="metric-card" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);">
            <div class="metric-value">{avg_response:.2f}s</div>
            <div class="metric-label">Avg Response Time</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        session_duration = (datetime.now() - st.session_state.start_time).seconds // 60
        st.markdown(f"""
        <div class="metric-card" style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);">
            <div class="metric-value">{session_duration}</div>
            <div class="metric-label">Minutes Active</div>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        user_msgs = len([m for m in st.session_state.messages if m["role"] == "user"])
        st.markdown(f"""
        <div class="metric-card" style="background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);">
            <div class="metric-value">{user_msgs}</div>
            <div class="metric-label">Your Messages</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Charts row
    col1, col2 = st.columns(2)

    with col1:
        # Message trend chart
        fig1 = go.Figure()
        fig1.add_trace(go.Scatter(
            x=st.session_state.chart_data['Date'],
            y=st.session_state.chart_data['Messages'],
            mode='lines+markers',
            name='Messages',
            line=dict(color='#667eea', width=3),
            marker=dict(size=8, color='#764ba2'),
            fill='tonexty',
            fillcolor='rgba(102, 126, 234, 0.3)'
        ))
        fig1.update_layout(
            title='📈 Message Activity (Last 7 Days)',
            xaxis_title='Date',
            yaxis_title='Messages',
            template='plotly_dark',
            hovermode='x unified',
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
        )
        st.plotly_chart(fig1, use_container_width=True)

    with col2:
        # Response time chart
        fig2 = go.Figure()
        fig2.add_trace(go.Bar(
            x=st.session_state.chart_data['Date'],
            y=st.session_state.chart_data['Response Time (s)'],
            name='Response Time',
            marker=dict(
                color=st.session_state.chart_data['Response Time (s)'],
                colorscale='Viridis',
                showscale=True
            )
        ))
        fig2.update_layout(
            title='⚡ Response Time Trend',
            xaxis_title='Date',
            yaxis_title='Response Time (seconds)',
            template='plotly_dark',
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
        )
        st.plotly_chart(fig2, use_container_width=True)

with tab3:
    st.markdown("## 📈 Live Statistics")

    # Real-time gauge charts
    col1, col2 = st.columns(2)

    with col1:
        # Message count gauge
        fig_gauge1 = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=st.session_state.message_count,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Messages Today", 'font': {'size': 24}},
            delta={'reference': 50, 'increasing': {'color': "#43e97b"}},
            gauge={
                'axis': {'range': [None, 100], 'tickwidth': 1, 'tickcolor': "white"},
                'bar': {'color': "#667eea"},
                'bgcolor': "white",
                'borderwidth': 2,
                'bordercolor': "gray",
                'steps': [
                    {'range': [0, 30], 'color': '#43e97b'},
                    {'range': [30, 70], 'color': '#4facfe'},
                    {'range': [70, 100], 'color': '#f093fb'}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 90
                }
            }
        ))
        fig_gauge1.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font={'color': "white", 'family': "Arial"}
        )
        st.plotly_chart(fig_gauge1, use_container_width=True)

    with col2:
        # Response time gauge
        avg_response = np.mean(st.session_state.response_times) if st.session_state.response_times else 0
        fig_gauge2 = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=avg_response,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Avg Response (s)", 'font': {'size': 24}},
            delta={'reference': 1.5, 'decreasing': {'color': "#43e97b"}},
            gauge={
                'axis': {'range': [None, 5], 'tickwidth': 1, 'tickcolor': "white"},
                'bar': {'color': "#f093fb"},
                'bgcolor': "white",
                'borderwidth': 2,
                'bordercolor': "gray",
                'steps': [
                    {'range': [0, 1], 'color': '#43e97b'},
                    {'range': [1, 3], 'color': '#4facfe'},
                    {'range': [3, 5], 'color': '#f5576c'}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 4
                }
            }
        ))
        fig_gauge2.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font={'color': "white", 'family': "Arial"}
        )
        st.plotly_chart(fig_gauge2, use_container_width=True)

    # Animated pie chart
    if st.session_state.messages:
        user_msgs = len([m for m in st.session_state.messages if m["role"] == "user"])
        ai_msgs = len([m for m in st.session_state.messages if m["role"] == "assistant"])

        fig_pie = go.Figure(data=[go.Pie(
            labels=['Your Messages', 'AI Messages'],
            values=[user_msgs, ai_msgs],
            hole=.4,
            marker=dict(colors=['#667eea', '#f093fb']),
            textinfo='label+percent',
            textfont=dict(size=16, color='white'),
            hovertemplate='<b>%{label}</b><br>Count: %{value}<br>Percent: %{percent}<extra></extra>'
        )])
        fig_pie.update_layout(
            title='💬 Message Distribution',
            template='plotly_dark',
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            showlegend=True,
            legend=dict(font=dict(color='white'))
        )
        st.plotly_chart(fig_pie, use_container_width=True)

    # Live activity feed
    st.markdown("### 🔴 Live Activity Feed")
    if st.session_state.response_times:
        activity_df = pd.DataFrame({
            'Message #': range(1, len(st.session_state.response_times) + 1),
            'Response Time': st.session_state.response_times
        })

        fig_activity = px.line(
            activity_df,
            x='Message #',
            y='Response Time',
            title='Response Time Over Session',
            markers=True
        )
        fig_activity.update_traces(
            line_color='#43e97b',
            marker=dict(size=10, color='#38f9d7', line=dict(width=2, color='white'))
        )
        fig_activity.update_layout(
            template='plotly_dark',
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            xaxis_title='Message Number',
            yaxis_title='Response Time (seconds)'
        )
        st.plotly_chart(fig_activity, use_container_width=True)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; animation: fadeIn 2s ease-out;'>
    <p style='color: white;'>🚀 Built with Streamlit & OpenAI | Made with ❤️</p>
</div>
""", unsafe_allow_html=True)
