import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
import sqlite3

# Configuration de la page
st.set_page_config(
    page_title="MobiCamer",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ==================== STYLES CSS PERSONNALISÉS ====================
st.markdown("""
<style>
    /* Masquer la barre latérale par défaut */
    [data-testid="collapsedControl"] {
        display: none;
    }
    
    /* Style général */
    .stApp {
        background: linear-gradient(135deg, #F8FAFC 0%, #E2E8F0 100%);
    }
    
    /* Header */
    .main-header {
        background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%);
        padding: 2rem;
        border-radius: 28px;
        margin-bottom: 2rem;
        text-align: center;
    }
    
    .main-header h1 {
        color: white;
        margin: 0;
        font-size: 2.5rem;
        font-weight: 800;
    }
    
    .main-header p {
        color: #94A3B8;
        margin-top: 0.5rem;
    }
    
    .badge {
        display: inline-block;
        background: #DBEAFE;
        color: #1E40AF;
        padding: 6px 16px;
        border-radius: 50px;
        font-size: 0.8rem;
        font-weight: 600;
        margin-top: 12px;
    }
    
    /* Cartes statistiques */
    .stat-card {
        background: white;
        padding: 1.5rem;
        border-radius: 20px;
        box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05);
        text-align: center;
        transition: transform 0.2s;
        margin-bottom: 1rem;
    }
    
    .stat-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 20px 25px -12px rgba(0,0,0,0.1);
    }
    
    .stat-number {
        font-size: 2.5rem;
        font-weight: 800;
        color: #0F172A;
    }
    
    .stat-label {
        font-size: 0.75rem;
        color: #64748B;
        font-weight: 500;
        margin-top: 4px;
    }
    
    /* Titres de section */
    .section-title {
        font-size: 1.1rem;
        font-weight: 700;
        color: #0F172A;
        margin: 1.5rem 0 1rem 0;
        padding-bottom: 8px;
        border-bottom: 2px solid #3B82F6;
        display: inline-block;
    }
    
    /*  formulaire */
    .stNumberInput > div, .stSelectbox > div, .stTextInput > div {
        margin-bottom: 0.5rem;
    }
    
    input, select {
        border-radius: 8px !important;
    }
    
    .stRadio > div {
        gap: 1rem !important;
    }
    
    .stForm {
        background: transparent !important;
    }
    
    /* Tooltips */
    [data-baseweb="tooltip"] {
        background-color: #0F172A !important;
        color: white !important;
        font-size: 0.75rem !important;
        border-radius: 8px !important;
    }
    
    /* Bouton principal */
    .stButton > button {
        width: 100%;
        background: linear-gradient(135deg, #0F172A 0%, #1E293B 100%);
        color: white;
        border: none;
        padding: 0.75rem;
        font-weight: 600;
        border-radius: 14px;
        transition: all 0.2s;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 25px -5px rgba(15,23,42,0.3);
    }
    
    /* Footer */
    .footer {
        text-align: center;
        margin-top: 3rem;
        padding: 1.5rem;
        color: #64748B;
        font-size: 0.8rem;
    }
</style>
""", unsafe_allow_html=True)

# ==================== BASE DE DONNÉES ====================
def init_db():
    conn = sqlite3.connect('mobilite_cameroun.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS trajets (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT,
        age INTEGER,
        profession TEXT,
        ville TEXT,
        quartier_depart TEXT,
        quartier_arrivee TEXT,
        moyen_transport TEXT,
        distance_km REAL,
        duree_minutes INTEGER,
        cout_cfa INTEGER,
        niveau_satisfaction INTEGER,
        embouteillage_rencontre TEXT,
        heure_depart TEXT,
        jour_semaine TEXT
    )''')
    conn.commit()
    conn.close()

def save_trajet(data):
    conn = sqlite3.connect('mobilite_cameroun.db')
    c = conn.cursor()
    c.execute('''INSERT INTO trajets 
        (date, age, profession, ville, quartier_depart, quartier_arrivee, 
         moyen_transport, distance_km, duree_minutes, cout_cfa, 
         niveau_satisfaction, embouteillage_rencontre, heure_depart, jour_semaine)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
        (datetime.now().isoformat(), data['age'], data['profession'], data['ville'],
         data['quartier_depart'], data['quartier_arrivee'], data['moyen_transport'],
         data['distance_km'], data['duree_minutes'], data['cout_cfa'],
         data['niveau_satisfaction'], data['embouteillage_rencontre'],
         data['heure_depart'], data['jour_semaine']))
    conn.commit()
    conn.close()

