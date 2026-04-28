#  MobiCamer - Enquête sur la mobilité urbaine au Cameroun

##  Description

MobiCamer est une application web de collecte et d'analyse de données sur la mobilité urbaine au Cameroun. Elle permet de recueillir des informations sur les habitudes de déplacement des usagers (trajets, moyens de transport, coûts, durées, satisfaction) et de générer des statistiques descriptives pour améliorer la compréhension des besoins en transports.

##  Objectifs

- Collecter des données anonymes sur les déplacements urbains
- Analyser les habitudes de transport par ville (Douala, Yaoundé, etc.)
- Évaluer la satisfaction des usagers par moyen de transport
- Identifier les moyens de transport les plus économiques
- Fournir des statistiques pour aider à la prise de décision

##  Fonctionnalités

### 1. Collecte de données
- Formulaire complet avec :
- Informations usager (âge, profession)
- Détails du trajet (ville, quartiers, moyen de transport, distance, durée, coût, heure, jour)
- Évaluation avec système de notation par étoiles (1 à 5)
- Indicateur d'embouteillage

### 2. Tableau de bord analytique
- Cartes statistiques :
- Nombre total de trajets
- Distance moyenne
- Durée moyenne
- Coût moyen
- Vitesse moyenne
- Satisfaction moyenne (avec affichage étoiles)
- Pourcentage d'embouteillages
- Transport le plus économique
- Comparaison Douala vs Yaoundé
- Performance par moyen de transport (tableau détaillé)

### 3. Base de données locale
- Stockage SQLite persistant
- Conservation historique des données

## 🛠️ Technologies utilisées

| Technologie |  Utilisation |
|-------------|-------------|
| Python |  Langage principal |
| Streamlit |  Framework web |
| Pandas |  Manipulation de données |
| NumPy |  Calculs numériques |
| SQLite3 |  Base de données |

##  Installation

### Prérequis

- Python 3.12 ou supérieur
- Pip (gestionnaire de paquets Python)

### Étapes d'installation

1. **Cloner ou télécharger le projet**

git clone https://github.com/kemaleu/MobiCamer.git
cd MobiCamer
