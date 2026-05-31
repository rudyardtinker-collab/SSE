import streamlit as st
import json
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Procurement Engine", layout="wide")

def load_kearney_data():
    with open('kearney_dictionary.json', 'r', encoding='utf-8') as file:
        return json.load(file)

kearney_data = load_kearney_data()

# --- INITIALIZE APP MEMORY ---
if 'spend_database' not in st.session_state:
    st.session_state['spend_database'] = pd.DataFrame(columns=[
        "Category", "Demand Power", "Supply Power", "Chessboard Lever", "Strategic Potential", "Performance Today", "SRM Segment"
    ])

# --- HELPER FUNCTIONS ---
def get_chessboard_lever(demand_val, supply_val):
    d_val = int(demand_val)
    s_val = int(supply_val)
    for lever in kearney_data.get('chessboard_levers', []):
        coords = lever.get('grid_coordinates', {})
        if int(coords.get('x_demand', 0)) == d_val and int(coords.get('y_supply', 0)) == s_val:
            return lever.get('lever_name', 'Unknown')
    return "Unknown"

def get_srm_segment(val_score, risk_score):
    # Upgraded logic for 3x3 grid (Low: 1-3, Medium: 4-6, High: 7-9)
    v_type = "Low" if int(val_score) <= 3 else "Medium" if int(val_score) <= 6 else "High"
    r_type = "Low" if int(risk_score) <= 3 else "Medium" if int(risk_score) <= 6 else "High"
    
    for segment in kearney_data.get('srm_segments', []):
        if segment.get('strategic_potential') == v_type and segment.get('performance_today') == r_type:
            return segment.get('segment', 'Unknown')
    return "Unknown"

st.title("Strategic Procurement & SRM Dashboard")
st.markdown("### Advanced Digital Sourcing Architecture")
st.divider()

# --- SIDEBAR: BULK UPLOAD ENGINE ---
st.sidebar.header("📁 Bulk Portfolio Upload")
uploaded_file = st.sidebar.file_uploader("Upload Spend Data", type=['csv'])

if uploaded_file is not None:
    if st.sidebar.button("⚙️ Process Spreadsheet"):
        df = pd.read_csv(uploaded_file)
        # Note: Ensure your CSV columns match these headers exactly
        required_cols = ["Category", "Demand Power", "Supply Power", "Strategic Potential", "Performance Today"]
        if all(col in df.columns for col in required_cols):
            df['Chessboard Lever'] = df.apply(lambda row: get_chessboard_lever(row['Demand Power'], row['Supply Power']), axis=1)
            df['SRM Segment'] = df.apply(lambda row: get_srm_segment(row['Strategic Potential'], row['Performance Today']), axis=1)
            st.session_state['spend_database'] = pd.concat([st.session_state['spend_database'], df], ignore_index=True)
            st.sidebar.success(f"Successfully processed {len(df)} categories!")
        else:
            st.sidebar.error(f"Error: CSV must contain exactly these columns: {', '.join(required_cols)}")

st.sidebar.markdown("---")

# --- SIDEBAR: SINGLE CATEGORY ENTRY ---
st.sidebar.header("✏️ Single Category Entry")
category_name = st.sidebar.text_input("Category Name", "Study Trips")
demand_score = st.sidebar.slider("Our Demand Power", 1, 8, 8, key="cb_demand")
supply_score = st.sidebar.slider("Supplier Supply Power", 1, 8, 2, key="cb_supply")

st.sidebar.markdown("---")
# Upgraded sliders to 1-9 scale for perfect 3x3 divisibility
strat_score = st.sidebar.slider("Strategic Potential", 1, 9, 8, key="srm_val")
perf_score = st.sidebar.slider("Supplier Performance Today", 1, 9, 8, key="srm_risk")

if st.sidebar.button("💾 Save Single Category"):
    lever_name = get_chessboard_lever(demand_score, supply_score)
    srm_name = get_srm_segment(strat_score, perf_score)
    new_entry = pd.DataFrame({
        "Category": [category_name], "Demand Power": [demand_score], "Supply Power": [supply_score],
        "Chessboard Lever": [lever_name], "Strategic Potential": [strat_score], "Performance Today": [perf_score], "SRM Segment": [srm_name]
    })
    st.session_state['spend_database'] = pd.concat([st.session_state['spend_database'], new_entry], ignore_index=True)
    st.sidebar.success(f"Saved '{category_name}'!")

# --- GLOBAL CHART TOGGLE ---
view_all = st.checkbox("🌐 View All Saved Categories Matrix Footprint", value=False)

tab1, tab2 = st.tabs(["♟️ Purchasing Chessboard", "🤝 True SRM Matrix"])

