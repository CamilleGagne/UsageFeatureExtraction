# UsageFeatureExtraction

Extraction des features et des mesures pour UsAge

### Installation

- Utiliser un environnement virtuel avec Python 3.12
- Créer un dossier appelé 'DementiaBank' à la racine du projet contenant 3 dossiers: control, dementia, nonidentifier.
- Ajouter les données appropriées dans chaque fichier.


#### Pour un environnement de développement
- Installer Poetry (https://python-poetry.org/docs/main/#installation)
- Créer un environnement virtuel (venv ou autre)
- Lancer la commande suivante à partir de la racine du projet
```
poetry install --with dev
```

#### Pour un environnement d'exécution seulement
```
poetry install
```
ou 
```
pip install .
```
 
### Utilisation

Pour éxécuter le code:

- Dans le terminal, entrer la commande : python pipeline.py