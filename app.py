import streamlit as st
import pandas as pd
import plotly.express as px
from plotly.subplots import make_subplots
import plotly.graph_objects as go

# colors
COLORS = {'primary': '#e63946', 'secondary': '#f4a261', 'tertiary': '#2a9d8f', 'quaternary': '#264653'}
COLOR_SCALE = ['#264653', '#2a9d8f', '#e9c46a', '#f4a261', '#e63946']
HEATMAP_SCALE = ['#fff7bc', '#fee391', '#fec44f', '#fe9929', '#ec7014', '#cc4c02', '#8c2d04']

st.set_page_config(layout="wide", page_title="GTD Map", page_icon="🌍")

# session state
if 'selected_country' not in st.session_state:
    st.session_state.selected_country = None
if 'selected_groups' not in st.session_state:
    st.session_state.selected_groups = []
if 'acknowledged_disclaimer' not in st.session_state:
    st.session_state.acknowledged_disclaimer = False

@st.cache_data
def load_data():
    df = pd.read_csv('globalterrorismdbfull.csv', encoding='latin1', low_memory=False)
    cols = ['iyear', 'country_txt', 'city', 'latitude', 'longitude', 'attacktype1_txt', 'nkill', 'nwound', 'gname']
    df = df[cols].dropna(subset=['latitude', 'longitude'])
    df = df[(df['latitude'] != 0) | (df['longitude'] != 0)]
    df = df[df['city'].str.lower() != 'unknown']
    df = df[df['gname'].str.lower() != 'unknown']
    df['nkill'] = df['nkill'].fillna(0)
    df['nwound'] = df['nwound'].fillna(0)
    df['total_casualties'] = df['nkill'] + df['nwound']
    df = df.rename(columns={'latitude': 'lat', 'longitude': 'lon'})
    return df

# disclaimer screen - start of dashboard
if not st.session_state.acknowledged_disclaimer:
    st.markdown("<h1 style='text-align: center;'>⚠️ Data Limitations & Usage Notice</h1>", unsafe_allow_html=True)
    st.markdown("<h3 style='text-align: center; color: #888;'>Global Terrorism Database (GTD)</h3>", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 3, 1])
    with col2:
        st.error("**🚫 Do NOT use this data for:**\n\n• Legal proceedings or criminal investigations\n\n• Confirming identities of individuals\n\n• Drawing conclusions beyond what's explicitly in the data")
        
        st.warning("**📊 Known Data Issues:**\n\n• **1993 is completely missing** (85% data loss)\n\n• **Media bias** - More coverage = more likely recorded\n\n• **Regional differences** - Data quality varies by country\n\n• **Gets better over time** - Recent years more complete\n\n• **Missing casualty info** - Blank when unverifiable")
        
        st.info("**📚 Dataset Information:**\n\n• **Source:** University of Maryland START consortium\n\n• **Coverage:** 1970-2020 (excluding 1993)\n\n• **Total incidents:** 209,706\n\n• **Use:** Academic/research purposes only")
        
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("✅ I understand - let me explore the data", type="primary", use_container_width=True):
            st.session_state.acknowledged_disclaimer = True
            st.rerun()
    st.stop()

# load data
df = load_data()
min_year = int(df['iyear'].min())
max_year = int(df['iyear'].max())

st.title("🌍 Global Terrorism Database - Interactive Map")
view_mode = st.radio("View Mode", ["Country View", "Group Activity View"], horizontal=True)
year_range = st.slider("Time Range", min_year, max_year, (min_year, max_year))
df_filtered = df[(df['iyear'] >= year_range[0]) & (df['iyear'] <= year_range[1])]

# sidebar
with st.sidebar:
    if view_mode == "Country View":
        st.header("Map Settings")
        map_type = st.radio("Map Type", ["Clustered", "Heatmap", "Individual Dots"])
        st.markdown("---")
        st.header("Filter by Country")
        country_counts = df_filtered['country_txt'].value_counts()
        country_options = ['All Countries'] + [f"{c} ({country_counts[c]:,})" for c in country_counts.index]
        default_idx = 0
        if st.session_state.selected_country in country_counts.index:
            for i, opt in enumerate(country_options):
                if opt.startswith(st.session_state.selected_country + ' ('):
                    default_idx = i
                    break
        selected = st.selectbox("Country", country_options, index=default_idx)
        st.session_state.selected_country = None if selected == 'All Countries' else selected.split(' (')[0]
    else:
        st.header("Select Groups")
        group_counts = df_filtered['gname'].value_counts()
        selected_groups = st.multiselect("Groups to display (max 5)", options=group_counts.index.tolist(), default=st.session_state.selected_groups, format_func=lambda x: f"{x} ({group_counts[x]:,})", max_selections=5)
        st.session_state.selected_groups = selected_groups
        if not selected_groups:
            st.warning("Select groups to see map")
    
    st.markdown("---")
    st.info(f"Total: {len(df_filtered):,} incidents")
    st.markdown("---")
    with st.expander("⚠️ Data Limitations Reminder"):
        st.caption("**Key Limitations:**\n- 1993 data excluded (85% loss)\n- Media attention bias\n- Regional data accessibility varies\n- Casualty data may be incomplete\n- Not for legal use or identity confirmation")