# --- TAB 1: PURCHASING CHESSBOARD ---
with tab1:
    main_col, chart_col = st.columns([1, 1.5]) 
    
    with main_col:
        st.subheader("♟️ Strategy Deep Dive")
        
        if view_all and not st.session_state['spend_database'].empty:
            st.caption("Viewing Portfolio Mode")
            selected_cat = st.selectbox("Select a saved category:", st.session_state['spend_database']['Category'].unique(), key="cb_select")
            target_lever = st.session_state['spend_database'].loc[st.session_state['spend_database']['Category'] == selected_cat, 'Chessboard Lever'].iloc[0]
        else:
            st.caption("Viewing Live Slider Mode")
            target_lever = get_chessboard_lever(demand_score, supply_score)
            
        lever_details = next((item for item in kearney_data.get('chessboard_levers', []) if item.get("lever_name") == target_lever), None)
        
        if lever_details:
            st.info(
                f"**Quadrant:** {lever_details.get('quadrant', 'N/A')}\n\n"
                f"**Method:** *[Pending JSON Update]*\n\n"
                f"**Lever (1 of 64):** {lever_details.get('lever_name', 'N/A')}\n\n"
                f"---\n\n"
                f"**Theoretical Rationale:**\n{lever_details.get('academic_definition', 'N/A')}"
            )
            st.success(f"**Operational Action Plan:**\n{lever_details.get('strategic_action', 'N/A')}")
        else:
            st.error(f"⚠️ Strategy mapping failed. The system calculated lever: '{target_lever}'.")

    with chart_col:
        st.subheader("The Purchasing Chessboard Matrix")
        if view_all and not st.session_state['spend_database'].empty:
            plot_df = st.session_state['spend_database']
        else:
            plot_df = pd.DataFrame({'Demand Power': [demand_score], 'Supply Power': [supply_score], 'Category': [category_name], 'Chessboard Lever': [get_chessboard_lever(demand_score, supply_score)]})
            
        fig = px.scatter(plot_df, x='Demand Power', y='Supply Power', text='Category', range_x=[0, 9], range_y=[0, 9], hover_data=['Category', 'Chessboard Lever'] if 'Chessboard Lever' in plot_df.columns else None)
        fig.update_traces(marker=dict(size=18, color='#FF4B4B', line=dict(width=2, color='DarkSlateGrey')), textposition='top center')
        
        fig.add_shape(type="line", x0=4.5, y0=0, x1=4.5, y1=9, line=dict(color="Gray", width=2, dash="dash"))
        fig.add_shape(type="line", x0=0, y0=4.5, x1=9, y1=4.5, line=dict(color="Gray", width=2, dash="dash"))
        
        fig.add_annotation(x=2.25, y=2.25, text="<b>Manage Spend</b>", showarrow=False, font=dict(size=22, color="rgba(180, 180, 180, 0.4)"))
        fig.add_annotation(x=6.75, y=2.25, text="<b>Leverage Competition</b>", showarrow=False, font=dict(size=22, color="rgba(180, 180, 180, 0.4)"))
        fig.add_annotation(x=2.25, y=6.75, text="<b>Change Nature of Demand</b>", showarrow=False, font=dict(size=22, color="rgba(180, 180, 180, 0.4)"))
        fig.add_annotation(x=6.75, y=6.75, text="<b>Seek Joint Advantage</b>", showarrow=False, font=dict(size=22, color="rgba(180, 180, 180, 0.4)"))
        
        fig.update_layout(xaxis=dict(title="Our Demand Power", tickmode='linear', tick0=1, dtick=1), yaxis=dict(title="Supplier Power", tickmode='linear', tick0=1, dtick=1), height=650, plot_bgcolor='white')
        st.plotly_chart(fig, use_container_width=True)

