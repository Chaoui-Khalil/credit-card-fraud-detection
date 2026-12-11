# Système de Détection de Fraude

Application Streamlit pour la détection de fraude par carte de crédit utilisant le modèle XGBoost.

> **Démo en ligne (accès libre) :** [**Ouvrir l'application sur Streamlit Cloud**](https://credit-card-fraud-detection-ojtgn6gc9ejjzee7gdvumz.streamlit.app)  
> *Aucune installation requise — testez directement dans votre navigateur.*

## Fonctionnalités enrichies

**Trois modes de saisie:**
- Valeurs aléatoires (avec bouton de régénération)
- Saisie manuelle
- Upload de fichiers CSV

**Visualisations avancées:**
- Jauge de probabilité interactive (Plotly)
- Métriques détaillées avec deltas
- Tableau récapitulatif complet
- Gradient de couleurs pour les niveaux de risque

**Indicateurs contextuels:**
- Conversion du temps en date/heure lisible
- Alertes sur montants élevés/faibles
- Niveau de risque (Faible/Moyen/Élevé)

## Installation

```bash
# Installer les dépendances
pip install -r requirements.txt

# Lancer l'application
streamlit run App.py
```

## Utilisation

1. **Choisir le mode de saisie** dans la sidebar
2. **Ajuster les paramètres** de la transaction (Time, Amount, V1-V28)
3. **Cliquer sur "Analyser la Transaction"**
4. **Consulter les résultats** avec visualisations interactives


## Jauge de risque
- **Faible (0-30%):** #D1FAE5
- **Moyen (30-70%):** #FEF3C7
- **Élevé (70-100%):** #FED7D7

## Résultats affichés

- Classification (Fraude/Légitime)
- Probabilité de fraude en %
- Jauge visuelle interactive avec gradient de couleurs
- Tableau récapitulatif détaillé
- Actions recommandées (si fraude détectée)

## Configuration requise

- Python 3.8+
- Streamlit 1.28+
- XGBoost 2.0+
- Plotly 5.17+
- Fichier modèle: `xgb_fraud_model.pkl`


## Conseils d'utilisation

- Utilisez le mode "Valeurs aléatoires" pour tester rapidement différents scénarios
- Le mode "Upload CSV" permet d'analyser plusieurs transactions en batch
- Les features V1-V28 sont dans un expander pour ne pas surcharger l'interface
- Consultez la sidebar pour les statistiques du modèle
- Les couleurs des alertes vous guident immédiatement sur le niveau de risque

## Sécurité et confidentialité

Les features V1-V28 sont le résultat d'une transformation PCA appliquée aux données originales pour préserver la confidentialité des clients.