def get_data():
    conn = sqlite3.connect('mobilite_cameroun.db')
    df = pd.read_sql_query("SELECT * FROM trajets ORDER BY id DESC", conn)
    conn.close()
    return df

# ==================== FONCTIONS D'ANALYSE ====================
def get_statistiques(df):
    if len(df) == 0:
        return None
    
    df['vitesse'] = (df['distance_km'] / df['duree_minutes']) * 60
    df['cout_par_km'] = df['cout_cfa'] / df['distance_km']
    
    stats = {
        'total_trajets': len(df),
        'distance_moyenne': df['distance_km'].mean(),
        'duree_moyenne': df['duree_minutes'].mean(),
        'cout_moyen': df['cout_cfa'].mean(),
        'vitesse_moyenne': df[df['vitesse'] < 60]['vitesse'].mean() if len(df) > 0 else 0,
        'satisfaction_moyenne': df['niveau_satisfaction'].mean(),
        'pourcentage_embouteillage': (df['embouteillage_rencontre'] == 'Oui').mean() * 100,
        'transport_moins_cher': df.groupby('moyen_transport')['cout_par_km'].mean().idxmin() if len(df) > 0 else 'N/A',
        'stats_par_ville': {},
        'stats_par_transport': {}
    }
    
    for ville in ['Douala', 'Yaoundé']:
        subset = df[df['ville'] == ville]
        stats['stats_par_ville'][ville] = {
            'nb_trajets': len(subset),
            'vitesse_moyenne': subset['vitesse'].mean() if len(subset) > 0 else 0,
            'satisfaction': subset['niveau_satisfaction'].mean() if len(subset) > 0 else 0
        }
    
    for transport in df['moyen_transport'].unique():
        subset = df[df['moyen_transport'] == transport]
        stats['stats_par_transport'][transport] = {
            'nb_trajets': len(subset),
            'cout_moyen': subset['cout_cfa'].mean(),
            'vitesse_moyenne': subset['vitesse'].mean(),
            'satisfaction': subset['niveau_satisfaction'].mean()
        }
    
    return stats

# ==================== INITIALISATION ====================
init_db()

# Initialisation de la note dans session state
if 'rating' not in st.session_state:
    st.session_state.rating = 3

# ==================== HEADER ====================
st.markdown("""
<div class="main-header">
    <h1> MobiCamer</h1>
    <p>Enquête sur la mobilité urbaine au Cameroun</p>
    <div class="badge">Données anonymes - Étude des transports</div>
</div>
""", unsafe_allow_html=True)

# ==================== MENU ====================
menu = st.radio(
    "",
    [" Collecte de données", " Tableau de bord"],
    horizontal=True,
    label_visibility="collapsed"
)

