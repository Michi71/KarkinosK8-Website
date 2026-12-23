# Website zu Karkinos K8

Startseite, Hilfe, Datenschutz und Impressum, auf Englisch (`docs/`) und Deutsch
(`docs/de/`). HTML und CSS, dazu ein kleines Skript für den Player des
Demo-Songs (`docs/demo.js`): keine Cookies, nichts von fremden Servern.

## Ändern

- Deine Angaben stehen in `site.json`: Name, Anschrift und E-Mail sind nötig,
  Telefon, USt-IdNr., App-Store-Link und Webadresse (`base_url`) kommen dazu,
  wenn es sie gibt.
- Die Texte stehen in `build.py`, das Aussehen in `docs/style.css`.
- Danach `python3 build.py`. Die Seiten in `docs/` nie von Hand ändern.

Solange eine nötige Angabe fehlt, steht sie als markierte Lücke auf den Seiten,
und die Seiten bitten Suchmaschinen, sie nicht aufzunehmen.

## Demo-Song

Der Song entsteht im Repo des Synths mit `tools/demo/make_voyage.py`. Danach
hier `python3 make_demo.py ../WaveSynth/clips/voyage/mix.wav`: Das schreibt die
MP3 und die Daten der Grafik nach `docs/audio/`. Die Abschnitte und die Presets
dazu stehen in `build.py`.

## Vor dem Veröffentlichen

1. `site.json` ausfüllen, `python3 build.py --check` meldet keine Lücke mehr.
   Name und Anschrift sind ab dann öffentlich, im Repo wie auf der Seite.
2. Impressum und Datenschutzerklärung vom Anwalt lesen lassen. Die Texte sind
   ein Entwurf.
3. Domain bestätigen: In den Einstellungen des GitHub-Profils unter Pages
   `michi71.com` eintragen und den TXT-Eintrag, den GitHub nennt, beim
   Domain-Anbieter anlegen. Er bleibt dauerhaft stehen: Er verhindert, dass
   andere die Domain bei GitHub benutzen.
4. Öffentliches Repo auf GitHub anlegen, diesen Ordner committen und nach `main`
   pushen. Dann im Repo Settings, Pages, Source "Deploy from a branch", Branch
   `main`, Ordner `/docs`, Save.
5. Auf derselben Seite unter "Custom domain" `karkinos.michi71.com` eintragen,
   Save. GitHub legt dabei eine Datei `CNAME` im Repo an: danach `git pull`, und
   die Datei nie löschen.
6. Erst jetzt beim Domain-Anbieter den DNS-Eintrag anlegen: Typ `CNAME`, Name
   `karkinos`, Ziel `<github-name>.github.io`, ohne den Namen des Repos. Keinen
   Platzhalter-Eintrag (`*.michi71.com`) verwenden. Es kann bis zu 24 Stunden
   dauern, bis der Eintrag überall gilt.
7. Wenn GitHub das Zertifikat geholt hat, "Enforce HTTPS" einschalten. Auch das
   kann bis zu 24 Stunden dauern.
8. In App Store Connect eintragen:

   | | Englisch | Deutsch |
   |---|---|---|
   | Support-URL | `https://karkinos.michi71.com/support.html` | `https://karkinos.michi71.com/de/support.html` |
   | Datenschutz-URL | `https://karkinos.michi71.com/privacy.html` | `https://karkinos.michi71.com/de/privacy.html` |

Ändert sich die Webadresse, dann `base_url` in `site.json` anpassen,
`python3 build.py` ausführen und die Schritte 5 bis 8 mit der neuen Adresse
wiederholen.

Die Bilder des Bedienfelds stammen aus dem Synth (Version 1.5.0). Nach einer
sichtbaren Änderung dort müssen sie neu gemacht werden.
