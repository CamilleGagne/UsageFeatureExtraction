# UsageFeatureExtraction

Extraction des caractéristiques et des mesures pour UsAge.

### Installation

- Utiliser un environnement virtuel (venv ou autre) avec Python 3.12
- Créer un dossier appelé 'DementiaBank' à la racine du projet contenant 3 dossiers: control, dementia, nonidentifie.
- Ajouter les données appropriées dans chaque fichier. Les fichiers devraient être encodés en UTF-8.


#### Pour un environnement de développement
- Installer [Poetry](https://python-poetry.org/docs/main/#installation)
- Configurer les accès du repo de noisy-speech-eval avec le token actif.
  - Créer un [Personal Access Token (PAT)](https://docs.gitlab.com/ee/user/profile/personal_access_tokens.html) dans GitLab
  - Dans la commande ci-bas, remplacer '< password >' par la valeur du PAT 
```
poetry config http-basic.noisyeval __TOKEN__ <password>
```

- Lancer les commandes suivantes à partir de la racine du projet:
```
poetry install --with dev
```

#### Pour un environnement d'exécution seulement
```
poetry install
poetry run download-stanza-models
```
ou 
```
pip install .
```
## Documentation

Pour consulter la documentation, entrer les commandes suivantes dans le terminal:
```
make html

open build/html/index.html       # Mac
xdg-open build/html/index.html   # Linux
start build/html/index.html      # Windows
```


### Contributeurs
 Laboratoire d'ingénierie Cognitive et Sémantique (LiNCS), http://lincs.etsmtl.ca, École de technologie supérieure (ÉTS)

- **[Frédéric Abiven, 2020]** 
- **[Laura Hernandez,2018]** 

### Troubleshooting

- Régler un problème de 'empty test suite' dans [PyCharm](https://www.jetbrains.com/help/pycharm/testing-frameworks.html). 
