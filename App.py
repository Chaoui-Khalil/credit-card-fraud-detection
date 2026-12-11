import streamlit as st
import pandas as pd
import numpy as np
import joblib
import plotly.graph_objects as go
from datetime import datetime, timedelta

# Configuration de la page
st.set_page_config(
    page_title="Détection de Fraude",
    page_icon="🔒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personnalisé pour améliorer l'apparence
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #2C3E50;
        margin-bottom: 0.5rem;
        letter-spacing: -0.5px;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #7F8C8D;
        margin-bottom: 2rem;
        font-weight: 400;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 0.5rem;
        color: white;
    }
    .fraud-alert {
        background: linear-gradient(135deg, #FFF5F5 0%, #FED7D7 100%);
        padding: 1.5rem;
        border-radius: 0.75rem;
        border-left: 5px solid #E53E3E;
        margin: 1rem 0;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    .safe-alert {
        background: linear-gradient(135deg, #F0FFF4 0%, #C6F6D5 100%);
        padding: 1.5rem;
        border-radius: 0.75rem;
        border-left: 5px solid #38A169;
        margin: 1rem 0;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    .suspect-alert {
        background: linear-gradient(135deg, #FFFBEB 0%, #FEF3C7 100%);
        padding: 1.5rem;
        border-radius: 0.75rem;
        border-left: 5px solid #F59E0B;
        margin: 1rem 0;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    .stButton>button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 0.5rem;
        padding: 0.75rem 2rem;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 15px rgba(102, 126, 234, 0.3);
    }
    </style>
""", unsafe_allow_html=True)

# Chargement du modèle et du scaler avec gestion d'erreur
@st.cache_resource
def load_model_and_scaler():
    try:
        model = joblib.load(open("xgb_fraud_model.pkl", "rb"))
        scaler = joblib.load(open("scaler.pkl", "rb"))
        return model, scaler
    except FileNotFoundError as e:
        st.error(f"Fichier introuvable: {str(e)}")
        st.error("Assurez-vous que 'lr_fraud_model.pkl' et 'scaler.pkl' sont présents dans le répertoire.")
        st.stop()
    except Exception as e:
        st.error(f"Erreur lors du chargement: {str(e)}")
        st.stop()

model, scaler = load_model_and_scaler()

# En-tête
st.markdown('<div class="main-header">Système de Détection de Fraude</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Analyse en temps réel des transactions par carte de crédit</div>', unsafe_allow_html=True)

# Sidebar pour les options
with st.sidebar:
    st.header("Configuration")
    
    # Mode de saisie
    input_mode = st.radio(
        "Mode de saisie:",
        ["Valeurs aléatoires", "Transaction manuelle", "Upload CSV"],
        help="Choisissez comment entrer les données de transaction"
    )
    
    st.divider()
    
    # Statistiques du modèle (exemple)
    st.subheader("Statistiques du modèle")
    st.metric("Précision", "59 %", help="Précision globale du modèle")
    st.metric("Rappel", "87%", help="Capacité à détecter les fraudes")
    st.metric("F1-Score", "70%", help="Score F1 global")
    
    st.divider()
    
    # Seuils de détection
    st.subheader("Seuils de Détection")
    fraud_threshold = st.slider(
        "Seuil de fraude (%)",
        min_value=30,
        max_value=95,
        value=50,
        step=5,
        help="Probabilité au-dessus de laquelle une transaction est considérée comme frauduleuse"
    )
    
    st.divider()
    
    # Informations
    with st.expander("À propos"):
        st.write("""
        Ce système utilise un modèle de XGBoost entraîné sur des données 
        de transactions de cartes de crédit pour détecter les fraudes potentielles.
        
        **Caractéristiques:**
        - Analyse en temps réel
        - Score de probabilité de fraude
        - Visualisation des facteurs de risque
        - Normalisation des données avec StandardScaler
        """)

# Fonction pour générer des valeurs aléatoires
def generate_random_transaction(seed=None):
    if seed is not None:
        np.random.seed(seed)
    
    random_features = {f'V{i}': np.random.normal(0, 1) for i in range(1, 29)}
    random_amount = round(np.random.exponential(scale=88), 2)
    
    return random_features, random_amount



# Initialisation des valeurs
if 'transaction_data' not in st.session_state:
    st.session_state.transaction_data = generate_random_transaction()
    st.session_state.transaction_count = 0

# Initialiser l'historique des transactions
if 'transaction_history' not in st.session_state:
    st.session_state.transaction_history = []

# Gestion du mode de saisie
if input_mode == "Valeurs aléatoires":
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.info("Génération automatique de valeurs aléatoires pour la transaction")
    
    with col2:
        if st.button("Nouvelle transaction", use_container_width=True):
            st.session_state.transaction_data = generate_random_transaction()
            st.session_state.transaction_count += 1
            st.rerun()
    
    features, amount = st.session_state.transaction_data

elif input_mode == "Transaction manuelle":
    st.info("Saisissez manuellement les détails de la transaction")
    features, amount = generate_random_transaction()
    
elif input_mode == "Upload CSV":
    st.info("Uploadez un fichier CSV contenant les données de transaction")
    uploaded_file = st.file_uploader("Choisir un fichier CSV", type=['csv'])
    
    if uploaded_file is not None:
        try:
            df = pd.read_csv(uploaded_file)
            st.success(f"Fichier chargé avec succès! {len(df)} transaction(s) trouvée(s)")
            st.dataframe(df.head())
        except Exception as e:
            st.error(f"Erreur lors de la lecture du fichier: {str(e)}")
    
    features, amount = generate_random_transaction()

# Affichage des entrées
st.subheader("Détails de la Transaction")

col1, col2 = st.columns(2)

with col1:
    st.markdown("**Montant**")
    amount_input = st.number_input(
        "Montant de la transaction (€)",
        min_value=0.0,
        value=float(amount),
        format="%.2f",
        help="Montant de la transaction en euros"
    )
    
    # Indicateur visuel du montant
    if amount_input > 1000:
        st.warning("Montant élevé")
    elif amount_input < 10:
        st.info("Petit montant")

with col2:
    st.markdown("**Statistiques rapides**")
    st.metric("Montant", f"{amount_input:.2f} €")
    st.metric("Transaction ID", f"TX-{datetime.now().strftime('%Y%m%d%H%M%S')}")

# Caractéristiques V1-V28 dans un expander pour ne pas surcharger l'interface
with st.expander("Caractéristiques PCA (V1-V28)", expanded=False):
    st.write("*Ces caractéristiques sont le résultat d'une transformation PCA pour des raisons de confidentialité.*")
    
    # Organiser en grille 4 colonnes
    cols = st.columns(4)
    feature_inputs = {}
    
    for i in range(1, 29):
        col_idx = (i - 1) % 4
        with cols[col_idx]:
            feature_inputs[f'V{i}'] = st.number_input(
                f"V{i}",
                value=float(round(features[f'V{i}'], 4)),
                format="%.4f",
                key=f"v{i}_{st.session_state.transaction_count}"
            )

# Bouton de prédiction principal
st.divider()

col1, col2, col3 = st.columns([1, 2, 1])

with col2:
    predict_button = st.button(
        "Analyser la Transaction",
        type="primary",
        use_container_width=True
    )

if predict_button:
    # Créer le DataFrame d'entrée
    input_data = {**feature_inputs, "Amount": amount_input}
    input_df = pd.DataFrame([input_data])
    
    # Réordonner les colonnes (V1-V28 + Amount)
    cols_order = [f'V{i}' for i in range(1, 29)] + ['Amount']
    input_df = input_df[cols_order]
    
    # Prédiction avec animation
    with st.spinner('Analyse en cours...'):
        # Transformer les données avec le scaler (seulement Amount)
        input_df[['Amount']] = scaler.transform(input_df[['Amount']])
        
        # Prédiction
        prediction = model.predict(input_df)[0]
        proba = model.predict_proba(input_df)[0]
        fraud_proba = proba[1]
        safe_proba = proba[0]
    
    # Résultats
    st.subheader("Résultats de l'Analyse")
    
    # Utiliser le seuil personnalisé
    fraud_proba_percent = fraud_proba * 100
    
    if fraud_proba_percent >= fraud_threshold:
        transaction_status = "FRAUD"
    else:
        transaction_status = "SAFE"
    
    # Sauvegarder dans l'historique
    transaction_record = {
        "Timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Montant": f"{amount_input:.2f} €",
        "Probabilité": f"{fraud_proba:.1%}",
        "Statut": transaction_status
    }
    st.session_state.transaction_history.insert(0, transaction_record)
    # Garder seulement les 50 dernières transactions
    if len(st.session_state.transaction_history) > 50:
        st.session_state.transaction_history = st.session_state.transaction_history[:50]
    
    # Affichage conditionnel selon le résultat
    if transaction_status == "FRAUD":
        st.markdown(f"""
        <div class="fraud-alert">
            <h2 style="color: #C53030; margin-top: 0;">⚠️ FRAUDE DÉTECTÉE</h2>
            <p style="color: #C53030;font-size: 1.1rem; margin-bottom: 0;">
                Cette transaction présente un <strong>risque élevé de fraude</strong>.
                <br>Probabilité de fraude: <strong style="color: #C53030;">{fraud_proba:.1%}</strong>
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        st.warning("**Actions recommandées:**")
        st.write("""
        - Bloquer la transaction immédiatement
        - Contacter le titulaire de la carte
        - Enregistrer l'incident dans le système
        - Vérifier les transactions récentes similaires
        """)
        
    else:
        st.markdown(f"""
        <div class="safe-alert">
            <h2 style="color: #2F855A; margin-top: 0;">✓ TRANSACTION SÛRE</h2>
            <p style="color: #2F855A; font-size: 1.1rem; margin-bottom: 0;">
                Cette transaction semble <strong>légitime</strong>.
                <br>Probabilité de fraude: <strong style="color: #2F855A;">{fraud_proba:.1%}</strong>
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    # Visualisation de la probabilité
    st.divider()
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Jauge de probabilité
        fig = go.Figure(go.Indicator(
            mode = "gauge+number+delta",
            value = fraud_proba * 100,
            domain = {'x': [0, 1], 'y': [0, 1]},
            title = {'text': "Risque de Fraude (%)", 'font': {'size': 24, 'color': '#2C3E50'}},
            delta = {'reference': 50},
            gauge = {
                'axis': {'range': [None, 100], 'tickwidth': 1, 'tickcolor': "#34495E"},
                'bar': {'color': "#E53E3E" if fraud_proba > 0.5 else "#38A169"},
                'bgcolor': "white",
                'borderwidth': 2,
                'bordercolor': "#BDC3C7",
                'steps': [
                    {'range': [0, 30], 'color': '#D1FAE5'},
                    {'range': [30, 70], 'color': '#FEF3C7'},
                    {'range': [70, 100], 'color': '#FED7D7'}
                ],
                'threshold': {
                    'line': {'color': "#C53030", 'width': 4},
                    'thickness': 0.75,
                    'value': 90
                }
            }
        ))
        
        fig.update_layout(
            height=300,
            margin=dict(l=20, r=20, t=50, b=20),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)'
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Métriques détaillées
        st.metric(
            "Probabilité de Fraude",
            f"{fraud_proba:.1%}",
            delta=f"{fraud_proba - 0.5:.1%}" if fraud_proba > 0.5 else None,
            delta_color="inverse"
        )
        
        st.metric(
            "Probabilité Légitime",
            f"{safe_proba:.1%}",
            delta=f"{safe_proba - 0.5:.1%}" if safe_proba > 0.5 else None
        )
        
        st.metric(
            "Décision",
            "BLOQUER" if prediction == 1 else "AUTORISER",
            delta=None
        )
    
    # Tableau récapitulatif
    st.divider()
    st.subheader("Récapitulatif de la Transaction")
    
    summary_data = {
        "Critère": [
            "Timestamp",
            "Montant",
            "Classification",
            "Score de Confiance",
            "Niveau de Risque"
        ],
        "Valeur": [
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            f"{amount_input:.2f} €",
            transaction_status,
            f"{max(fraud_proba, safe_proba):.1%}",
            "ÉLEVÉ" if fraud_proba_percent >= 70 else ("MOYEN" if fraud_proba_percent >= 30 else "FAIBLE")
        ]
    }
    
    st.table(pd.DataFrame(summary_data))

# Afficher l'historique des transactions
if len(st.session_state.transaction_history) > 0:
    st.divider()
    st.subheader("📊 Historique des Transactions Récentes")
    
    # Créer un DataFrame à partir de l'historique
    history_df = pd.DataFrame(st.session_state.transaction_history)
    
    # Fonction pour styliser le statut
    def color_status(val):
        if val == "FRAUD":
            return 'background-color: #FED7D7; color: #C53030; font-weight: bold'
        else:  # SAFE
            return 'background-color: #C6F6D5; color: #2F855A; font-weight: bold'
    
    # Appliquer le style
    styled_df = history_df.style.map(color_status, subset=['Statut'])
    
    # Statistiques rapides
    col1, col2, col3 = st.columns(3)
    
    total_transactions = len(history_df)
    fraud_count = len(history_df[history_df['Statut'] == 'FRAUD'])
    safe_count = len(history_df[history_df['Statut'] == 'SAFE'])
    
    with col1:
        st.metric("Total", total_transactions, help="Nombre total de transactions analysées")
    
    with col2:
        fraud_rate = (fraud_count / total_transactions * 100) if total_transactions > 0 else 0
        st.metric("Fraudes", fraud_count, f"{fraud_rate:.1f}%", delta_color="inverse")
    
    with col3:
        safe_rate = (safe_count / total_transactions * 100) if total_transactions > 0 else 0
        st.metric("Sûres", safe_count, f"{safe_rate:.1f}%")
    
    # Afficher le tableau
    st.dataframe(
        styled_df,
        use_container_width=True,
        hide_index=True,
        height=400
    )
    
    # Graphique de distribution des statuts
    st.subheader("Distribution des Statuts")
    
    status_counts = history_df['Statut'].value_counts()
    
    colors_map = {
        'FRAUD': '#E53E3E',
        'SAFE': '#38A169'
    }
    
    fig = go.Figure(data=[
        go.Bar(
            x=status_counts.index,
            y=status_counts.values,
            marker_color=[colors_map.get(status, '#667eea') for status in status_counts.index],
            text=status_counts.values,
            textposition='auto',
        )
    ])
    
    fig.update_layout(
        title="Répartition des Transactions par Statut",
        xaxis_title="Statut",
        yaxis_title="Nombre de Transactions",
        showlegend=False,
        height=300,
        margin=dict(l=20, r=20, t=40, b=20),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Bouton pour effacer l'historique
    if st.button("🗑️ Effacer l'historique", type="secondary"):
        st.session_state.transaction_history = []
        st.rerun()

# Footer
st.divider()
st.caption("Système de détection de fraude - Développé avec XGBoost et Streamlit")