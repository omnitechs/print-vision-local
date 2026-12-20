# Analyser les images en local

[English](README.md) · [Nederlands](README.nl.md) · [Deutsch](README.de.md) · [Français](README.fr.md)

Détectez les amas de filament sur des JPEG avec le détecteur de spaghettis d’Obico. Le service local utilise le processeur et un jeton d’accès.

## Préparation initiale

Utilisez un environnement virtuel neuf avec Python 3.12, Node.js 24 et au moins 4 Gio libres. Depuis la racine du projet, téléchargez les versions fixées du chargeur, des classes, de la licence et des poids d’Obico. Le script contrôle leurs empreintes.

```sh
python -m pip install -r requirements.txt
node prepare.mjs
python -m unittest discover
```

## Analyser une image

Créez un jeton aléatoire neuf dans un shell POSIX et gardez-le en local. Lancez le serveur dans un terminal et transmettez la même variable d’environnement au client.

```sh
export ML_API_TOKEN="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
python server.py
```

```sh
curl -H "Authorization: Bearer $ML_API_TOKEN" --data-binary @frame.jpg -H "Content-Type: image/jpeg" http://127.0.0.1:3333/predict
```

`GET /health` fournit l’empreinte du modèle. `POST /predict` accepte un JPEG brut de 2 Mio et quatre millions de pixels maximum. Le résultat est une liste de détections. Les codes 401, 400 et 429 indiquent respectivement un jeton erroné, une image invalide ou un service occupé. Les images restent en mémoire.

Le service ne commande pas l’imprimante et ne peut pas l’arrêter. Le test synthétique vérifie l’exécution du modèle. La précision reste à mesurer. Vérifiez vous-même les alertes.

OmniTechs maintient l’adaptateur. Seul cet adaptateur relève ici de MIT. Le modèle et le chargeur sont téléchargés séparément depuis la [révision fixée d’Obico](https://github.com/TheSpaghettiDetective/obico-server/tree/df8190ef7500459599ebf398c3d1f653754792fd/ml_api) et restent soumis à la [licence d’origine](https://github.com/TheSpaghettiDetective/obico-server/blob/df8190ef7500459599ebf398c3d1f653754792fd/LICENSE).

## Tests en local

Après installation, lancez les tests à la racine du projet.

```sh
python -m unittest discover
```

## Origine et documentation

Développé par [OmniTechs](https://omnitechs.nl/fr) aux Pays-Bas. [Consulter le guide](https://omnitechs.nl/fr/camera-imprimante-3d)

[Versions](https://github.com/omnitechs/print-vision-local/releases) · [Contribuer](CONTRIBUTING.md) · [Citer ce logiciel](CITATION.cff) · [Licence MIT](LICENSE)