# ==================== PAGE 1 : COLLECTE DE DONNÉES ====================
if menu == " Collecte de données":
    st.markdown('<div class="section-title">Nouveau trajet</div>', unsafe_allow_html=True)
    
    # En-tête du formulaire
    st.markdown("""
    <div style="background: #F8FAFC; padding: 1rem; border-radius: 16px; margin-bottom: 1.5rem;">
        <p style="color: #0F172A; font-weight: 600; margin: 0;"> Remplissez les informations ci-dessous</p>
        <p style="color: #64748B; font-size: 0.8rem; margin: 4px 0 0 0;">Tous les champs sont obligatoires</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Section 1 : Informations usager 
    st.markdown("""
    <div style="background: white; padding: 1.2rem; border-radius: 16px; margin-bottom: 1rem; border: 1px solid #E2E8F0;">
        <p style="color: #0F172A; font-weight: 700; margin-bottom: 1rem;"> Informations usager</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        age = st.number_input(
            "Âge", 
            min_value=15, 
            max_value=100, 
            value=25,
            help="Âge de l'usager (entre 15 et 100 ans)"
        )
    
    with col2:
        profession = st.selectbox(
            "Profession", 
            ["Étudiant", "Fonctionnaire", "Commercial", "Informel", "Retraité", "Autre"],
            help="Secteur d'activité de l'usager"
        )
    
    # Section 2 : Détails du trajet
    st.markdown("""
    <div style="background: white; padding: 1.2rem; border-radius: 16px; margin-bottom: 1rem; margin-top: 1rem; border: 1px solid #E2E8F0;">
        <p style="color: #0F172A; font-weight: 700; margin-bottom: 1rem;"> Détails du trajet</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Ligne 1 : Ville
    ville = st.selectbox(
        "Ville", 
        ["Douala", "Yaoundé", "Garoua", "Bafoussam", "Bamenda"],
        help="Ville où se déroule le trajet"
    )
    
    # Ligne 2 : Quartiers (2 colonnes)
    col1, col2 = st.columns(2)
    
    with col1:
        quartier_depart = st.text_input(
            "Quartier de départ", 
            placeholder="Ex: Bonapriso, Mvog-Mbi, Akwa...",
            help="Quartier précis de départ"
        )
    
    with col2:
        quartier_arrivee = st.text_input(
            "Quartier d'arrivée", 
            placeholder="Ex: Bonamoussadi, Mokolo, Bessengue...",
            help="Quartier précis d'arrivée"
        )
    
    # Ligne 3 : Moyen de transport et Distance
    col1, col2 = st.columns(2)
    
    with col1:
        transport = st.selectbox(
            "Moyen de transport", 
            ["Moto-taxi (Bendskin)", "Taxi (Clando)", "Bus urbain", "Voiture personnelle", "Marche à pied", "Vélo"],
            help="Principal moyen de transport utilisé"
        )
    
    with col2:
        distance = st.number_input(
            "Distance (km)", 
            min_value=0.5, 
            max_value=50.0, 
            step=0.5, 
            value=5.0,
            help="Distance parcourue en kilomètres"
        )
    
    # Ligne 4 : Durée et Coût
    col1, col2 = st.columns(2)
    
    with col1:
        duree = st.number_input(
            "Durée (minutes)", 
            min_value=1, 
            max_value=180, 
            value=30,
            help="Durée totale du trajet en minutes"
        )
    
    with col2:
        cout = st.number_input(
            "Coût (FCFA)", 
            min_value=0, 
            max_value=5000, 
            value=500,
            step=50,
            help="Coût total du trajet en francs CFA"
        )
    
    # Ligne 5 : Heure et Jour
    col1, col2 = st.columns(2)
    
    with col1:
        heure_depart = st.time_input(
            "Heure de départ",
            help="Heure à laquelle le trajet a commencé"
        )
    
    with col2:
        jour_semaine = st.selectbox(
            "Jour de la semaine", 
            ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"],
            help="Jour où le trajet a été effectué"
        )
    
    # Section 3 : Évaluation avec système d'étoiles (hors formulaire)
    st.markdown("""
    <div style="background: white; padding: 1.2rem; border-radius: 16px; margin-bottom: 1rem; margin-top: 1rem; border: 1px solid #E2E8F0;">
        <p style="color: #0F172A; font-weight: 700; margin-bottom: 1rem;">⭐ Évaluation du trajet</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("<p style='font-weight: 500; margin-bottom: 0.5rem;'>Niveau de satisfaction</p>", unsafe_allow_html=True)
        
        # Affichage des étoiles cliquables (en dehors du formulaire)
        star_cols = st.columns(5)
        for i in range(5):
            with star_cols[i]:
                if st.button("⭐" if i < st.session_state.rating else "☆", key=f"star_{i}", help=f"{i+1} étoile(s)"):
                    st.session_state.rating = i + 1
                    st.rerun()
        
        st.caption(f"Note actuelle : {st.session_state.rating}/5")
    
    with col2:
        embouteillage = st.radio(
            "Embouteillages rencontrés ?",
            ["Oui", "Non"],
            horizontal=True,
            help="Avez-vous rencontré des embouteillages pendant votre trajet ?"
        )
    
    # Message d'avertissement
    st.caption("ℹ Toutes les données sont anonymes et seront utilisées uniquement à des fins d'étude statistique.")
    
    # Bouton de soumission centré
    st.markdown("<br>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button(" Envoyer les données", use_container_width=True, type="primary"):
            # Validation des champs obligatoires
            if not quartier_depart or not quartier_arrivee:
                st.error(" Veuillez renseigner les quartiers de départ et d'arrivée.")
            elif not ville:
                st.error(" Veuillez sélectionner une ville.")
            elif distance <= 0:
                st.error(" La distance doit être supérieure à 0.")
            elif duree <= 0:
                st.error(" La durée doit être supérieure à 0.")
            else:
                data = {
                    'age': age,
                    'profession': profession,
                    'ville': ville,
                    'quartier_depart': quartier_depart,
                    'quartier_arrivee': quartier_arrivee,
                    'moyen_transport': transport,
                    'distance_km': distance,
                    'duree_minutes': duree,
                    'cout_cfa': cout,
                    'niveau_satisfaction': st.session_state.rating,
                    'embouteillage_rencontre': embouteillage,
                    'heure_depart': str(heure_depart),
                    'jour_semaine': jour_semaine
                }
                save_trajet(data)
                
                # Message de succès stylisé
                st.markdown("""
                <div style="background: #D1FAE5; border-left: 4px solid #10B981; padding: 1rem; border-radius: 8px; margin-top: 1rem;">
                    <p style="color: #065F46; font-weight: 600; margin: 0;"> Données enregistrées avec succès !</p>
                    <p style="color: #065F46; font-size: 0.8rem; margin: 4px 0 0 0;">Merci pour votre contribution à l'amélioration de la mobilité au Cameroun.</p>
                </div>
                """, unsafe_allow_html=True)

# ==================== PAGE 2 : TABLEAU DE BORD ====================
else:
    df = get_data()
    stats = get_statistiques(df)
    
    if stats and stats['total_trajets'] > 0:
        # Première ligne de cartes
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"""
            <div class="stat-card">
                <div class="stat-number">{stats['total_trajets']}</div>
                <div class="stat-label">Trajets enregistrés</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="stat-card">
                <div class="stat-number">{stats['distance_moyenne']:.1f} km</div>
                <div class="stat-label">Distance moyenne</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
            <div class="stat-card">
                <div class="stat-number">{stats['duree_moyenne']:.0f} min</div>
                <div class="stat-label">Durée moyenne</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            st.markdown(f"""
            <div class="stat-card">
                <div class="stat-number">{stats['cout_moyen']:.0f} FCFA</div>
                <div class="stat-label">Coût moyen</div>
            </div>
            """, unsafe_allow_html=True)
        
        # Deuxième ligne de métriques
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Vitesse moyenne", f"{stats['vitesse_moyenne']:.1f} km/h")
        with col2:
            # Affichage de la satisfaction moyenne avec étoiles
            avg_satisfaction = stats['satisfaction_moyenne']
            stars_display = "⭐" * int(round(avg_satisfaction)) + "☆" * (5 - int(round(avg_satisfaction)))
            st.metric("Satisfaction moyenne", f"{avg_satisfaction:.1f}/5")
            st.caption(stars_display)
        with col3:
            st.metric("Embouteillages", f"{stats['pourcentage_embouteillage']:.1f}%")
        with col4:
            st.metric("Transport économique", stats['transport_moins_cher'])
        
        st.markdown("---")
        
        # Comparaison Douala vs Yaoundé
        st.markdown('<div class="section-title"> Douala vs Yaoundé</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Douala")
            d_stats = stats['stats_par_ville']['Douala']
            st.metric("Trajets", d_stats['nb_trajets'])
            st.metric("Vitesse moyenne", f"{d_stats['vitesse_moyenne']:.1f} km/h")
            satisfaction_douala = d_stats['satisfaction']
            stars_douala = "⭐" * int(round(satisfaction_douala)) + "☆" * (5 - int(round(satisfaction_douala)))
            st.metric("Satisfaction", f"{satisfaction_douala:.1f}/5")
            st.caption(stars_douala)
        
        with col2:
            st.subheader("Yaoundé")
            y_stats = stats['stats_par_ville']['Yaoundé']
            st.metric("Trajets", y_stats['nb_trajets'])
            st.metric("Vitesse moyenne", f"{y_stats['vitesse_moyenne']:.1f} km/h")
            satisfaction_yaounde = y_stats['satisfaction']
            stars_yaounde = "⭐" * int(round(satisfaction_yaounde)) + "☆" * (5 - int(round(satisfaction_yaounde)))
            st.metric("Satisfaction", f"{satisfaction_yaounde:.1f}/5")
            st.caption(stars_yaounde)
        
        st.markdown("---")
        
        # Performance par transport
        st.markdown('<div class="section-title"> Performance par moyen de transport</div>', unsafe_allow_html=True)
        
        transport_data = []
        for transport, data in stats['stats_par_transport'].items():
            satisfaction = data['satisfaction']
            stars = "⭐" * int(round(satisfaction)) + "☆" * (5 - int(round(satisfaction)))
            transport_data.append({
                'Transport': transport,
                'Trajets': data['nb_trajets'],
                'Coût moyen (FCFA)': f"{data['cout_moyen']:.0f}",
                'Vitesse moyenne (km/h)': f"{data['vitesse_moyenne']:.1f}",
                'Satisfaction': f"{satisfaction:.1f}/5",
                'Note': stars
            })
        
        st.dataframe(pd.DataFrame(transport_data), use_container_width=True)
    
    else:
        st.info(" Aucune donnée disponible. Commencez par ajouter des trajets dans l'onglet 'Collecte de données'.")

# ==================== FOOTER ====================
st.markdown("""
<div class="footer">
    <p>MobiCamer - Enquête sur la mobilité urbaine au Cameroun 🇨🇲</p>
    <p>Données collectées pour l'amélioration des transports</p>
</div>
""", unsafe_allow_html=True)
