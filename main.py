import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import random
from datetime import datetime
import base64

# Set page config
st.set_page_config(
    page_title="BMS Dashboard Pro",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for modern UI
st.markdown("""
    <style>
    :root {
        --primary: #6366f1;
        --primary-hover: #4f46e5;
        --secondary: #10b981;
        --dark: #1e293b;
        --darker: #0f172a;
        --light: #f8fafc;
        --card-bg: #1e293b;
        --card-border: #334155;
    }
    
    * {
        transition: all 0.2s ease;
    }
    
    .main {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
        color: var(--light);
    }
    
    .st-bb, .st-b7 {
        background-color: var(--darker) !important;
    }
    
    .st-at, .st-eb, .st-dh {
        background-color: var(--dark) !important;
        border: 1px solid var(--card-border) !important;
    }
    
    .stTextInput>div>div>input, 
    .stNumberInput>div>div>input, 
    .stSelectbox>div>div>select {
        color: var(--light) !important;
        background-color: var(--dark) !important;
        border: 1px solid var(--card-border) !important;
    }
    
    .stButton>button {
        background-color: var(--primary) !important;
        color: white !important;
        border-radius: 8px !important;
        padding: 0.5rem 1.5rem !important;
        border: none !important;
        font-weight: 500 !important;
    }
    
    .stButton>button:hover {
        background-color: var(--primary-hover) !important;
        transform: translateY(-2px);
        box-shadow: 0 4px 6px rgba(0,0,0,0.1) !important;
    }
    
    .metric-card {
        background: var(--card-bg);
        border-radius: 12px;
        padding: 1.5rem;
        border: 1px solid var(--card-border);
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
    }
    
    .metric-card h3 {
        color: #94a3b8;
        font-size: 0.9rem;
        margin-bottom: 0.5rem;
    }
    
    .metric-card .value {
        font-size: 1.8rem;
        font-weight: 700;
        color: white;
    }
    
    .metric-card .delta {
        font-size: 0.9rem;
    }
    
    .download-btn {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        padding: 0.6rem 1.5rem;
        background-color: var(--secondary);
        color: white !important;
        text-decoration: none;
        border-radius: 8px;
        font-weight: 500;
        margin: 0.5rem 0;
        border: none;
        cursor: pointer;
        width: fit-content;
    }
    
    .download-btn:hover {
        background-color: #059669;
        color: white !important;
        transform: translateY(-2px);
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    
    .download-btn i {
        margin-right: 8px;
    }
    
    .download-section {
        background: var(--card-bg);
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1.5rem 0;
        border: 1px solid var(--card-border);
    }
    
    .section-header {
        font-size: 1.5rem;
        font-weight: 700;
        margin-bottom: 1rem;
        color: white;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    .section-header i {
        font-size: 1.3rem;
    }
    
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
    }
    
    .stTabs [data-baseweb="tab"] {
        padding: 0.5rem 1rem;
        border-radius: 8px !important;
        background: var(--card-bg) !important;
        border: 1px solid var(--card-border) !important;
    }
    
    .stTabs [aria-selected="true"] {
        background: var(--primary) !important;
        color: white !important;
    }
    
    .stExpander [data-baseweb="expander-header"] {
        background: var(--card-bg) !important;
        border-radius: 8px !important;
        border: 1px solid var(--card-border) !important;
    }
    
    .stDataFrame {
        border-radius: 8px !important;
        border: 1px solid var(--card-border) !important;
    }
    
    .footer {
        text-align: center;
        color: #64748b;
        padding: 1.5rem;
        margin-top: 2rem;
        font-size: 0.9rem;
    }
    </style>
    """, unsafe_allow_html=True)

# Function to create download link
def get_table_download_link(df, filename="data.csv", button_label="Download CSV"):
    csv = df.to_csv(index=False)
    b64 = base64.b64encode(csv.encode()).decode()
    href = f'''
    <div class="download-section">
        <h3 style="margin-top: 0; margin-bottom: 1rem;">Data Export</h3>
        <a class="download-btn" href="data:file/csv;base64,{b64}" download="{filename}">
            <i>📥</i>{button_label}
        </a>
    </div>
    '''
    return href

# App title
st.markdown("""
    <div style="display: flex; align-items: center; gap: 1rem; margin-bottom: 1.5rem;">
        <h1 style="margin: 0; font-size: 2rem; font-weight: 800; background: linear-gradient(90deg, #6366f1, #8b5cf6);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;">Battery Management System</h1>
        <div style="font-size: 1.5rem;">⚡</div>
    </div>
    """, unsafe_allow_html=True)

# Initialize session state
if 'cells_data' not in st.session_state:
    st.session_state.cells_data = {}
if 'task_dict' not in st.session_state:
    st.session_state.task_dict = {}
if 'task_list' not in st.session_state:
    st.session_state.task_list = []
if 'simulation_running' not in st.session_state:
    st.session_state.simulation_running = False
if 'simulation_data' not in st.session_state:
    st.session_state.simulation_data = pd.DataFrame()

# Sidebar for input
with st.sidebar:
    st.markdown("""
        <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 1.5rem;">
            <div style="font-size: 1.5rem;">⚙️</div>
            <h2 style="margin: 0; font-size: 1.3rem;">System Configuration</h2>
        </div>
        """, unsafe_allow_html=True)
    
    # Cell Configuration
    with st.expander("🔋 Cell Configuration", expanded=True):
        number_of_cell = st.number_input("Number of cells", min_value=1, max_value=100, value=4, step=1)
        
        list_of_cell = []
        cols = st.columns(2)
        for i in range(number_of_cell):
            with cols[i%2]:
                cell_type = st.selectbox(f"Cell {i+1} type", ["lfp", "ncm", "lto"], key=f"cell_type_{i}")
                list_of_cell.append(cell_type)
        
        if st.button("Configure Cells", key="configure_cells"):
            cells_data = {}
            for idx, cell_type in enumerate(list_of_cell, start=1):
                cell_key = f"cell_{idx}_{cell_type}"
                
                voltage = 3.2 if cell_type == "lfp" else (3.6 if cell_type == "ncm" else 2.4)
                min_voltage = 2.8 if cell_type == "lfp" else (3.2 if cell_type == "ncm" else 1.8)
                max_voltage = 3.6 if cell_type == "lfp" else (4.0 if cell_type == "ncm" else 2.8)
                current = 0.0
                temp = round(random.uniform(25, 40), 1)
                capacity = round(voltage * current, 2)
                
                cells_data[cell_key] = {
                    "voltage": voltage,
                    "current": current,
                    "temp": temp,
                    "capacity": capacity,
                    "min_voltage": min_voltage,
                    "max_voltage": max_voltage,
                    "soc": 50,
                    "soh": 100,
                    "impedance": round(random.uniform(0.01, 0.05), 4)
                }
            
            st.session_state.cells_data = cells_data
            st.success("Cells configured successfully!")
    
    # Task Configuration
    with st.expander("⚡ Task Configuration", expanded=True):
        task_number = st.number_input("Number of tasks", min_value=1, max_value=10, value=1, step=1)
        
        task_dict = {}
        list_task = []
        
        for i in range(task_number):
            with st.expander(f"Task {i+1}", expanded=(i==0)):
                task_type = st.selectbox(
                    "Task type",
                    ["CC_CV", "IDLE", "CC_CD"],
                    key=f"task_type_{i}"
                )
                
                task_key = f"task_{i+1}"
                task_data = {"task_type": task_type}
                
                if task_type == "CC_CV":
                    cc_cp = st.text_input("CC value (A) or CP value (W)", "5A", key=f"cc_cp_{i}")
                    cv_voltage = st.number_input("CV voltage (V)", min_value=2.0, max_value=4.5, value=3.7, step=0.1, key=f"cv_voltage_{i}")
                    current = st.number_input("Current (A)", min_value=0.0, max_value=50.0, value=5.0, step=0.1, key=f"current_{i}")
                    capacity = st.number_input("Capacity (Ah)", min_value=0.0, max_value=1000.0, value=50.0, step=1.0, key=f"capacity_{i}")
                    time_seconds = st.number_input("Time (seconds)", min_value=1, max_value=86400, value=3600, step=1, key=f"time_seconds_{i}")
                    
                    task_data.update({
                        "cc_cp": cc_cp,
                        "cv_voltage": cv_voltage,
                        "current": current,
                        "capacity": capacity,
                        "time_seconds": time_seconds
                    })
                
                elif task_type == "IDLE":
                    time_seconds = st.number_input("Time (seconds)", min_value=1, max_value=86400, value=600, step=1, key=f"time_seconds_{i}")
                    task_data.update({"time_seconds": time_seconds})
                
                elif task_type == "CC_CD":
                    cc_cp = st.text_input("CC value (A) or CP value (W)", "5A", key=f"cc_cp_{i}")
                    voltage = st.number_input("Voltage (V)", min_value=2.0, max_value=4.5, value=3.7, step=0.1, key=f"voltage_{i}")
                    capacity = st.number_input("Capacity (Ah)", min_value=0.0, max_value=1000.0, value=50.0, step=1.0, key=f"capacity_{i}")
                    time_seconds = st.number_input("Time (seconds)", min_value=1, max_value=86400, value=3600, step=1, key=f"time_seconds_{i}")
                    
                    task_data.update({
                        "cc_cp": cc_cp,
                        "voltage": voltage,
                        "capacity": capacity,
                        "time_seconds": time_seconds
                    })
                
                task_dict[task_key] = task_data
                list_task.append(task_type)
        
        if st.button("Configure Tasks", key="configure_tasks"):
            st.session_state.task_dict = task_dict
            st.session_state.task_list = list_task
            st.success("Tasks configured successfully!")
    
    # Simulation Control
    with st.expander("🔄 Simulation Control"):
        col1, col2 = st.columns(2)
        with col1:
            if st.button("▶️ Start Simulation", key="start_sim"):
                st.session_state.simulation_running = True
                st.session_state.simulation_start_time = datetime.now()
                
                # Generate simulation data
                time_points = 100
                sim_data = []
                for i in range(time_points):
                    for cell_key, cell_data in st.session_state.cells_data.items():
                        new_voltage = max(cell_data["min_voltage"], 
                                        min(cell_data["max_voltage"], 
                                            cell_data["voltage"] + random.uniform(-0.1, 0.1)))
                        new_current = max(0, min(10, cell_data["current"] + random.uniform(-0.5, 0.5)))
                        new_temp = max(25, min(50, cell_data["temp"] + random.uniform(-0.5, 0.5)))
                        new_soc = max(0, min(100, cell_data["soc"] + random.uniform(-1, 1)))
                        
                        sim_data.append({
                            "time": i,
                            "cell": cell_key,
                            "voltage": new_voltage,
                            "current": new_current,
                            "temp": new_temp,
                            "soc": new_soc,
                            "capacity": new_voltage * new_current,
                            "impedance": cell_data["impedance"] * (1 + random.uniform(-0.01, 0.01))
                        })
                
                st.session_state.simulation_data = pd.DataFrame(sim_data)
                st.success("Simulation started!")
        
        with col2:
            if st.button("⏹️ Stop Simulation", key="stop_sim"):
                st.session_state.simulation_running = False
                st.warning("Simulation stopped!")

# Main dashboard layout
tab1, tab2, tab3 = st.tabs(["📊 Dashboard", "🔋 Cell Details", "📈 Analytics"])

with tab1:
    # KPI Cards
    st.markdown('<div class="section-header"><i>📊</i> System Overview</div>', unsafe_allow_html=True)
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        with st.container():
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            st.markdown('<h3>Total Cells</h3>', unsafe_allow_html=True)
            st.markdown(f'<div class="value">{len(st.session_state.cells_data)}</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        with st.container():
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            st.markdown('<h3>Avg Voltage</h3>', unsafe_allow_html=True)
            avg_voltage = np.mean([cell["voltage"] for cell in st.session_state.cells_data.values()]) if st.session_state.cells_data else 0
            st.markdown(f'<div class="value">{avg_voltage:.2f}<span class="delta">V</span></div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
    
    with col3:
        with st.container():
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            st.markdown('<h3>Avg Temperature</h3>', unsafe_allow_html=True)
            avg_temp = np.mean([cell["temp"] for cell in st.session_state.cells_data.values()]) if st.session_state.cells_data else 0
            st.markdown(f'<div class="value">{avg_temp:.1f}<span class="delta">°C</span></div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
    
    with col4:
        with st.container():
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            st.markdown('<h3>Total Capacity</h3>', unsafe_allow_html=True)
            total_capacity = sum([cell["capacity"] for cell in st.session_state.cells_data.values()]) if st.session_state.cells_data else 0
            st.markdown(f'<div class="value">{total_capacity:.1f}<span class="delta">Wh</span></div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
    
    # 3D Visualization
    if st.session_state.cells_data:
        st.markdown('<div class="section-header"><i>🌐</i> 3D Cell Visualization</div>', unsafe_allow_html=True)
        
        cell_names = list(st.session_state.cells_data.keys())
        voltages = [cell["voltage"] for cell in st.session_state.cells_data.values()]
        temps = [cell["temp"] for cell in st.session_state.cells_data.values()]
        socs = [cell["soc"] for cell in st.session_state.cells_data.values()]
        sizes = [cell["capacity"]*10 for cell in st.session_state.cells_data.values()]
        
        fig_3d = go.Figure(data=[go.Scatter3d(
            x=voltages,
            y=temps,
            z=socs,
            mode='markers',
            marker=dict(
                size=sizes,
                color=socs,
                colorscale='Viridis',
                opacity=0.8,
                colorbar=dict(title='SOC %')
            ),
            text=cell_names,
            hoverinfo='text+x+y+z'
        )])
        
        fig_3d.update_layout(
            scene=dict(
                xaxis_title='Voltage (V)',
                yaxis_title='Temperature (°C)',
                zaxis_title='State of Charge (%)',
                bgcolor='rgba(0,0,0,0)'
            ),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='white'),
            margin=dict(l=0, r=0, b=0, t=0),
            height=600
        )
        
        st.plotly_chart(fig_3d, use_container_width=True)
    
    # Real-time charts
    if st.session_state.simulation_running and not st.session_state.simulation_data.empty:
        st.markdown('<div class="section-header"><i>📈</i> Real-time Monitoring</div>', unsafe_allow_html=True)
        
        fig_voltage = px.line(
            st.session_state.simulation_data,
            x="time",
            y="voltage",
            color="cell",
            title="Cell Voltage Over Time",
            template="plotly_dark"
        )
        fig_voltage.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)'
        )
        st.plotly_chart(fig_voltage, use_container_width=True)
        
        col1, col2 = st.columns(2)
        with col1:
            fig_temp = px.line(
                st.session_state.simulation_data,
                x="time",
                y="temp",
                color="cell",
                title="Cell Temperature Over Time",
                template="plotly_dark"
            )
            fig_temp.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)'
            )
            st.plotly_chart(fig_temp, use_container_width=True)
        
        with col2:
            fig_soc = px.line(
                st.session_state.simulation_data,
                x="time",
                y="soc",
                color="cell",
                title="State of Charge Over Time",
                template="plotly_dark"
            )
            fig_soc.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)'
            )
            st.plotly_chart(fig_soc, use_container_width=True)
        
        st.markdown(get_table_download_link(
            st.session_state.simulation_data,
            "simulation_data.csv",
            "Download Simulation Data"
        ), unsafe_allow_html=True)