# filter data
if view_mode == "Country View":
    map_df = df_filtered[df_filtered['country_txt'] == st.session_state.selected_country] if st.session_state.selected_country else df_filtered
    st.subheader(f"📍 {st.session_state.selected_country}" if st.session_state.selected_country else "🌍 Worldwide")
else:
    map_df = df_filtered[df_filtered['gname'].isin(st.session_state.selected_groups)] if st.session_state.selected_groups else pd.DataFrame()
    st.subheader(f"👥 {len(st.session_state.selected_groups)} Group(s) Selected")

st.caption(f"{len(map_df):,} incidents")

# create map
if len(map_df) > 0:
    # set zoom and center
    if st.session_state.selected_country and view_mode == "Country View":
        center_lat, center_lon, zoom = map_df['lat'].mean(), map_df['lon'].mean(), 5
    else:
        center_lat, center_lon, zoom = 20, 0, 1
    
    # hover
    hover_labels = {'country_txt': 'Country', 'iyear': 'Year', 'attacktype1_txt': 'Attack Type', 'nkill': 'Deaths', 'nwound': 'Injured', 'gname': 'Group'}
    hover_hide = {'lat': False, 'lon': False}
    
    if view_mode == "Group Activity View":
        fig = px.scatter_mapbox(map_df, lat='lat', lon='lon', hover_name='city', hover_data={'country_txt': True, 'iyear': True, 'attacktype1_txt': True, 'nkill': True, 'nwound': True, 'gname': True, **hover_hide}, color='gname', zoom=1, height=600, labels=hover_labels)
        fig.update_layout(mapbox_style="carto-darkmatter", margin={"r": 0, "t": 0, "l": 0, "b": 0}, legend=dict(title=dict(text="Groups", font=dict(size=14, color='white')), orientation="v", yanchor="top", y=0.99, xanchor="right", x=0.99, bgcolor="rgba(0, 0, 0, 0.7)", bordercolor="white", borderwidth=1, font=dict(size=12, color='white')))
        fig.update_traces(marker=dict(size=8, opacity=0.7))
    
    elif map_type == "Heatmap":
        heat_df = map_df.copy()
        heat_df['lat_round'] = heat_df['lat'].round(1)
        heat_df['lon_round'] = heat_df['lon'].round(1)
        heat_grouped = heat_df.groupby(['lat_round', 'lon_round']).size().reset_index(name='incidents')
        fig = px.density_mapbox(heat_grouped, lat='lat_round', lon='lon_round', z='incidents', radius=20, zoom=zoom, height=600, color_continuous_scale=HEATMAP_SCALE, center=dict(lat=center_lat, lon=center_lon), opacity=0.6)
        fig.update_layout(mapbox_style="carto-darkmatter", margin={"r": 0, "t": 0, "l": 0, "b": 0})
    
    elif map_type == "Individual Dots":
        fig = px.scatter_mapbox(map_df, lat='lat', lon='lon', hover_name='city', hover_data={'country_txt': True, 'iyear': True, 'attacktype1_txt': True, 'nkill': True, 'nwound': True, **hover_hide}, zoom=zoom, height=600, center=dict(lat=center_lat, lon=center_lon), labels=hover_labels)
        fig.update_layout(mapbox_style="carto-darkmatter", margin={"r": 0, "t": 0, "l": 0, "b": 0})
        fig.update_traces(marker=dict(size=6, opacity=0.7, color=COLORS['primary']))
    
    else:  # clustr
        fig = px.scatter_mapbox(map_df, lat='lat', lon='lon', hover_name='city', hover_data={'country_txt': True, 'iyear': True, 'attacktype1_txt': True, 'nkill': True, 'nwound': True, 'total_casualties': False, **hover_hide}, size='total_casualties', zoom=zoom, height=600, color='total_casualties', color_continuous_scale=COLOR_SCALE, center=dict(lat=center_lat, lon=center_lon), labels=hover_labels)
        fig.update_layout(mapbox_style="carto-darkmatter", margin={"r": 0, "t": 0, "l": 0, "b": 0}, coloraxis_showscale=False)
        fig.update_traces(cluster=dict(enabled=True, color=COLORS['primary'], opacity=0.8), marker=dict(opacity=0.7))
    
    st.plotly_chart(fig, use_container_width=True, config={"scrollZoom": True})

