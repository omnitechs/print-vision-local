# Local print vision

[English](README.md) · [Nederlands](README.nl.md) · [Deutsch](README.de.md) · [Français](README.fr.md)

Run the Obico spaghetti detector on JPEG snapshots with a local, token-protected CPU inference service.



## Prepare once

Use Python 3.12 in a clean virtual environment, Node.js 24 and at least 4 GiB free disk space. Run from the repository root. Preparation downloads the pinned loader, class names, licence and weights from Obico and checks their digests.

```sh
python -m pip install -r requirements.txt
node prepare.mjs
python -m unittest discover
```

## Inspect one frame

Example for a POSIX shell. Use a fresh random token and keep it local. Start in one terminal and pass the same environment variable to your client.

```sh
export ML_API_TOKEN="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
python server.py
```

```sh
curl -H "Authorization: Bearer $ML_API_TOKEN" --data-binary @frame.jpg -H "Content-Type: image/jpeg" http://127.0.0.1:3333/predict
```

`GET /health` exposes the model digest. `POST /predict` accepts a raw JPEG up to 2 MiB and four million pixels. Expect a detections array, 401 for a wrong token, 400 for an invalid frame or 429 while busy. Frames stay in memory.

**Can this stop a print?** No. It has no printer controls. The synthetic frame test demonstrates inference, not detection accuracy. Review suspected failures yourself.

## Model provenance

OmniTechs maintains the adapter. The model and loader come from [Obico at the pinned revision](https://github.com/TheSpaghettiDetective/obico-server/tree/df8190ef7500459599ebf398c3d1f653754792fd/ml_api). These external files are downloaded separately and remain under their upstream terms. See [the upstream licence](https://github.com/TheSpaghettiDetective/obico-server/blob/df8190ef7500459599ebf398c3d1f653754792fd/LICENSE). The MIT licence here covers our own adapter only.

## Test locally

Run from the repository root after installing the dependencies above.

```sh
python -m unittest discover
```

## Source and further reading

Built by [OmniTechs](https://omnitechs.nl/) in the Netherlands. [Read the workshop guide on monitoring a print remotely](https://omnitechs.nl/en/knowledge-base/monitor-a-print-remotely).

[Download a release](https://github.com/omnitechs/print-vision-local/releases) · [Contribute](CONTRIBUTING.md) · [Cite this software](CITATION.cff) · [MIT license](LICENSE)