with tab2:
    if st.session_state.cells_data:
        st.markdown('<div class="section-header"><i>🔋</i> Cell Details</div>', unsafe_allow_html=True)
        
        cell_data_list = []
        for cell_key, cell_data in st.session_state.cells_data.items():
            row = {
                "Cell ID": cell_key,
                "Type": cell_key.split('_')[2],
                "Voltage (V)": cell_data["voltage"],
                "Current (A)": cell_data["current"],
                "Temp (°C)": cell_data["temp"],
                "Capacity (Wh)": cell_data["capacity"],
                "SOC (%)": cell_data["soc"],
                "SOH (%)": cell_data["soh"],
                "Impedance (Ω)": cell_data["impedance"]
            }
            cell_data_list.append(row)
        
        df_cells = pd.DataFrame(cell_data_list)
        st.dataframe(df_cells, use_container_width=True)
        
        st.markdown(get_table_download_link(
            df_cells,
            "cell_configuration.csv",
            "Download Cell Data"
        ), unsafe_allow_html=True)
        
        selected_cell = st.selectbox("Select cell for detailed analysis", list(st.session_state.cells_data.keys()))
        
        if selected_cell:
            cell_data = st.session_state.cells_data[selected_cell]
            
            col1, col2 = st.columns(2)
            with col1:
                fig_gauge = go.Figure(go.Indicator(
                    mode = "gauge+number",
                    value = cell_data["voltage"],
                    domain = {'x': [0, 1], 'y': [0, 1]},
                    title = {'text': "Voltage (V)"},
                    gauge = {
                        'axis': {'range': [cell_data["min_voltage"], cell_data["max_voltage"]]},
                        'bar': {'color': "#6366f1"},
                        'steps': [
                            {'range': [cell_data["min_voltage"], cell_data["min_voltage"]*1.1], 'color': "#ef4444"},
                            {'range': [cell_data["min_voltage"]*1.1, cell_data["max_voltage"]*0.9], 'color': "#f59e0b"},
                            {'range': [cell_data["max_voltage"]*0.9, cell_data["max_voltage"]], 'color': "#10b981"}
                        ],
                        'threshold': {
                            'line': {'color': "white", 'width': 4},
                            'thickness': 0.75,
                            'value': cell_data["voltage"]}
                    }
                ))
                fig_gauge.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    font={'color': "white"},
                    height=300
                )
                st.plotly_chart(fig_gauge, use_container_width=True)
            
            with col2:
                fig_soc_gauge = go.Figure(go.Indicator(
                    mode = "gauge+number",
                    value = cell_data["soc"],
                    domain = {'x': [0, 1], 'y': [0, 1]},
                    title = {'text': "State of Charge (%)"},
                    gauge = {
                        'axis': {'range': [0, 100]},
                        'bar': {'color': "#8b5cf6"},
                        'steps': [
                            {'range': [0, 20], 'color': "#ef4444"},
                            {'range': [20, 80], 'color': "#f59e0b"},
                            {'range': [80, 100], 'color': "#10b981"}
                        ],
                        'threshold': {
                            'line': {'color': "white", 'width': 4},
                            'thickness': 0.75,
                            'value': cell_data["soc"]}
                    }
                ))
                fig_soc_gauge.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    font={'color': "white"},
                    height=300
                )
                st.plotly_chart(fig_soc_gauge, use_container_width=True)
            
            fig_polar = go.Figure()
            fig_polar.add_trace(go.Scatterpolar(
                r=[cell_data["voltage"], cell_data["current"], cell_data["temp"], cell_data["soc"], cell_data["soh"], cell_data["voltage"]],
                theta=['Voltage', 'Current', 'Temperature', 'SOC', 'SOH', 'Voltage'],
                fill='toself',
                name='Cell Status',
                line_color='#6366f1'
            ))
            fig_polar.update_layout(
                polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
                showlegend=True,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font={'color': "white"},
                height=400
            )
            st.plotly_chart(fig_polar, use_container_width=True)

