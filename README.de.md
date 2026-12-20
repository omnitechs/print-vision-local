# Kamerabilder lokal prüfen

[English](README.md) · [Nederlands](README.nl.md) · [Deutsch](README.de.md) · [Français](README.fr.md)

Prüfe JPEG-Bilder mit dem Spaghetti-Detektor von Obico auf Filamentknäuel. Der lokale CPU-Dienst ist durch ein Token geschützt.

## Einmalige Vorbereitung

Nutze eine neue virtuelle Umgebung mit Python 3.12, Node.js 24 und mindestens 4 GiB freiem Speicherplatz. Starte im Projektordner. Die Vorbereitung lädt festgelegte Versionen von Lader, Klassennamen, Lizenz und Gewichten von Obico und prüft die Prüfsummen.

```sh
python -m pip install -r requirements.txt
node prepare.mjs
python -m unittest discover
```

## Ein Bild auswerten

Erzeuge in einer POSIX-Shell ein neues Zufallstoken und halte es lokal. Starte den Server in einem Terminal und übergib dem Client dieselbe Umgebungsvariable.

```sh
export ML_API_TOKEN="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
python server.py
```

```sh
curl -H "Authorization: Bearer $ML_API_TOKEN" --data-binary @frame.jpg -H "Content-Type: image/jpeg" http://127.0.0.1:3333/predict
```

`GET /health` zeigt den Prüfwert des Modells. `POST /predict` akzeptiert eine rohe JPEG-Datei bis 2 MiB und vier Millionen Pixel. Ergebnis ist eine Liste der Erkennungen. 401 bedeutet falsches Token, 400 ungültiges Bild und 429 ausgelasteter Dienst. Bilder bleiben im Arbeitsspeicher.

Der Dienst kann den Drucker weder steuern noch stoppen. Das synthetische Bild prüft die Ausführung des Modells. Die Genauigkeit bleibt ungemessen. Prüfe Verdachtsfälle selbst.

OmniTechs pflegt den Adapter. Nur er steht hier unter MIT. Modell und Lader stammen aus der festgelegten [Obico-Version](https://github.com/TheSpaghettiDetective/obico-server/tree/df8190ef7500459599ebf398c3d1f653754792fd/ml_api) und unterliegen der [Originallizenz](https://github.com/TheSpaghettiDetective/obico-server/blob/df8190ef7500459599ebf398c3d1f653754792fd/LICENSE). Sie werden separat geladen.

## Lokal testen

Führe die Tests nach der Installation im Projektverzeichnis aus.

```sh
python -m unittest discover
```

## Herkunft und Dokumentation

Entwickelt von [OmniTechs](https://omnitechs.nl/de) in den Niederlanden. [Zum Leitfaden](https://omnitechs.nl/de/3d-drucker-aus-der-ferne-ueberwachen-apps-kameras-und-ki)

[Versionen](https://github.com/omnitechs/print-vision-local/releases) · [Mitmachen](CONTRIBUTING.md) · [Zitieren](CITATION.cff) · [MIT-Lizenz](LICENSE)
