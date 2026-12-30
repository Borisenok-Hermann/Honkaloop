# Honkaloop

Ein Farb-Rätsel mit Autos fürs iPhone (läuft im Browser, z. B. Safari).

Schick Autos aus den Warteschlangen auf die Ringstraße. Jedes parkt oben in der Spur mit seiner Farbe und schiebt unten eins heraus. Einfarbige Spuren verschwinden. Auf den Ring passen nur 5 Autos.

## Funktionen

- 300 geprüfte Level, danach endlos mit gemischten Farben
- Schrankenspuren, verdeckte und gekoppelte Autos, gesperrte Spuren
- Zug zurück, Tipp, Helfer, Garage, fünf Welten, Stadt, Glücksrad, Album, Erfolge
- Fortschritt wird im Browser gespeichert

## Aufbau

- `index.html`: das Spiel, `cars/`: vorgerenderte 3D-Autos und Kulisse, `fonts/`: Schriften Lilita One und Nunito (SIL Open Font License)
- `audio/`: Musik und Geräusche, vollständig selbst erzeugt mit `werkzeug/ton` (Python, numpy, scipy, ffmpeg)
- `werkzeug/`: Automodelle mit Bildausgabe (`render.html`, `render.py`, braucht das npm-Paket three) und Level-Generator (`gen.js`, `core.js`)

## Versionen

Siehe [CHANGELOG.md](CHANGELOG.md).

## Copyright

© 2026 Dennis Hermann. Alle Rechte vorbehalten.

Die Schriften Lilita One und Nunito stehen unter der SIL Open Font License (Lizenztexte in `fonts/`).
