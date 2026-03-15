import streamlit as st
import datetime

from core.models import SensorData
from engine.inference import InferenceEngine

# Page Config
st.set_page_config(
    page_title="EcoRoute Pro",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed"
)

@st.cache_resource
def get_inference_engine():
    return InferenceEngine()

engine = get_inference_engine()

# basic injected css for standard styling
st.markdown("""
<style>
    /* Google Fonts: Outfit for headers, Inter for data/body */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Outfit:wght@300;500;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif !important;
    }

    h1, h2, h3, h4, h5, h6, .hero-title, .output-action {
        font-family: 'Outfit', sans-serif !important;
    }

    /* Subdued, professional dark theme */
    .stApp {
        background-color: #0c0e12;
        background-image: 
            radial-gradient(ellipse at 10% 10%, rgba(37, 99, 235, 0.08) 0%, transparent 50%),
            radial-gradient(ellipse at 90% 90%, rgba(16, 185, 129, 0.05) 0%, transparent 50%);
        color: #e2e8f0;
    }

    /* Hide Streamlit Distractions */
    #MainMenu {visibility: hidden;}
    header {visibility: hidden !important;}
    footer {visibility: hidden;}
    [data-testid="stHeader"] {display: none;}
    [data-testid="stDecoration"] {display: none;}
    
    /* Hide default sidebar entirely since we are bringing inputs to main screen */
    [data-testid="collapsedControl"] {display: none;}
    
    .block-container {
        padding-top: 2rem !important;
        padding-bottom: 3rem !important;
        max-width: 1400px;
    }

    /* Typography Overrides */
    .hero-title {
        font-size: 2.75rem;
        font-weight: 800;
        letter-spacing: -1px;
        background: linear-gradient(90deg, #f8fafc 0%, #cbd5e1 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
    }
    
    .hero-subtitle {
        font-size: 1.1rem;
        color: #64748b;
        font-weight: 400;
        margin-bottom: 2rem;
        letter-spacing: 0.2px;
    }

    /* Sleek Mini-Telemetry Cards */
    .telemetry-card {
        background: rgba(26, 32, 44, 0.6);
        border: 1px solid rgba(255, 255, 255, 0.04);
        border-radius: 12px;
        padding: 20px 20px;
        height: 110px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
        position: relative;
        overflow: hidden;
    }
    
    .telemetry-card::before {
        content: '';
        position: absolute;
        top: 0; left: 0; width: 4px; height: 100%;
        background: #3b82f6;
        opacity: 0.5;
        border-radius: 4px 0 0 4px;
    }
    
    /* Variable card accents */
    .tc-price::before { background: #10b981; }
    .tc-solar::before { background: #f59e0b; }
    .tc-load::before { background: #ef4444; }
    .tc-battery::before { background: #8b5cf6; }

    .telemetry-card:hover {
        transform: translateY(-2px);
        background: rgba(30, 41, 59, 0.8);
        border-color: rgba(255, 255, 255, 0.08);
        box-shadow: 0 10px 20px -5px rgba(0, 0, 0, 0.3);
    }

    .t-label {
        font-size: 0.70rem;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        font-weight: 600;
        margin-bottom: 4px;
        display: flex;
        align-items: center;
        white-space: nowrap;
    }

    .t-value {
        font-size: 2rem;
        font-family: 'Outfit', sans-serif;
        font-weight: 700;
        color: #f8fafc;
        display: flex;
        align-items: baseline;
        line-height: 1;
    }

    .t-unit {
        font-size: 0.85rem;
        color: #64748b;
        margin-left: 4px;
        font-weight: 500;
        font-family: 'Inter', sans-serif;
    }

    /* Configuration Panel (Where sidebar used to be) */
    .config-panel {
        background: rgba(15, 23, 42, 0.5);
        border: 1px solid rgba(255, 255, 255, 0.05);
        border-radius: 16px;
        padding: 25px 30px;
        height: 100%;
    }
    
    .config-header {
        font-family: 'Outfit', sans-serif;
        font-weight: 700;
        font-size: 1.4rem;
        color: #f8fafc;
        margin-bottom: 4px;
    }
    
    .config-sub {
        color: #64748b;
        font-size: 0.85rem;
        margin-bottom: 24px;
    }

    /* Input Controls Overrides */
    div[data-baseweb="input"] {
        background-color: #0f172a !important;
        border-color: rgba(255,255,255,0.1) !important;
    }
    div[data-baseweb="select"] {
        background-color: #0f172a !important;
        border-color: rgba(255,255,255,0.1) !important;
    }

    /* Clean, Theme-Accurate Action Button */
    div.stButton > button {
        background-color: #10b981 !important;
        color: #ffffff !important;
        border: 1px solid rgba(16, 185, 129, 0.5) !important;
        border-radius: 6px !important;
        padding: 0.75rem 1.5rem !important; 
        font-family: 'Inter', sans-serif !important;
        font-weight: 600 !important;
        font-size: 1rem !important;
        width: 100% !important;
        transition: background-color 0.2s ease, border-color 0.2s ease !important;
        margin-top: 15px;
    }
    
    div.stButton > button:hover {
        background-color: #059669 !important; /* Slightly darker green on hover */
        border-color: #10b981 !important;
    }
    
    div.stButton > button:active {
        background-color: #047857 !important;
    }

    /* Output Inference Panel */
    .decision-wrapper {
        margin-top: 2rem;
        padding: 40px;
        border-radius: 16px;
        background: rgba(15, 23, 42, 0.6);
        border: 1px solid rgba(255,255,255,0.05);
        position: relative;
        overflow: hidden;
    }
    
    .decision-wrapper::after {
        content: '';
        position: absolute;
        top: 0; right: 0; width: 150px; height: 150px;
        background: radial-gradient(circle, rgba(16, 185, 129, 0.1) 0%, transparent 70%);
        border-radius: 50%;
        transform: translate(30%, -30%);
    }

    .output-label {
        color: #94a3b8;
        font-size: 0.85rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 8px;
    }

    .output-action {
        font-size: 2.8rem;
        color: #10b981;
        font-weight: 800;
        margin-bottom: 12px;
        letter-spacing: -0.5px;
        line-height: 1.1;
    }

    .output-reason {
        font-size: 1.1rem;
        color: #cbd5e1;
        line-height: 1.5;
        margin-bottom: 24px;
        font-weight: 400;
        max-width: 90%;
    }

    .output-rule-tag {
        display: inline-flex;
        align-items: center;
        background: rgba(16, 185, 129, 0.1);
        color: #34d399;
        padding: 6px 16px;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 500;
        border: 1px solid rgba(16, 185, 129, 0.2);
    }
    
    /* Tabs Customization */
    .stTabs [data-baseweb="tab-list"] {
        background-color: transparent;
        gap: 32px;
        border-bottom: 1px solid rgba(255,255,255,0.05);
    }
    
    .stTabs [data-baseweb="tab"] {
        padding-top: 16px;
        padding-bottom: 12px;
        color: #64748b;
        font-weight: 500;
        font-size: 0.95rem;
    }

    /* Diagnostics Log List */
    .log-container {
        background: rgba(15, 23, 42, 0.4);
        border: 1px solid rgba(255,255,255,0.03);
        border-radius: 8px;
        padding: 16px;
        font-family: inherit;
        max-height: 350px;
        overflow-y: auto;
    }
    .log-item { padding: 4px 0; font-size: 0.9rem; border-bottom: 1px solid rgba(255,255,255,0.02); }
    .log-item:last-child { border-bottom: none; }
    .log-fire { color: #10b981; font-weight: 600; display:flex; align-items:start; gap:8px;}
    .log-error { color: #ef4444; font-weight: 600; display:flex; align-items:start; gap:8px;}
    .log-trace { color: #64748b; font-size:0.85rem;}
    .log-normal { color: #94a3b8; margin-left:24px;}

</style>
""", unsafe_allow_html=True)


