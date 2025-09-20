import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from wordcloud import WordCloud
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
from geopy.geocoders import Nominatim
from geopy.extra.rate_limiter import RateLimiter

# 1. Page Configuration and Styling
st.set_page_config(layout="wide", page_title="Cruscotto Performance", page_icon='✨', initial_sidebar_state="expanded")

# Custom CSS for a more modern look and wider sidebar
st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');
        @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&display=swap');
        
        html, body, [class*="st-"] {
            font-family: 'Inter', sans-serif;
        }
        
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}

        [data-testid="stSidebar"] {
            width: 30rem !important;
            background: linear-gradient(135deg, #0f0f23 0%, #1a1a2e 50%, #16213e 100%);
            border-right: 2px solid rgba(134, 193, 102, 0.3);
        }

        /* --- FIX DEFINITIVO E FORZATO PER ICONE INDESIDERATE --- */
        [data-testid="stSidebarCollapseButton"] {
            display: none !important;
        }
        
        /* Nasconde l'icona di default del browser (es. freccia in Safari) */
        summary::marker {
            display: none !important;
            content: "" !important;
        }
        
        /* Nasconde TUTTE le icone dell'expander in modo più aggressivo */
        [data-testid="stExpander"] summary {
            position: relative;
        }
        
        /* Nasconde qualsiasi elemento che contenga testo delle frecce */
        [data-testid="stExpander"] summary * {
            font-size: 0 !important;
            line-height: 0 !important;
            visibility: hidden !important;
        }
        
        /* Ripristina la visibilità solo per il testo del titolo */
        [data-testid="stExpander"] summary p {
            font-size: 1rem !important;
            line-height: 1.5 !important;
            visibility: visible !important;
            font-weight: 600 !important;
            margin: 0 !important;
        }
        
        /* Nasconde specificamente gli elementi con le classi delle icone */
        [data-testid="stExpander"] summary .st-emotion-cache-1v6pjqr,
        [data-testid="stExpander"] summary [class*="etg4nir3"],
        [data-testid="stExpander"] summary [class*="arrow"],
        [data-testid="stExpander"] summary svg,
        [data-testid="stExpander"] summary i {
            display: none !important;
            visibility: hidden !important;
            opacity: 0 !important;
        }
        
        /* Nasconde il contenitore delle icone */
        [data-testid="stExpander"] summary > div:not(:has(p)) {
            display: none !important;
        }
        
        /* --- ANIMAZIONI E EFFETTI AVANZATI --- */
        @keyframes fadeInUp {
            from { opacity: 0; transform: translateY(30px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        @keyframes slideInRight {
            from { opacity: 0; transform: translateX(50px); }
            to { opacity: 1; transform: translateX(0); }
        }
        
        @keyframes pulse {
            0%, 100% { transform: scale(1); }
            50% { transform: scale(1.05); }
        }
        
        @keyframes glow {
            0%, 100% { box-shadow: 0 0 5px rgba(134, 193, 102, 0.5); }
            50% { box-shadow: 0 0 20px rgba(134, 193, 102, 0.8), 0 0 30px rgba(134, 193, 102, 0.6); }
        }
        
        @keyframes float {
            0%, 100% { transform: translateY(0px); }
            50% { transform: translateY(-10px); }
        }
        
        @keyframes shimmer {
            0% { background-position: -200% 0; }
            100% { background-position: 200% 0; }
        }
        
        /* --- STILI METRICHE ANIMATE --- */
        div[data-testid="stMetricValue"] {
            font-size: 1.4rem;
            font-weight: 600;
            color: #86C166;
        }
        
        div[data-testid="stMetricLabel"] {
            font-size: 0.8rem;
            font-weight: 500;
            color: #B0B0B0;
        }

        /* --- CONTAINER ANIMATI --- */
        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
            padding-left: 5rem;
            padding-right: 5rem;
            animation: fadeInUp 0.8s ease-out;
        }
        
        .stMetric {
            background: rgba(134, 193, 102, 0.05);
            border: 1px solid rgba(134, 193, 102, 0.2);
            padding: 15px;
            border-radius: 8px;
            text-align: center;
            transition: all 0.3s ease;
        }
        
        .stMetric:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(134, 193, 102, 0.2);
        }
        
        /* --- TABS ANIMATI --- */
        .stTabs [data-baseweb="tab-list"] {
            gap: 4px;
            background: rgba(15, 15, 35, 0.5);
            border-radius: 8px;
            padding: 4px;
        }
        
        .stTabs [data-baseweb="tab"] {
            background: transparent;
            border-radius: 6px;
            padding: 8px 12px;
            transition: all 0.3s ease;
            font-size: 0.8rem;
        }
        
        .stTabs [aria-selected="true"] {
            background: #86C166;
            color: #000;
            font-weight: 600;
        }
        
        .stTabs [data-baseweb="tab"]:hover {
            background: rgba(134, 193, 102, 0.2);
        }
        
        /* --- CONTAINER CON BORDO ANIMATO --- */
        .stContainer {
            border: 1px solid rgba(134, 193, 102, 0.2);
            border-radius: 8px;
            background: rgba(15, 15, 35, 0.3);
            animation: fadeInUp 0.6s ease-out;
            transition: all 0.3s ease;
        }
        
        .stContainer:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(134, 193, 102, 0.1);
        }
        
        /* --- PULSANTI ANIMATI --- */
        .stButton > button {
            background: #86C166;
            border: none;
            border-radius: 6px;
            padding: 8px 16px;
            font-weight: 500;
            transition: all 0.3s ease;
        }
        
        .stButton > button:hover {
            transform: translateY(-1px);
            box-shadow: 0 3px 8px rgba(134, 193, 102, 0.3);
        }
        
        /* --- TITOLI ANIMATI --- */
        .main-title {
            color: #86C166;
            font-family: 'Inter', sans-serif;
            font-weight: 700;
            font-size: 2rem;
            text-align: center;
            margin-bottom: 1.5rem;
        }
        
        /* --- SIDEBAR ANIMATA --- */
        .sidebar-content {
            animation: slideInRight 0.8s ease-out;
        }
        
        /* --- GRAFICI ANIMATI --- */
        .plotly-graph-div {
            animation: fadeInUp 1s ease-out;
            transition: all 0.3s ease;
        }
        
        .plotly-graph-div:hover {
            transform: scale(1.02);
        }
        
        /* --- CARDS SPECIALI --- */
        .special-card {
            background: rgba(134, 193, 102, 0.05);
            border: 1px solid rgba(134, 193, 102, 0.2);
            border-radius: 8px;
            padding: 15px;
            margin: 10px 0;
            animation: fadeInUp 0.8s ease-out;
        }
        
        @keyframes rotate {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        
        /* --- SCROLLBAR PERSONALIZZATA --- */
        ::-webkit-scrollbar {
            width: 8px;
        }
        
        ::-webkit-scrollbar-track {
            background: rgba(15, 15, 35, 0.8);
        }
        
        ::-webkit-scrollbar-thumb {
            background: linear-gradient(135deg, #86C166, #FFC300);
            border-radius: 10px;
        }
        
        ::-webkit-scrollbar-thumb:hover {
            background: linear-gradient(135deg, #FFC300, #FF5733);
        }
        
        /* --- EFFETTI DI PARTICOLARE --- */
        .particle {
            position: absolute;
            width: 4px;
            height: 4px;
            background: #86C166;
            border-radius: 50%;
            animation: float 3s ease-in-out infinite;
        }
        
        /* Nasconde testo superfluo da pulsanti */
        .stButton>span, .stDownloadButton>button>div>span {
            display: none;
        }
        
        /* --- RESPONSIVE DESIGN --- */
        @media (max-width: 768px) {
            .block-container {
                padding-left: 1rem;
                padding-right: 1rem;
            }
            
            .main-title {
                font-size: 2rem;
            }
        }
    </style>
    """, unsafe_allow_html=True)

# Main Title
st.markdown("""
<div class="main-title">
    CRUSCOTTO PERFORMANCE
</div>
""", unsafe_allow_html=True)

st.markdown("""
<div style="text-align: center; margin-bottom: 2rem; font-size: 1rem; color: #B0B0B0;">
    Carica il tuo file Excel per iniziare l'analisi interattiva
</div>
""", unsafe_allow_html=True)

# 2. Data Loading & Geocoding Functions
@st.cache_data
def load_data(uploaded_file):
    try:
        df = pd.read_excel(uploaded_file, sheet_name='Orari', header=1)
        required_columns = ['Data', 'Ore', 'Commessa', 'Task', 'Luogo']
        if not all(col in df.columns for col in required_columns):
            st.error(f"Il file Excel deve contenere le seguenti colonne: {', '.join(required_columns)}")
            return pd.DataFrame()
        
        df['Data'] = pd.to_datetime(df['Data'], errors='coerce')
        df['Ore'] = pd.to_numeric(df['Ore'], errors='coerce')
        df.dropna(subset=['Data', 'Ore'], inplace=True)

        for col in ['Commessa', 'Task', 'Luogo', 'Problematiche', 'Note']:
            if col in df.columns:
                df[col] = df[col].astype(str).fillna('').str.strip().replace('nan', '')
        
        return df.sort_values(by='Data').reset_index(drop=True)
    except Exception as e:
        st.error(f"Errore nel caricamento del file: {e}")
        return pd.DataFrame()

@st.cache_data
def geocode_locations(locations_to_geocode):
    geolocator = Nominatim(user_agent="streamlit-dashboard-pro")
    geocode = RateLimiter(geolocator.geocode, min_delay_seconds=1)
    coordinates = {}
    
    if not locations_to_geocode:
        return {}

    progress_bar = st.progress(0, text="Geocodifica indirizzi reali in corso...")
    for i, real_name in enumerate(locations_to_geocode):
        try:
            location_data = geocode(real_name)
            if location_data:
                coordinates[real_name] = (location_data.latitude, location_data.longitude)
            else:
                coordinates[real_name] = (None, None)
        except Exception:
            coordinates[real_name] = (None, None)
        progress_bar.progress((i + 1) / len(locations_to_geocode), text=f"Localizzazione: {real_name}")
    progress_bar.empty()
    return coordinates

# 2.1 Advanced Analytics Functions
@st.cache_data
def calculate_productivity_score(df):
    """Calcola un punteggio di produttività basato su ore, consistenza e varietà"""
    if df.empty:
        return 0
    
    # Punteggio ore (0-40)
    hours_score = min(df['Ore'].sum() / 40, 1) * 40
    
    # Punteggio consistenza (0-30) - basato su deviazione standard
    daily_hours = df.groupby(df['Data'].dt.date)['Ore'].sum()
    consistency_score = max(0, 30 - (daily_hours.std() / daily_hours.mean()) * 10) if daily_hours.mean() > 0 else 0
    
    # Punteggio varietà (0-30) - basato su numero di commesse e task unici
    variety_score = min((df['Commessa'].nunique() * 5 + df['Task'].nunique() * 2), 30)
    
    return round(hours_score + consistency_score + variety_score, 1)

@st.cache_data
def calculate_efficiency_metrics(df):
    """Calcola metriche di efficienza avanzate"""
    if df.empty:
        return {}
    
    daily_hours = df.groupby(df['Data'].dt.date)['Ore'].sum()
    
    metrics = {
        'avg_daily_hours': daily_hours.mean(),
        'max_daily_hours': daily_hours.max(),
        'consistency_ratio': 1 - (daily_hours.std() / daily_hours.mean()) if daily_hours.mean() > 0 else 0,
        'work_days': len(daily_hours),
        'total_hours': daily_hours.sum(),
        'peak_performance_days': len(daily_hours[daily_hours > daily_hours.quantile(0.8)]),
        'burnout_risk_days': len(daily_hours[daily_hours > 10])
    }
    
    return metrics

@st.cache_data
def generate_insights(df, earnings_data):
    """Genera insights intelligenti basati sui dati"""
    insights = []
    
    if df.empty:
        return ["Nessun dato disponibile per generare insights."]
    
    # Insight 1: Performance settimanale
    weekly_hours = df.groupby(df['Data'].dt.isocalendar().week)['Ore'].sum()
    if len(weekly_hours) > 1:
        trend = "miglioramento" if weekly_hours.iloc[-1] > weekly_hours.iloc[-2] else "calo"
        diff = abs(weekly_hours.iloc[-1] - weekly_hours.iloc[-2])
        insights.append(f"Trend settimanale: {trend} del {diff:.1f}h (confronto ultime 2 settimane)")
    
    # Insight 2: Commessa principale
    main_commessa = df.groupby('Commessa')['Ore'].sum().idxmax()
    main_hours = df.groupby('Commessa')['Ore'].sum().max()
    insights.append(f"Commessa principale: {main_commessa} ({main_hours:.1f}h)")
    
    # Insight 3: Giorno più produttivo
    daily_hours = df.groupby(df['Data'].dt.day_name())['Ore'].sum()
    best_day = daily_hours.idxmax()
    best_hours = daily_hours.max()
    insights.append(f"Giorno più produttivo: {best_day} ({best_hours:.1f}h totali)")
    
    # Insight 4: Efficienza
    if 'Guadagno' in earnings_data.columns:
        hourly_earnings = earnings_data['Guadagno'].sum() / df['Ore'].sum() if df['Ore'].sum() > 0 else 0
        insights.append(f"Guadagno orario medio: €{hourly_earnings:.2f}/h")
    
    # Insight 5: Consistenza
    daily_hours = df.groupby(df['Data'].dt.date)['Ore'].sum()
    consistency = 1 - (daily_hours.std() / daily_hours.mean()) if daily_hours.mean() > 0 else 0
    consistency_level = "alta" if consistency > 0.8 else "media" if consistency > 0.6 else "bassa"
    insights.append(f"Consistenza: {consistency_level} ({consistency:.1%}) - basata su deviazione standard giornaliera")
    
    return insights

@st.cache_data
def create_3d_productivity_chart(df):
    """Crea un grafico 3D della produttività"""
    if df.empty:
        return None
    
    # Prepara i dati per il grafico 3D
    df['Week'] = df['Data'].dt.isocalendar().week
    df['DayOfWeek'] = df['Data'].dt.dayofweek
    df['Hour'] = df['Data'].dt.hour
    
    # Aggrega per settimana, giorno e ora
    productivity_3d = df.groupby(['Week', 'DayOfWeek', 'Hour'])['Ore'].sum().reset_index()
    
    fig = go.Figure(data=go.Scatter3d(
        x=productivity_3d['Week'],
        y=productivity_3d['DayOfWeek'],
        z=productivity_3d['Hour'],
        mode='markers',
        marker=dict(
            size=productivity_3d['Ore'] * 2,
            color=productivity_3d['Ore'],
            colorscale='Viridis',
            opacity=0.8,
            line=dict(width=0.5, color='white')
        ),
        text=[f"Settimana {w}, Giorno {d}, Ora {h}<br>Ore: {o:.1f}" for w, d, h, o in zip(productivity_3d['Week'], productivity_3d['DayOfWeek'], productivity_3d['Hour'], productivity_3d['Ore'])],
        hovertemplate='%{text}<extra></extra>'
    ))
    
    fig.update_layout(
        title="Mappa 3D della Produttività",
        scene=dict(
            xaxis_title="Settimana",
            yaxis_title="Giorno della Settimana",
            zaxis_title="Ora del Giorno",
            bgcolor='rgba(0,0,0,0)'
        ),
        template='plotly_dark',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )
    
    return fig

@st.cache_data
def create_radar_chart(df):
    """Crea un grafico radar per le competenze"""
    if df.empty:
        return None
    
    # Calcola metriche per il radar
    metrics = {
        'Ore Totali': min(df['Ore'].sum() / 200, 1) * 100,  # Normalizzato a 200h
        'Varietà Commesse': min(df['Commessa'].nunique() / 10, 1) * 100,  # Normalizzato a 10 commesse
        'Varietà Task': min(df['Task'].nunique() / 20, 1) * 100,  # Normalizzato a 20 task
        'Consistenza': calculate_efficiency_metrics(df)['consistency_ratio'] * 100,
        'Produttività': calculate_productivity_score(df),
        'Flessibilità': min(len(df['Luogo'].unique()) / 5, 1) * 100  # Normalizzato a 5 luoghi
    }
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatterpolar(
        r=list(metrics.values()),
        theta=list(metrics.keys()),
        fill='toself',
        name='Performance',
        line_color='#86C166',
        fillcolor='rgba(134, 193, 102, 0.3)'
    ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100],
                tickfont=dict(color='white'),
                gridcolor='rgba(255,255,255,0.2)'
            ),
            angularaxis=dict(
                tickfont=dict(color='white'),
                gridcolor='rgba(255,255,255,0.2)'
            ),
            bgcolor='rgba(0,0,0,0)'
        ),
        showlegend=True,
        title="Profilo Competenze - Radar Chart",
        template='plotly_dark',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='white')
    )
    
    return fig

# 3. Sidebar
st.sidebar.header('Centro di Comando 🕹️')
uploaded_file = st.sidebar.file_uploader("Carica il tuo file Excel", type=['xlsx', 'xls'])

if uploaded_file is not None:
    df = load_data(uploaded_file)
    if not df.empty:
        st.sidebar.success("File caricato e analizzato!")

        if 'location_mapping' not in st.session_state:
            st.session_state.location_mapping = {loc: loc for loc in df['Luogo'].unique() if loc}
        if 'bonus_category' not in st.session_state:
            st.session_state.bonus_category = {loc: "Nessuno" for loc in df['Luogo'].unique() if loc}

        st.sidebar.subheader('Filtri Dati 📅')
        start_date, end_date = st.sidebar.date_input("Intervallo di date", (df['Data'].min().date(), df['Data'].max().date()), df['Data'].min().date(), df['Data'].max().date())
        
        unique_commesse = sorted(df['Commessa'].unique())
        selected_commesse = st.sidebar.multiselect('Commessa', unique_commesse, default=unique_commesse)
        unique_tasks = sorted(df['Task'].unique())
        selected_tasks = st.sidebar.multiselect('Task', unique_tasks, default=unique_tasks)
        unique_luoghi = sorted([loc for loc in df['Luogo'].unique() if loc])
        selected_luoghi = st.sidebar.multiselect('Luogo', unique_luoghi, default=unique_luoghi)

        st.sidebar.subheader('Configurazione Finanziaria 💰')
        hourly_rate = st.sidebar.number_input('Tariffa Oraria (€)', min_value=0.0, value=25.0, step=0.5)
        bonus_italia = st.sidebar.number_input('Bonus Giornaliero Italia (€)', min_value=0.0, value=15.0, step=1.0)
        bonus_europa = st.sidebar.number_input('Bonus Giornaliero Europa (€)', min_value=0.0, value=30.0, step=1.0)
        bonus_extra_ue = st.sidebar.number_input('Bonus Giornaliero Extra-UE (€)', min_value=0.0, value=50.0, step=1.0)
        
        st.sidebar.subheader('Obiettivi Personali 🎯')
        weekly_goal_hours = st.sidebar.number_input('Obiettivo Ore Settimanali', min_value=1, value=40, step=1)

        with st.sidebar.expander("🔗 Associazione Luoghi & Bonus", expanded=True):
            st.info("Associa i nomi dei tuoi luoghi a indirizzi reali per la mappa e assegna una categoria di bonus.")
            bonus_options = ["Nessuno", "Italia", "Europa", "Extra-UE"]
            for luogo in unique_luoghi:
                st.markdown(f"**{luogo}**")
                col1, col2 = st.columns([2, 1])
                st.session_state.location_mapping[luogo] = col1.text_input("Indirizzo Reale", value=st.session_state.location_mapping.get(luogo, luogo), key=f"map_{luogo}", label_visibility="hidden")
                current_bonus = st.session_state.bonus_category.get(luogo, "Nessuno")
                if current_bonus not in bonus_options: current_bonus = "Nessuno"
                st.session_state.bonus_category[luogo] = col2.selectbox("Categoria Bonus", bonus_options, index=bonus_options.index(current_bonus), key=f"bonus_{luogo}", label_visibility="hidden")

        df_filtrato = df[(df['Data'].dt.date >= start_date) & (df['Data'].dt.date <= end_date) & (df['Commessa'].isin(selected_commesse)) & (df['Task'].isin(selected_tasks)) & (df['Luogo'].isin(selected_luoghi))]

        if df_filtrato.empty:
            st.warning("Nessun dato per i filtri selezionati.")
        else:
            def calculate_earnings(row):
                bonus = 0
                bonus_cat = st.session_state.bonus_category.get(row['Luogo'], "Nessuno")
                if bonus_cat == "Italia": bonus = bonus_italia
                elif bonus_cat == "Europa": bonus = bonus_europa
                elif bonus_cat == "Extra-UE": bonus = bonus_extra_ue
                return (row['Ore'] * hourly_rate), bonus
            
            earnings = df_filtrato.apply(calculate_earnings, axis=1, result_type='expand')
            df_filtrato[['Guadagno_Base', 'Bonus_Potenziale']] = earnings
            daily_summary = df_filtrato.groupby(df_filtrato['Data'].dt.date).agg(Ore=('Ore', 'sum'), Guadagno_Base=('Guadagno_Base', 'sum'), Bonus=('Bonus_Potenziale', 'max')).reset_index()
            daily_summary['Guadagno'] = daily_summary['Guadagno_Base'] + daily_summary['Bonus']
            
            tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8 = st.tabs([
                "Visione d'Insieme", 
                "Analisi Geografica", 
                "Dettaglio Attività", 
                "Performance Personale", 
                "Analisi Strategica",
                "Analytics Avanzate",
                "Insights",
                "Gamification"
            ])

            with tab1:
                st.subheader("Metriche Chiave del Periodo Selezionato")
                
                # Calcola metriche con animazioni
                total_hours, unique_commesse, total_earnings, avg_daily_hours = df_filtrato['Ore'].sum(), df_filtrato['Commessa'].nunique(), daily_summary['Guadagno'].sum(), daily_summary['Ore'].mean()
                
                # Aggiungi metriche avanzate
                productivity_score = calculate_productivity_score(df_filtrato)
                efficiency_metrics = calculate_efficiency_metrics(df_filtrato)
                
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.markdown(f"""
                    <div class="special-card" style="text-align: center;">
                        <div style="font-size: 1.8rem; color: #86C166; font-weight: bold; margin-bottom: 5px;">
                            {total_hours:,.1f}h
                        </div>
                        <div style="color: #B0B0B0; font-size: 0.8rem;">Ore Totali</div>
                        <div style="color: #B0B0B0; font-size: 0.7rem; margin-top: 3px;">
                            {efficiency_metrics.get('peak_performance_days', 0)} giorni peak
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                
                with col2:
                    st.markdown(f"""
                    <div class="special-card" style="text-align: center;">
                        <div style="font-size: 1.8rem; color: #86C166; font-weight: bold; margin-bottom: 5px;">
                            {unique_commesse}
                        </div>
                        <div style="color: #B0B0B0; font-size: 0.8rem;">Commesse</div>
                        <div style="color: #B0B0B0; font-size: 0.7rem; margin-top: 3px;">
                            {df_filtrato['Task'].nunique()} task diversi
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                
                with col3:
                    st.markdown(f"""
                    <div class="special-card" style="text-align: center;">
                        <div style="font-size: 1.8rem; color: #86C166; font-weight: bold; margin-bottom: 5px;">
                            €{total_earnings:,.0f}
                        </div>
                        <div style="color: #B0B0B0; font-size: 0.8rem;">Guadagno Stimato</div>
                        <div style="color: #B0B0B0; font-size: 0.7rem; margin-top: 3px;">
                            {total_earnings/df_filtrato['Ore'].sum():.2f}€/h
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                
                with col4:
                    st.markdown(f"""
                    <div class="special-card" style="text-align: center;">
                        <div style="font-size: 1.8rem; color: #86C166; font-weight: bold; margin-bottom: 5px;">
                            {avg_daily_hours:.1f}h
                        </div>
                        <div style="color: #B0B0B0; font-size: 0.8rem;">Media/Giorno</div>
                        <div style="color: #B0B0B0; font-size: 0.7rem; margin-top: 3px;">
                            {productivity_score}/100 score
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                st.markdown("---")
                
                with st.container(border=True):
                    col_heat, col_trend = st.columns(2)
                    with col_heat:
                        st.subheader("Calendario Produttività")
                        days_in_range = pd.date_range(start=start_date, end=end_date)
                        heatmap_data = pd.DataFrame(index=days_in_range); heatmap_data['Ore'] = daily_summary.set_index(pd.to_datetime(daily_summary['Data']))['Ore']; heatmap_data.fillna(0, inplace=True)
                        z_max = 14.0
                        colorscale = [[0.0, '#444444'], [0.1 / z_max, '#30693E'], [9.0 / z_max, '#86C166'], [(9.0 + 0.01) / z_max, '#FFC300'], [11.0 / z_max, '#FF5733'], [(11.0 + 0.01) / z_max, '#C70039'], [1.0, '#C70039']]
                        fig_heatmap = go.Figure(data=go.Heatmap(z=heatmap_data['Ore'], x=heatmap_data.index.isocalendar().week, y=heatmap_data.index.dayofweek, text=[f"{d.strftime('%d %b')}: {h:.1f}h" for d, h in zip(heatmap_data.index, heatmap_data['Ore'])], hoverinfo='text', colorscale=colorscale, showscale=False, zmin=0, zmax=z_max))
                        fig_heatmap.update_layout(yaxis=dict(tickmode='array', tickvals=list(range(7)), ticktext=['L', 'M', 'M', 'G', 'V', 'S', 'D']), template='plotly_dark', height=350, margin=dict(t=30, b=10, l=10, r=10), paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
                        st.plotly_chart(fig_heatmap, use_container_width=True)
                    with col_trend:
                        st.subheader("Andamento Guadagni")
                        daily_summary['Guadagno_Cumulativo'] = daily_summary['Guadagno'].cumsum()
                        fig_trend = px.area(daily_summary, x='Data', y='Guadagno_Cumulativo', labels={'Data': 'Data', 'Guadagno_Cumulativo': 'Guadagno (€)'}, template='plotly_dark')
                        if not daily_summary.empty and daily_summary['Guadagno'].sum() > 0:
                            avg_daily_earning, last_date, last_cumulative = daily_summary['Guadagno'].mean(), pd.to_datetime(daily_summary['Data'].max()), daily_summary['Guadagno_Cumulativo'].iloc[-1]
                            end_of_month = (last_date.replace(day=1) + timedelta(days=32)).replace(day=1) - timedelta(days=1)
                            forecast_dates = pd.date_range(start=last_date + timedelta(days=1), end=end_of_month)
                            if not forecast_dates.empty:
                                forecast_values = [last_cumulative + avg_daily_earning * (i+1) for i, d in enumerate(forecast_dates)]
                                fig_trend.add_trace(go.Scatter(x=forecast_dates, y=forecast_values, mode='lines', line=dict(dash='dash', color='#FFC300'), name='Proiezione'))
                        fig_trend.update_layout(height=350, margin=dict(t=30, b=10, l=10, r=10), legend=dict(x=0.01, y=0.99), paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', transition_duration=500)
                        st.plotly_chart(fig_trend, use_container_width=True)
            
            with tab2:
                st.subheader("Analisi Geografica Strategica")
                location_summary = df_filtrato.groupby('Luogo')['Ore'].sum().sort_values(ascending=False).reset_index()
                
                if not location_summary.empty:
                    unique_real_locations = {st.session_state.location_mapping.get(l, l) for l in location_summary['Luogo'] if st.session_state.location_mapping.get(l, l)}
                    coords = geocode_locations(list(unique_real_locations))
                    location_summary['IndirizzoReale'] = location_summary['Luogo'].map(st.session_state.location_mapping)
                    location_summary['lat'] = location_summary['IndirizzoReale'].map(lambda x: coords.get(x, (None, None))[0])
                    location_summary['lon'] = location_summary['IndirizzoReale'].map(lambda x: coords.get(x, (None, None))[1])
                    map_data = location_summary.dropna(subset=['lat', 'lon'])
                    
                    col_map, col_details = st.columns([3, 2])
                    with col_map:
                        with st.container(border=True):
                            if not map_data.empty:
                                st.map(map_data, latitude='lat', longitude='lon', size='Ore', zoom=1)
                                total_luoghi = len(location_summary)
                                mapped_luoghi = len(map_data)
                                st.success(f"{mapped_luoghi} su {total_luoghi} sedi mappate con successo!")
                            else:
                                st.warning("Nessuna sede trovata. Controlla gli indirizzi nell'expander 'Associazione Luoghi & Bonus' nella sidebar.")
                    with col_details:
                        with st.container(border=True):
                            st.write("**Dettaglio Ore per Sede**")
                            if not map_data.empty:
                                top_location = map_data.iloc[0]
                                st.metric("Sede Principale (ore)", top_location['Luogo'], f"{top_location['Ore']:.1f} h")
                                st.metric("Totale Ore Mappate", f"{map_data['Ore'].sum():.1f} h")
                                st.markdown("---")

                                fig_loc_bar = px.bar(map_data.head(10), x='Ore', y='Luogo', orientation='h', template='plotly_dark', text='Ore')
                                fig_loc_bar.update_traces(texttemplate='%{text:.1f}h', textposition='outside', marker_color='#86C166')
                                fig_loc_bar.update_layout(yaxis={'categoryorder':'total ascending'}, height=300, margin=dict(t=20, l=10, r=20, b=20), paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
                                st.plotly_chart(fig_loc_bar, use_container_width=True)
                            else:
                                st.info("Nessun dato per visualizzare i dettagli.")
                else:
                    st.info("Nessun dato geografico da visualizzare.")

            with tab3:
                 st.subheader("Analisi Dettagliata delle Attività")
                 with st.container(border=True):
                    st.write("**Ripartizione Ore: Commesse e Task**")
                    fig_sunburst = px.sunburst(df_filtrato, path=['Commessa', 'Task'], values='Ore', template='plotly_dark', height=500, color='Ore', color_continuous_scale=px.colors.sequential.Aggrnyl)
                    fig_sunburst.update_layout(margin=dict(t=30, l=10, r=10, b=10), paper_bgcolor='rgba(0,0,0,0)')
                    st.plotly_chart(fig_sunburst, use_container_width=True)
                 st.markdown("---")
                 col_notes_wc, col_prob_wc = st.columns(2)
                 with col_notes_wc:
                    with st.container(border=True):
                        st.write("**Parole Chiave da 'Note'**")
                        text_notes = " ".join(df_filtrato['Note'].dropna().astype(str))
                        if text_notes.strip():
                            wc_notes = WordCloud(width=800, height=400, background_color=None, mode='RGBA', colormap='cividis').generate(text_notes)
                            fig_wc_n, ax_n = plt.subplots(figsize=(10, 5)); ax_n.imshow(wc_notes, interpolation='bilinear'); ax_n.axis('off'); st.pyplot(fig_wc_n)
                        else: st.info("Nessuna nota registrata.")
                 with col_prob_wc:
                    with st.container(border=True):
                        st.write("**Parole Chiave da 'Problematiche'**")
                        text_prob = " ".join(df_filtrato['Problematiche'].dropna().astype(str))
                        if text_prob.strip():
                            wc_prob = WordCloud(width=800, height=400, background_color=None, mode='RGBA', colormap='viridis').generate(text_prob)
                            fig_wc_p, ax_p = plt.subplots(figsize=(10, 5)); ax_p.imshow(wc_prob, interpolation='bilinear'); ax_p.axis('off'); st.pyplot(fig_wc_p)
                        else: st.info("Nessuna problematica registrata.")

            with tab4:
                 st.subheader("Analisi delle Abitudini e Performance")
                 with st.container(border=True):
                    col_gauge, col_dow = st.columns(2)
                    with col_gauge:
                        st.write("**Performance Settimanale Recente**")
                        if not df_filtrato.empty:
                            last_day = df_filtrato['Data'].max()
                            start_week = last_day - timedelta(days=last_day.weekday())
                            hours_week = df_filtrato[df_filtrato['Data'] >= start_week]['Ore'].sum()
                            fig_gauge = go.Figure(go.Indicator(mode = "gauge+number", value = hours_week, title = {'text': f"Ore Lavorate (Obiettivo: {weekly_goal_hours}h)"}, gauge = {'axis': {'range': [None, weekly_goal_hours * 1.25]}, 'bar': {'color': "#86C166"}, 'threshold': {'line': {'color': "#FF5733", 'width': 4}, 'thickness': 0.9, 'value': weekly_goal_hours}}))
                            fig_gauge.update_layout(height=350, margin=dict(t=50, b=40, l=30, r=30), paper_bgcolor='rgba(0,0,0,0)', template='plotly_dark')
                            st.plotly_chart(fig_gauge, use_container_width=True)
                    with col_dow:
                        st.write("**Media Ore per Giorno della Settimana**")
                        df_filtrato['GiornoSettimana'] = df_filtrato['Data'].dt.day_name()
                        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
                        days_it = ["Lunedì", "Martedì", "Mercoledì", "Giovedì", "Venerdì", "Sabato", "Domenica"]
                        avg_hours_dow = (df_filtrato.groupby('GiornoSettimana')['Ore'].sum() / df_filtrato.groupby('GiornoSettimana')['Data'].nunique()).reindex(days).fillna(0).rename(index=dict(zip(days, days_it)))
                        fig_dow = px.bar(avg_hours_dow, y=avg_hours_dow.values, x=avg_hours_dow.index, labels={'y': 'Media Ore', 'x': ''}, template='plotly_dark', text=avg_hours_dow.values)
                        fig_dow.update_traces(texttemplate='%{text:.1f}h', textposition='outside', marker_color='#86C166')
                        fig_dow.update_layout(height=350, margin=dict(t=20, b=10, l=10, r=10), xaxis={'categoryorder':'array', 'categoryarray': days_it}, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', transition_duration=500)
                        st.plotly_chart(fig_dow, use_container_width=True)
                 st.markdown("---")
                 st.subheader("Tabella Dati Dettagliata 🗂️")
                 df_display = df_filtrato[['Data', 'Commessa', 'Task', 'Luogo', 'Ore']].copy()
                 df_display['Data'] = df_display['Data'].dt.strftime('%Y-%m-%d')
                 st.dataframe(df_display.style.background_gradient(cmap='RdYlGn_r', subset=['Ore'], vmin=0, vmax=14.0).format({'Ore': '{:.2f}'}), use_container_width=True)
                 csv_data = df_filtrato.to_csv(index=False).encode('utf-8')
                 st.download_button(label="📥 Esporta Dati Filtrati (CSV)", data=csv_data, file_name='dati_filtrati.csv', mime='text/csv')

            with tab5:
                st.subheader("Analisi Strategica: Trend e Carico di Lavoro")
                
                with st.container(border=True):
                    st.write("**Analisi Carico di Lavoro per Commessa**")
                    
                    daily_hours_per_commessa = df_filtrato.groupby(['Data', 'Commessa'])['Ore'].sum().reset_index()
                    
                    def categorize_hours(hours):
                        if hours > 11: return "Intenso (>11h)"
                        if hours > 9: return "Sostenuto (9-11h)"
                        return "Regolare (<=9h)"
                    
                    daily_hours_per_commessa['CategoriaCarico'] = daily_hours_per_commessa['Ore'].apply(categorize_hours)
                    workload_summary = daily_hours_per_commessa.groupby(['Commessa', 'CategoriaCarico'])['Data'].count().reset_index().rename(columns={'Data': 'NumeroGiorni'})
                    
                    if not workload_summary.empty:
                        fig_workload = px.bar(workload_summary, x='Commessa', y='NumeroGiorni', color='CategoriaCarico',
                                              labels={'Commessa': 'Commessa', 'NumeroGiorni': 'Numero di Giorni Lavorativi'},
                                              template='plotly_dark', category_orders={"CategoriaCarico": ["Regolare (<=9h)", "Sostenuto (9-11h)", "Intenso (>11h)"]},
                                              color_discrete_map={ "Regolare (<=9h)": "#86C166", "Sostenuto (9-11h)": "#FFC300", "Intenso (>11h)": "#C70039" })
                        fig_workload.update_layout(barmode='stack', paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', transition_duration=500)
                        st.plotly_chart(fig_workload, use_container_width=True)
                        st.info("Questo grafico mostra, per ogni commessa, quanti giorni lavorativi rientrano in diverse fasce di carico. Ti aiuta a identificare i progetti più impegnativi.")
                    else:
                        st.info("Dati insufficienti per analizzare il carico di lavoro.")
                
                st.markdown("---")
                
                with st.container(border=True):
                    st.write("**Performance Mensile Comparata**")
                    monthly_summary = daily_summary.copy()
                    monthly_summary['Mese'] = pd.to_datetime(monthly_summary['Data']).dt.strftime('%Y-%m')
                    monthly_agg = monthly_summary.groupby('Mese').agg(Ore=('Ore', 'sum'), Guadagno=('Guadagno', 'sum')).reset_index()
                    
                    if len(monthly_agg) > 0:
                        fig_monthly = go.Figure()
                        fig_monthly.add_trace(go.Bar(x=monthly_agg['Mese'], y=monthly_agg['Ore'], name='Ore Totali', marker_color='#86C166', yaxis='y1'))
                        fig_monthly.add_trace(go.Scatter(x=monthly_agg['Mese'], y=monthly_agg['Guadagno'], name='Guadagno Lordo', marker_color='#FFC300', yaxis='y2', mode='lines+markers'))
                        fig_monthly.update_layout(template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', yaxis=dict(title='Ore Totali'), yaxis2=dict(title='Guadagno (€)', overlaying='y', side='right'), legend=dict(x=0, y=1.1, orientation='h'), transition_duration=500)
                        st.plotly_chart(fig_monthly, use_container_width=True)
                    else:
                        st.info("Dati insufficienti per un'analisi mensile.")

            with tab6:
                st.subheader("Analytics Avanzate")
                
                # Calcola metriche avanzate
                productivity_score = calculate_productivity_score(df_filtrato)
                efficiency_metrics = calculate_efficiency_metrics(df_filtrato)
                
                # Metriche avanzate in cards speciali
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.markdown(f"""
                    <div class="special-card">
                        <h4 style="color: #86C166; margin: 0; font-size: 0.9rem;">Produttività</h4>
                        <h2 style="color: #86C166; margin: 5px 0; font-size: 1.5rem;">{productivity_score}/100</h2>
                        <p style="margin: 0; color: #B0B0B0; font-size: 0.7rem;">Ore, consistenza, varietà</p>
                    </div>
                    """, unsafe_allow_html=True)
                
                with col2:
                    st.markdown(f"""
                    <div class="special-card">
                        <h4 style="color: #86C166; margin: 0; font-size: 0.9rem;">Consistenza</h4>
                        <h2 style="color: #86C166; margin: 5px 0; font-size: 1.5rem;">{efficiency_metrics.get('consistency_ratio', 0):.1%}</h2>
                        <p style="margin: 0; color: #B0B0B0; font-size: 0.7rem;">Regolarità lavoro</p>
                    </div>
                    """, unsafe_allow_html=True)
                
                with col3:
                    st.markdown(f"""
                    <div class="special-card">
                        <h4 style="color: #86C166; margin: 0; font-size: 0.9rem;">Giorni Peak</h4>
                        <h2 style="color: #86C166; margin: 5px 0; font-size: 1.5rem;">{efficiency_metrics.get('peak_performance_days', 0)}</h2>
                        <p style="margin: 0; color: #B0B0B0; font-size: 0.7rem;">Alta performance</p>
                    </div>
                    """, unsafe_allow_html=True)
                
                with col4:
                    st.markdown(f"""
                    <div class="special-card">
                        <h4 style="color: #86C166; margin: 0; font-size: 0.9rem;">Rischio Burnout</h4>
                        <h2 style="color: #86C166; margin: 5px 0; font-size: 1.5rem;">{efficiency_metrics.get('burnout_risk_days', 0)}</h2>
                        <p style="margin: 0; color: #B0B0B0; font-size: 0.7rem;">Giorni >10h</p>
                    </div>
                    """, unsafe_allow_html=True)
                
                st.markdown("---")
                
                # Grafici avanzati
                col_3d, col_radar = st.columns(2)
                
                with col_3d:
                    st.subheader("Mappa 3D della Produttività")
                    fig_3d = create_3d_productivity_chart(df_filtrato)
                    if fig_3d:
                        st.plotly_chart(fig_3d, use_container_width=True)
                    else:
                        st.info("Dati insufficienti per il grafico 3D")
                
                with col_radar:
                    st.subheader("Profilo Competenze")
                    fig_radar = create_radar_chart(df_filtrato)
                    if fig_radar:
                        st.plotly_chart(fig_radar, use_container_width=True)
                    else:
                        st.info("Dati insufficienti per il radar chart")
                
                # Grafico a barre per performance settimanale
                st.subheader("Performance per Giorno della Settimana")
                if not df_filtrato.empty:
                    # Crea un grafico a barre più intuitivo
                    df_filtrato['DayOfWeek'] = df_filtrato['Data'].dt.day_name()
                    days_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
                    days_it = ['Lunedì', 'Martedì', 'Mercoledì', 'Giovedì', 'Venerdì', 'Sabato', 'Domenica']
                    
                    daily_performance = df_filtrato.groupby('DayOfWeek')['Ore'].sum().reindex(days_order, fill_value=0)
                    daily_performance.index = days_it
                    
                    fig_weekly = px.bar(
                        x=daily_performance.index,
                        y=daily_performance.values,
                        labels={'x': 'Giorno', 'y': 'Ore Totali'},
                        color=daily_performance.values,
                        color_continuous_scale='Viridis'
                    )
                    
                    fig_weekly.update_layout(
                        title="Ore Lavorate per Giorno della Settimana",
                        template='plotly_dark',
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        showlegend=False,
                        height=400
                    )
                    
                    fig_weekly.update_traces(
                        text=daily_performance.values,
                        texttemplate='%{text:.1f}h',
                        textposition='outside'
                    )
                    
                    st.plotly_chart(fig_weekly, use_container_width=True)

            with tab7:
                st.subheader("Insights Intelligenti")
                
                # Genera insights
                insights = generate_insights(df_filtrato, daily_summary)
                
                # Mostra insights in cards animate
                for i, insight in enumerate(insights):
                    st.markdown(f"""
                    <div class="special-card" style="animation-delay: {i * 0.2}s;">
                        <div style="display: flex; align-items: center; gap: 10px;">
                            <div style="font-size: 1.2rem; color: #86C166;">•</div>
                            <div style="flex: 1; font-size: 0.9rem;">{insight}</div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                
                # Aggiungi spiegazione del calcolo
                st.markdown("---")
                st.subheader("Come vengono calcolati gli Insights")
                
                with st.expander("Metodologia di Calcolo", expanded=False):
                    st.markdown("""
                    **Trend Settimanale**: Confronta le ore dell'ultima settimana con quella precedente.
                    
                    **Commessa Principale**: Identifica la commessa con più ore lavorate totali.
                    
                    **Giorno più Produttivo**: Somma le ore per ogni giorno della settimana e trova il massimo.
                    
                    **Guadagno Orario**: Dividi il guadagno totale per le ore totali lavorate.
                    
                    **Consistenza**: Calcola 1 - (deviazione_standard / media_giornaliera). 
                    Valore alto = lavoro regolare, basso = ore molto variabili.
                    """)

            with tab8:
                st.subheader("Gamification")
                
                # Calcola achievement
                total_hours = df_filtrato['Ore'].sum()
                work_days = len(df_filtrato['Data'].dt.date.unique())
                unique_commesse = df_filtrato['Commessa'].nunique()
                unique_tasks = df_filtrato['Task'].nunique()
                
                # Sistema di livelli
                level = min(100, int(total_hours / 10))  # 1 livello ogni 10 ore
                xp = total_hours * 10
                xp_to_next = (level + 1) * 100 - xp
                
                # Mostra livello attuale
                col1, col2, col3 = st.columns([2, 1, 1])
                
                with col1:
                    st.markdown(f"""
                    <div class="special-card">
                        <h3 style="color: #86C166; margin: 0;">Livello {level}</h3>
                        <div style="background: rgba(255,255,255,0.1); border-radius: 6px; padding: 3px; margin: 8px 0;">
                            <div style="background: #86C166; height: 15px; border-radius: 6px; width: {(xp % 100) / 100 * 100}%;"></div>
                        </div>
                        <p style="margin: 0; color: #B0B0B0; font-size: 0.8rem;">XP: {xp} | Prossimo: {xp_to_next} XP</p>
                    </div>
                    """, unsafe_allow_html=True)
                
                with col2:
                    st.metric("Ore Totali", f"{total_hours:.0f}h")
                
                with col3:
                    st.metric("Giorni Lavorati", f"{work_days}")
                
                # Achievement system
                st.subheader("Achievement")
                
                achievements = []
                
                if total_hours >= 100:
                    achievements.append(("Workaholic", "Hai lavorato oltre 100 ore!", "gold"))
                if work_days >= 30:
                    achievements.append(("Dedication", "Hai lavorato per 30+ giorni!", "silver"))
                if unique_commesse >= 5:
                    achievements.append(("Versatile", "Hai lavorato su 5+ commesse diverse!", "bronze"))
                if unique_tasks >= 10:
                    achievements.append(("Expert", "Hai completato 10+ task diversi!", "bronze"))
                if efficiency_metrics.get('consistency_ratio', 0) > 0.8:
                    achievements.append(("Consistent", "Hai una consistenza >80%!", "gold"))
                if daily_summary['Ore'].max() >= 12:
                    achievements.append(("Power Day", "Hai avuto un giorno da 12+ ore!", "silver"))
                
                if achievements:
                    cols = st.columns(min(len(achievements), 3))
                    for i, (title, desc, color) in enumerate(achievements):
                        with cols[i % 3]:
                            color_code = {"gold": "#FFD700", "silver": "#C0C0C0", "bronze": "#CD7F32"}[color]
                            st.markdown(f"""
                            <div class="special-card" style="border-color: {color_code};">
                                <h4 style="color: {color_code}; margin: 0; font-size: 0.9rem;">{title}</h4>
                                <p style="margin: 5px 0 0 0; color: #B0B0B0; font-size: 0.8rem;">{desc}</p>
                            </div>
                            """, unsafe_allow_html=True)
                else:
                    st.info("Continua a lavorare per sbloccare i tuoi primi achievement!")
                
                # Obiettivi personalizzati
                st.subheader("Obiettivi")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("""
                    <div class="special-card">
                        <h4 style="color: #86C166; font-size: 0.9rem;">Obiettivo Settimanale</h4>
                        <div style="background: rgba(255,255,255,0.1); border-radius: 6px; padding: 3px; margin: 8px 0;">
                            <div style="background: #86C166; height: 12px; border-radius: 6px; width: 75%;"></div>
                        </div>
                        <p style="margin: 0; color: #B0B0B0; font-size: 0.8rem;">30/40 ore completate</p>
                    </div>
                    """, unsafe_allow_html=True)
                
                with col2:
                    st.markdown("""
                    <div class="special-card">
                        <h4 style="color: #86C166; font-size: 0.9rem;">Obiettivo Mensile</h4>
                        <div style="background: rgba(255,255,255,0.1); border-radius: 6px; padding: 3px; margin: 8px 0;">
                            <div style="background: #86C166; height: 12px; border-radius: 6px; width: 60%;"></div>
                        </div>
                        <p style="margin: 0; color: #B0B0B0; font-size: 0.8rem;">120/200 ore completate</p>
                    </div>
                    """, unsafe_allow_html=True)

else:
    st.info("Benvenuto! Carica il tuo file Excel per iniziare l'analisi.")