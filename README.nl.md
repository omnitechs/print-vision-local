# Camerabeelden lokaal controleren

[English](README.md) · [Nederlands](README.nl.md) · [Deutsch](README.de.md) · [Français](README.fr.md)

Controleer JPEG-beelden op losgeraakt filament met de spaghettidetector van Obico. De lokale dienst gebruikt de CPU en een toegangstoken.

## Eenmalige voorbereiding

Gebruik een schone virtuele omgeving met Python 3.12, Node.js 24 en minstens 4 GiB vrije schijfruimte. Start in de hoofdmap. De voorbereiding haalt de vastgelegde lader, klassenamen, licentie en gewichten van Obico op en controleert de controlesommen.

```sh
python -m pip install -r requirements.txt
node prepare.mjs
python -m unittest discover
```

## Eén beeld analyseren

Maak in een POSIX-shell een nieuw willekeurig token en houd het lokaal. Start de server in één terminal en geef dezelfde omgevingsvariabele aan de client.

```sh
export ML_API_TOKEN="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
python server.py
```

```sh
curl -H "Authorization: Bearer $ML_API_TOKEN" --data-binary @frame.jpg -H "Content-Type: image/jpeg" http://127.0.0.1:3333/predict
```

`GET /health` geeft de modelhash. `POST /predict` accepteert een onbewerkte JPEG tot 2 MiB en vier miljoen pixels. Het resultaat is een lijst detecties. Codes 401, 400 en 429 betekenen respectievelijk verkeerd token, ongeldig beeld en dienst bezet. Beelden blijven in het geheugen.

De dienst bestuurt of stopt geen printer. De synthetische test controleert de uitvoering van het model. De nauwkeurigheid is niet gemeten. Controleer vermoedelijke fouten zelf.

OmniTechs onderhoudt de adapter. Alleen deze valt onder MIT. Model en lader worden apart opgehaald bij [Obico](https://github.com/TheSpaghettiDetective/obico-server/tree/df8190ef7500459599ebf398c3d1f653754792fd/ml_api) onder de [oorspronkelijke licentie](https://github.com/TheSpaghettiDetective/obico-server/blob/df8190ef7500459599ebf398c3d1f653754792fd/LICENSE).

## Lokaal testen

Voer na de installatie deze opdrachten uit in de hoofdmap van het project.

```sh
python -m unittest discover
```

## Herkomst en documentatie

Ontwikkeld door [OmniTechs](https://omnitechs.nl/) in Nederland. [Lees de handleiding](https://omnitechs.nl/kennisbank/print-op-afstand-volgen)

[Versies](https://github.com/omnitechs/print-vision-local/releases) · [Bijdragen](CONTRIBUTING.md) · [Citeren](CITATION.cff) · [MIT-licentie](LICENSE)