st.markdown('<div class="hero-title">EcoRoute Dashboard</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-subtitle">Energy Management Simulator</div>', unsafe_allow_html=True)

# Main 2-column layout: Config | Dashboard
main_col1, main_col2 = st.columns([1, 2.8], gap="large")

with main_col1:
    # telemetry inputs
    st.markdown('<div class="config-panel">', unsafe_allow_html=True)
    st.markdown('<div class="config-header">Telemetry Config</div>', unsafe_allow_html=True)
    st.markdown('<div class="config-sub">Inject mock sensor parameters</div>', unsafe_allow_html=True)
    
    mock_time = st.time_input("🕒 Local Time", datetime.time(14, 30))
    time_str = mock_time.strftime("%H:%M")
    
    st.write("")
    
    grid_price = st.slider("Spot Price (¢/kWh)", 0.0, 100.0, 35.0, 1.0)
    solar_watts = st.slider("Solar Generation (W)", 0.0, 10000.0, 4500.0, 100.0)
    home_load = st.slider("System Load (W)", 0.0, 8000.0, 2200.0, 100.0)
    battery_pct = st.slider("Battery SOC (%)", 0.0, 100.0, 85.0, 1.0)
    
    st.write("")
    weather = st.selectbox("External Weather", ["Clear", "Sunny", "Cloudy", "Rain", "Stormy", "Hurricane", "Extreme Heat"])

    st.write("")
    st.write("")
    evaluate_clicked = st.button("Synthesize Energy Route")
    
    st.markdown("<div style='margin-top:20px; padding-top:15px; border-top:1px solid rgba(255,255,255,0.05); color:#475569; font-size:0.75rem;'>EcoRoute Student Project<br>v1.0</div>", unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)