# --- TAB 2: TRUE SRM MATRIX ---
with tab2:
    srm_main, srm_chart = st.columns([1, 1.5])
    
    with srm_main:
        st.subheader("🤝 SRM Deep Dive")
        
        if view_all and not st.session_state['spend_database'].empty:
            st.caption("Viewing Portfolio Mode")
            selected_srm_cat = st.selectbox("Select a saved category:", st.session_state['spend_database']['Category'].unique(), key="srm_select")
            target_srm = st.session_state['spend_database'].loc[st.session_state['spend_database']['Category'] == selected_srm_cat, 'SRM Segment'].iloc[0]
        else:
            st.caption("Viewing Live Slider Mode")
            target_srm = get_srm_segment(strat_score, perf_score)
            
        srm_details = next((item for item in kearney_data.get('srm_segments', []) if item.get("segment") == target_srm), None)
        
        if srm_details:
            st.info(
                f"**Cluster:** {srm_details.get('cluster', 'N/A')}\n\n"
                f"**Interaction Model:** {srm_details.get('segment', 'N/A')}\n\n"
                f"---\n\n"
                f"**Philosophy:**\n{srm_details.get('srm_philosophy', 'N/A')}"
            )
            st.success(f"**Action Plan:**\n{srm_details.get('srm_action', 'N/A')}")
        else:
            st.error(f"⚠️ SRM mapping failed. The system calculated segment: '{target_srm}'. Upload TrueSRM JSON to fix.")

    with srm_chart:
        st.subheader("TrueSRM 3x3 Value-Creation Matrix")
        if view_all and not st.session_state['spend_database'].empty:
            srm_plot_df = st.session_state['spend_database']
        else:
            srm_plot_df = pd.DataFrame({'Strategic Potential': [strat_score], 'Performance Today': [perf_score], 'Category': [category_name], 'SRM Segment': [get_srm_segment(strat_score, perf_score)]})
            
        fig_srm = px.scatter(srm_plot_df, x='Strategic Potential', y='Performance Today', text='Category', range_x=[0, 9], range_y=[0, 9], hover_data=['Category', 'SRM Segment'] if 'SRM Segment' in srm_plot_df.columns else None)
        fig_srm.update_traces(marker=dict(size=18, color='#00CC96', line=dict(width=2, color='DarkSlateGrey')), textposition='top center')
        
        # 3x3 Grid Lines
        fig_srm.add_shape(type="line", x0=3, y0=0, x1=3, y1=9, line=dict(color="Gray", width=2, dash="dash"))
        fig_srm.add_shape(type="line", x0=6, y0=0, x1=6, y1=9, line=dict(color="Gray", width=2, dash="dash"))
        fig_srm.add_shape(type="line", x0=0, y0=3, x1=9, y1=3, line=dict(color="Gray", width=2, dash="dash"))
        fig_srm.add_shape(type="line", x0=0, y0=6, x1=9, y1=6, line=dict(color="Gray", width=2, dash="dash"))
        
        # 9-Box Watermarks (Placeholders based on standard Kearney TrueSRM structure)
        # Top Row (High Performance)
        fig_srm.add_annotation(x=1.5, y=7.5, text="<b>Influence</b>", showarrow=False, font=dict(size=18, color="rgba(180, 180, 180, 0.4)"))
        fig_srm.add_annotation(x=4.5, y=7.5, text="<b>Invest</b>", showarrow=False, font=dict(size=18, color="rgba(180, 180, 180, 0.4)"))
        fig_srm.add_annotation(x=7.5, y=7.5, text="<b>Integrate</b>", showarrow=False, font=dict(size=18, color="rgba(180, 180, 180, 0.4)"))
        
        # Middle Row (Medium Performance)
        fig_srm.add_annotation(x=1.5, y=4.5, text="<b>Mitigate</b>", showarrow=False, font=dict(size=18, color="rgba(180, 180, 180, 0.4)"))
        fig_srm.add_annotation(x=4.5, y=4.5, text="<b>Develop</b>", showarrow=False, font=dict(size=18, color="rgba(180, 180, 180, 0.4)"))
        fig_srm.add_annotation(x=7.5, y=4.5, text="<b>Sustain</b>", showarrow=False, font=dict(size=18, color="rgba(180, 180, 180, 0.4)"))
        
        # Bottom Row (Low Performance)
        fig_srm.add_annotation(x=1.5, y=1.5, text="<b>Eliminate</b>", showarrow=False, font=dict(size=18, color="rgba(180, 180, 180, 0.4)"))
        fig_srm.add_annotation(x=4.5, y=1.5, text="<b>Decrease</b>", showarrow=False, font=dict(size=18, color="rgba(180, 180, 180, 0.4)"))
        fig_srm.add_annotation(x=7.5, y=1.5, text="<b>Harvest</b>", showarrow=False, font=dict(size=18, color="rgba(180, 180, 180, 0.4)"))
        
        fig_srm.update_layout(xaxis=dict(title="Strategic Potential", tickmode='linear', tick0=1, dtick=1), yaxis=dict(title="Supplier Performance Today", tickmode='linear', tick0=1, dtick=1), height=650, plot_bgcolor='white')
        st.plotly_chart(fig_srm, use_container_width=True)

# --- MASTER DATABASE VIEW ---
st.divider()
st.subheader("🗄️ Spend Portfolio Database")
if not st.session_state['spend_database'].empty:
    st.dataframe(st.session_state['spend_database'], use_container_width=True, hide_index=True)
else:
    st.caption("Upload a CSV file or use the single entry tool to build your dataset.")