# stats under map
if len(map_df) > 0:
    st.markdown("---")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Incidents", f"{len(map_df):,}")
    col2.metric("Deaths", f"{int(map_df['nkill'].sum()):,}")
    col3.metric("Injured", f"{int(map_df['nwound'].sum()):,}")
    if view_mode == "Country View":
        col4.metric("Years", f"{map_df['iyear'].min()}-{map_df['iyear'].max()}")
    else:
        col4.metric("Countries", f"{map_df['country_txt'].nunique()}")
    st.markdown("---")
    
    if view_mode == "Group Activity View":
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Incidents by Group")
            group_counts = map_df['gname'].value_counts().reset_index()
            group_counts.columns = ['Group', 'Count']
            fig1 = px.bar(group_counts, x='Count', y='Group', orientation='h', color_discrete_sequence=[COLORS['primary']])
            st.plotly_chart(fig1, use_container_width=True)
        with col2:
            st.subheader("Most affected Countries")
            country_counts = map_df['country_txt'].value_counts().head(10).reset_index()
            country_counts.columns = ['Country', 'Count']
            fig2 = px.bar(country_counts, x='Count', y='Country', orientation='h', color_discrete_sequence=[COLORS['secondary']])
            st.plotly_chart(fig2, use_container_width=True)
        st.subheader("Activity Over Time")
        timeline = map_df.groupby(['iyear', 'gname']).size().reset_index(name='count')
        fig3 = px.line(timeline, x='iyear', y='count', color='gname', markers=True, color_discrete_sequence=COLOR_SCALE)
        fig3.update_layout(xaxis_title='Year', yaxis_title='Incidents', legend_title='Group')
        st.plotly_chart(fig3, use_container_width=True)
    
    else:
        if st.session_state.selected_country:
            st.subheader("Incidents, Deaths & Injured Over Time")
            
            # prepare data
            yearly = map_df.groupby('iyear').agg({'nkill': 'sum', 'nwound': 'sum'}).reset_index()
            yearly['count'] = map_df.groupby('iyear').size().values
            yearly.columns = ['iyear', 'Deaths', 'Injured', 'Incidents']
            
            # create figure
            fig1 = make_subplots(specs=[[{"secondary_y": True}]])
            
            fig1.add_trace(go.Scatter(x=yearly['iyear'], y=yearly['Incidents'], name="Incidents", 
                          mode='lines+markers', line=dict(color=COLORS['primary'], width=2),
                          marker=dict(size=6)), secondary_y=False)
            
            fig1.add_trace(go.Scatter(x=yearly['iyear'], y=yearly['Deaths'], name="Deaths",
                          mode='lines+markers', line=dict(color=COLORS['secondary'], width=2),
                          marker=dict(size=6)), secondary_y=True)
            
            fig1.add_trace(go.Scatter(x=yearly['iyear'], y=yearly['Injured'], name="Injured",
                          mode='lines+markers', line=dict(color=COLORS['tertiary'], width=2),
                          marker=dict(size=6)), secondary_y=True)
            
            fig1.update_xaxes(title_text="Year")
            fig1.update_yaxes(title_text="Incidents", secondary_y=False)
            fig1.update_yaxes(title_text="Deaths / Injured", secondary_y=True)
            fig1.update_layout(hovermode='x unified', height=500)
            
            st.plotly_chart(fig1, use_container_width=True)
            
            st.markdown("---")
            col3, col4 = st.columns(2)
            with col3:
                st.subheader("Attack Types")
                attacks = map_df['attacktype1_txt'].value_counts().head(8).reset_index()
                attacks.columns = ['Type', 'Count']
                fig3 = px.bar(attacks, x='Count', y='Type', orientation='h', color_discrete_sequence=[COLORS['tertiary']])
                st.plotly_chart(fig3, use_container_width=True)
            with col4:
                st.subheader("Most active Groups")
                groups = map_df['gname'].value_counts().head(8).reset_index()
                groups.columns = ['Group', 'Count']
                fig4 = px.bar(groups, x='Count', y='Group', orientation='h', color_discrete_sequence=[COLORS['quaternary']])
                st.plotly_chart(fig4, use_container_width=True)
        else:
            st.subheader("Most affected Countries")
            top = df_filtered['country_txt'].value_counts().head(10).reset_index()
            top.columns = ['Country', 'Incidents']
            fig = px.bar(top, x='Incidents', y='Country', orientation='h', color_discrete_sequence=[COLORS['primary']])
            st.plotly_chart(fig, use_container_width=True)