with main_col2:
    # Dashboard Value Row
    col_kpi1, col_kpi2, col_kpi3, col_kpi4, col_kpi5 = st.columns(5)
    
    with col_kpi1:
        st.markdown(f'''
        <div class="telemetry-card">
            <div class="t-label">Time Frame</div>
            <div class="t-value">{time_str}</div>
        </div>''', unsafe_allow_html=True)
    with col_kpi2:
        st.markdown(f'''
        <div class="telemetry-card tc-price">
            <div class="t-label">Grid Exchange</div>
            <div class="t-value">{grid_price}<span class="t-unit">¢/kWh</span></div>
        </div>''', unsafe_allow_html=True)
    with col_kpi3:
        st.markdown(f'''
        <div class="telemetry-card tc-solar">
            <div class="t-label">Solar Array</div>
            <div class="t-value">{int(solar_watts)}<span class="t-unit">W</span></div>
        </div>''', unsafe_allow_html=True)
    with col_kpi4:
        st.markdown(f'''
        <div class="telemetry-card tc-load">
            <div class="t-label">Live Load</div>
            <div class="t-value">{int(home_load)}<span class="t-unit">W</span></div>
        </div>''', unsafe_allow_html=True)
    with col_kpi5:
        st.markdown(f'''
        <div class="telemetry-card tc-battery">
            <div class="t-label">Internal Storage</div>
            <div class="t-value">{int(battery_pct)}<span class="t-unit">%</span></div>
        </div>''', unsafe_allow_html=True)


    if evaluate_clicked:
        raw_data = SensorData(
            time=time_str,
            grid_price=grid_price,
            solar_watts=solar_watts,
            home_load=home_load,
            battery_pct=battery_pct,
            weather=weather
        )
        
        with st.spinner("Executing Intelligent Rule Matching..."):
            decision, fuzzy_state, audit_log = engine.evaluate(raw_data)
            
        st.markdown(f'''
        <div class="decision-wrapper">
            <div class="output-label">Optimal Action Evaluated</div>
            <div class="output-action">{decision.action.replace("_", " ")}</div>
            <div class="output-reason">"{decision.reason}"</div>
            <div class="output-rule-tag">
                <svg style="width:16px; height:16px; margin-right:6px;" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z"></path></svg>
                Triggered by Rule: {decision.triggered_rule_id}
            </div>
        </div>
        ''', unsafe_allow_html=True)
        
        st.write("")
        
        tab1, tab2 = st.tabs(["Fuzzification Variables", "Inference Kernel Trace"])
        
        with tab1:
            st.json({
                "Time Phase": fuzzy_state.time_period,
                "Price Band": fuzzy_state.price_level,
                "Solar Production Limit": fuzzy_state.solar_output,
                "Load Classification": fuzzy_state.load_level,
                "Storage State": fuzzy_state.battery_level,
                "Forecast Risk": fuzzy_state.weather_condition
            })
            
        with tab2:
            st.markdown('<div class="log-container">', unsafe_allow_html=True)
            for log_line in audit_log:
                if "FIRE" in log_line.upper():
                    st.markdown(f'<div class="log-item log-fire"><svg width="18" height="18" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"></path></svg> <span>{log_line}</span></div>', unsafe_allow_html=True)
                elif "ERROR" in log_line.upper():
                    st.markdown(f'<div class="log-item log-error"><svg width="18" height="18" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path></svg> <span>{log_line}</span></div>', unsafe_allow_html=True)
                elif "---" in log_line:
                    st.markdown(f'<div class="log-item log-trace">{log_line}</div>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<div class="log-item log-normal">{log_line}</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

    else:
        st.markdown("""
            <div style="margin-top: 3rem; text-align: center; padding: 4rem 2rem; border-radius: 16px; background: rgba(15, 23, 42, 0.4); border: 1px dashed rgba(255,255,255,0.05);">
                <svg style="width:48px; height:48px; color:#475569; margin-bottom:16px;" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M9 3v2m6-2v2M9 19v2m6-2v2M5 9H3m2 6H3m18-6h-2m2 6h-2M7 19h10a2 2 0 002-2V7a2 2 0 00-2-2H7a2 2 0 00-2 2v10a2 2 0 002 2zM9 9h6v6H9V9z"></path></svg>
                <h3 style="font-family:'Outfit',sans-serif; color:#e2e8f0; font-size:1.3rem; margin-bottom: 8px;">System Ready for Input</h3>
                <p style="color:#64748b; font-size:0.95rem; max-width:400px; margin: 0 auto; line-height:1.5;">Configure specific Smart Grid sensor values in the Telemetry Config panel on the left, then click Synthesize Energy Route.</p>
            </div>
        """, unsafe_allow_html=True)
