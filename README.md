# UsageFeatureExtraction

Extraction des caractéristiques et des mesures pour UsAge.

### Installation

- Utiliser un environnement virtuel (venv ou autre) avec Python 3.12
- Installer [Poetry](https://python-poetry.org/docs/main/#installation)
- Configurer les accès du repo de noisy-speech-eval avec le token actif.
  - Créer un [Personal Access Token (PAT)](https://docs.gitlab.com/ee/user/profile/personal_access_tokens.html) dans GitLab
  - Dans la commande ci-bas, remplacer '< password >' par la valeur du PAT 

```
poetry config http-basic.noisyeval __TOKEN__ <password>
```

- Lancer les commandes suivantes à partir de la racine du projet:

```
poetry install
poetry run download-stanza-models
```

## Documentation

Pour consulter la documentation, entrer les commandes suivantes dans le terminal:

- Mac ou Linux: 
```
make html
make open
```
- Windows:
```
make.bat html
make.bat open
```


### Contributeurs
 Laboratoire d'ingénierie Cognitive et Sémantique (LiNCS), http://lincs.etsmtl.ca, École de technologie supérieure (ÉTS)

- **[Frédéric Abiven, 2020]** 
- **[Laura Hernandez,2018]** 

### Troubleshooting

- Régler un problème de 'empty test suite' dans [PyCharm](https://www.jetbrains.com/help/pycharm/testing-frameworks.html). 
- Si la documentation ne s'affiche pas, utilisez la commande suivante: 
```
sphinx-build -M html source build
```

- Si la documentation s'affiche mal, entrer la commande suivante dans le terminal:
```
make clean
```