with tab3:
    if st.session_state.simulation_running and not st.session_state.simulation_data.empty:
        st.markdown('<div class="section-header"><i>📊</i> Advanced Analytics</div>', unsafe_allow_html=True)
        
        st.markdown('<div class="section-header"><i>🔗</i> Parameter Correlations</div>', unsafe_allow_html=True)
        numeric_cols = st.session_state.simulation_data.select_dtypes(include=[np.number]).columns
        corr_matrix = st.session_state.simulation_data[numeric_cols].corr()
        
        fig_heatmap = go.Figure(data=go.Heatmap(
            z=corr_matrix,
            x=corr_matrix.columns,
            y=corr_matrix.columns,
            colorscale='Viridis',
            hoverongaps=False
        ))
        fig_heatmap.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font={'color': "white"},
            height=600
        )
        st.plotly_chart(fig_heatmap, use_container_width=True)
        
        st.markdown('<div class="section-header"><i>📐</i> Multivariate Analysis</div>', unsafe_allow_html=True)
        fig_parallel = px.parallel_coordinates(
            st.session_state.simulation_data,
            color="voltage",
            dimensions=["voltage", "current", "temp", "soc", "impedance"],
            color_continuous_scale=px.colors.diverging.Tealrose,
            template="plotly_dark"
        )
        fig_parallel.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)'
        )
        st.plotly_chart(fig_parallel, use_container_width=True)
        
        st.markdown('<div class="section-header"><i>📋</i> Statistical Summary</div>', unsafe_allow_html=True)
        st.dataframe(st.session_state.simulation_data.describe(), use_container_width=True)
        
        st.markdown(get_table_download_link(
            st.session_state.simulation_data,
            "full_simulation_data.csv",
            "Download Complete Dataset"
        ), unsafe_allow_html=True)
    else:
        st.warning("No simulation data available. Start a simulation first.")

# Footer
st.markdown("""
    <div class="footer">
        <p>Battery Management System Pro • Powered by Streamlit</p>
        <p>Advanced monitoring and analytics platform</p>
    </div>
    """, unsafe_allow_html=True)