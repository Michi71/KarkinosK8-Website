#!/usr/bin/env python3
"""Writes the pages in docs/ from the texts below and the details in site.json.

  python3 build.py           writes the pages; says which details are missing
  python3 build.py --check   the same, and fails while a detail is missing

A missing detail stands on the page as a marked gap, and the pages then ask
search engines to stay away. Nothing here goes on the internet.
"""
import html
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
OUT = HERE / "docs"
SITE = json.loads((HERE / "site.json").read_text(encoding="utf-8"))
SITE = {k: str(v or "").strip() for k, v in SITE.items()}
for k in ("base_url", "app_store_url"):
    if SITE.get(k) and not SITE[k].startswith("https://"):
        sys.exit(f"{k} in site.json must start with https://")
NEEDED = {
    "name": ("your full name", "dein voller Name"),
    "street": ("street and number", "Straße und Hausnummer"),
    "city": ("postcode and town", "PLZ und Ort"),
    "country": ("country", "Land"),
    "email": ("e-mail address", "E-Mail-Adresse"),
}
MISSING = [k for k in NEEDED if not SITE.get(k, "").strip()]
UPDATED = {"en": "23 December 2026", "de": "23. Dezember 2026"}


def detail(key, lang):
    value = SITE.get(key, "").strip()
    if not value:
        return f'<span class="todo">{NEEDED[key][lang == "de"]}</span>'
    value = html.escape(value)
    return f'<a href="mailto:{value}">{value}</a>' if key == "email" else value


def address(lang):
    lines = [detail(k, lang) for k in ("name", "street", "city", "country")]
    return "<address>" + "<br>\n".join(lines) + "</address>"


def contact(lang):
    lines = [("E-mail: " if lang == "en" else "E-Mail: ") + detail("email", lang)]
    if SITE.get("phone", "").strip():
        lines.append(("Phone: " if lang == "en" else "Telefon: ") + html.escape(SITE["phone"]))
    return "<p>" + "<br>\n".join(lines) + "</p>"


def image(name, widths, size, alt, lang, cls="", first=False):
    up = "" if lang == "en" else "../"
    srcset = ", ".join(f"{up}img/{name}-{w}.webp {w}w" for w in widths)
    return (f'<img src="{up}img/{name}-{widths[-1]}.webp" srcset="{srcset}" sizes="{size}" '
            f'width="{widths[0]}" height="{HEIGHT[name]}" alt="{html.escape(alt)}"'
            + (f' class="{cls}"' if cls else "") + ("" if first else ' loading="lazy"') + ">")


HEIGHT = {"panel": 1350, "shapers": 675, "modulation": 675, "ipad": 1103}

# ---------------------------------------------------------------- the pages

# The demo song: (second, part, presets heard first in it), the length in seconds
DEMO_LENGTH = 221
DEMO_PRESETS = [
    (0, "Shoreline, Phaser Strings, Whistling Alley, Far Thunder"),
    (24.8, "Sequence Pick, Long Boom, Sodium Lanes, Six Stage Strings"),
    (57.9, "Velvet Lever, Night Field Pluck, Copper Soloist"),
    (91.0, "Cloud Choir, Velvet Lever, Thread of Silver"),
    (107.6, "Aether Hand, Lights On The River, Frozen Goblet, Countdown Riser"),
    (124.1, "Velvet Lever, Sixteenth Cathedral, Thread of Silver, Copper Soloist"),
    (157.2, "Velvet Lever, Cloud Choir, Aether Hand"),
    (173.8, "Velvet Lever, Sixteenth Cathedral, Night Field Pluck"),
    (190.3, "Sequence Pick, Phaser Strings, Whistling Alley, Shoreline"),
]
DEMO = {
    "en": {
        "title": "Hear it",
        "text": "“Ebb and Orbit”, three and a half minutes. The lead, the sequences, the drums and even the sea come from Karkinos K8 and its factory presets. The lines follow the sound, low notes on the left.",
        "play": "Play the demo song", "pause": "Pause the demo song", "seek": "Position in the song", "with": "Presets:",
        "parts": ["The shore", "The sequencer opens", "The theme", "The second theme", "Weightless", "The theme, a tone higher",
                  "The second theme returns", "The theme, a last time", "The machines run down"],
    },
    "de": {
        "title": "So klingt Karkinos K8",
        "text": "„Ebb and Orbit“, gut dreieinhalb Minuten. Die Solostimme, die Sequenzen, das Schlagzeug und sogar das Meer kommen aus Karkinos K8 und seinen Werkspresets. Die Linien folgen dem Klang, tiefe Töne stehen links.",
        "play": "Demo-Song abspielen", "pause": "Demo-Song anhalten", "seek": "Stelle im Song", "with": "Presets:",
        "parts": ["Am Ufer", "Der Sequencer öffnet sich", "Das Thema", "Das zweite Thema", "Schwerelos", "Das Thema, einen Ton höher",
                  "Das zweite Thema kehrt zurück", "Das Thema, ein letztes Mal", "Die Maschinen laufen aus"],
    },
}


def demo(lang):
    t, up = DEMO[lang], "" if lang == "en" else "../"
    parts = [[at, name, presets] for (at, presets), name in zip(DEMO_PRESETS, t["parts"], strict=True)]
    return f'''<section class="hear"><div class="wrap"><div class="say"><h2>{t["title"]}</h2><p>{t["text"]}</p></div>
<div class="demo" data-sound="{up}audio/ebb-and-orbit.bin" data-length="{DEMO_LENGTH}" data-parts="{html.escape(json.dumps(parts, ensure_ascii=False))}">
<canvas class="field" aria-hidden="true"></canvas>
<div class="strip"><canvas aria-hidden="true"></canvas><input type="range" min="0" max="{DEMO_LENGTH}" step="1" value="0" aria-label="{t["seek"]}"></div>
<div class="desk"><button type="button" aria-label="{t["play"]}" data-play="{t["play"]}" data-pause="{t["pause"]}"><svg viewBox="0 0 24 24" width="26" height="26" aria-hidden="true"><path class="go" d="M7 4v16l13-8z"/><path class="halt" d="M6 4h4v16H6zM14 4h4v16h-4z"/></svg></button>
<p><strong class="now"></strong><span>{t["with"]} <span class="names" translate="no"></span></span></p><span class="clock"></span></div>
<audio src="{up}audio/ebb-and-orbit.mp3" preload="none" controls></audio>
</div></div></section>'''


NAV = {
    "en": [("index", "The synth"), ("support", "Support"), ("privacy", "Privacy"), ("legal", "Legal notice")],
    "de": [("index", "Der Synth"), ("support", "Hilfe"), ("privacy", "Datenschutz"), ("legal", "Impressum")],
}

HOME = {
    "en": {
        "title": "Karkinos K8: wavetable synthesizer for iPad and Mac",
        "about": "A wavetable synthesizer with three oscillators, two filters and a modulation matrix. App and AUv3 instrument for iPad and Mac.",
        "lead": "A wavetable synthesizer for iPad and Mac. Three oscillators, two filters, and a matrix in which almost everything can move everything else.",
        "soon": "In preparation for the App Store",
        "buy": "View in the App Store",
        "panel": "The panel of Karkinos K8: three oscillators with their knobs, the waves of two of them on a display, the strip of modulation sources and the keyboard",
        "features": [
            ("Waves you can bend",
             "Fifty wavetables, all computed from formulas, morph from wave to wave. Four Shapers bend them further: FM, sync, pulse width, stacks of five, or a line you draw yourself. The display shows the result.",
             "shapers", (1800, 900), "The Shapers: the first one reads the wave along a drawn line, and the display beside it shows the new wave"),
            ("Drag it onto a knob",
             "Take an envelope, an LFO, a macro or the pressure of your finger and drop it on the knob it should move. A small panel sets how far. Violet rings show how far each knob will travel, and a dot shows where it is now.",
             "modulation", (1800, 900), "Four sources move the cutoff of Filter 1; the panel beside the knob sets how far each of them goes"),
        ],
        "ipad": ("300 presets, made to be played",
                 ["Every preset has at least three macros named after what they do, and answers to the mod wheel. Search by name, category or tag, and mark your favourites.",
                  "On the iPad everything is sized for fingers. In a host the synth runs as an AUv3 instrument and shares your own presets with the app."],
                 "The preset browser on the iPad with categories, a search field and the list of the 300 presets"),
        "facts_title": "What is in it",
        "facts": [
            ("Oscillators", "Three with 71 waves, up to eight copies each; 1 and 2 also play 50 wavetables and your own WAV files"),
            ("Shapers", "Four, in eight modes, two in a row on oscillators 1 and 2"),
            ("Filters", "Two: one with 16 types from ladder to vowel, one that morphs from low-pass to high-pass"),
            ("Modulation", "Five envelopes, five LFOs (steps, drawn by hand, up to audio rate), 32 slots, eight macros"),
            ("Effects", "Delay, reverb and four free slots, in any order"),
            ("Playing", "Up to 32 voices, MPE, polyphonic aftertouch, arpeggiator, unison"),
            ("Tuning", "17 scales besides standard 12-tone equal temperament, and your own Scala files"),
            ("Working", "Undo and redo, A and B to compare, a manual inside, names for VoiceOver"),
            ("Systems", "iPad with iPadOS 15 or later, Mac with macOS 12 or later; app and AUv3"),
        ],
    },
    "de": {
        "title": "Karkinos K8: Wavetable-Synthesizer für iPad und Mac",
        "about": "Ein Wavetable-Synthesizer mit drei Oszillatoren, zwei Filtern und einer Modulationsmatrix. App und AUv3-Instrument für iPad und Mac.",
        "lead": "Ein Wavetable-Synthesizer für iPad und Mac. Drei Oszillatoren, zwei Filter und eine Matrix, in der sich fast alles mit allem bewegen lässt.",
        "soon": "In Vorbereitung für den App Store",
        "buy": "Im App Store ansehen",
        "panel": "Das Bedienfeld von Karkinos K8: drei Oszillatoren mit ihren Reglern, die Wellen von zweien auf einem Display, die Leiste der Modulationsquellen und die Tastatur",
        "features": [
            ("Wellen, die sich biegen lassen",
             "Fünfzig Wavetables, alle aus Formeln berechnet, gehen fließend von Welle zu Welle über. Vier Shaper verformen sie weiter: FM, Sync, Pulsbreite, Fünferstapel oder eine Linie, die du selbst zeichnest. Das Display zeigt das Ergebnis.",
             "shapers", (1800, 900), "Die Shaper: Der erste liest die Welle entlang einer gezeichneten Linie, das Display daneben zeigt die neue Welle"),
            ("Einfach auf den Regler ziehen",
             "Zieh eine Hüllkurve, einen LFO, ein Makro oder den Druck deines Fingers auf den Regler, der sich bewegen soll. Ein kleines Feld stellt ein, wie weit. Violette Ringe zeigen den Weg jedes Reglers, ein Punkt zeigt, wo er gerade steht.",
             "modulation", (1800, 900), "Vier Quellen bewegen den Cutoff von Filter 1; das Feld neben dem Regler stellt ein, wie weit jede von ihnen geht"),
        ],
        "ipad": ("300 Presets, zum Spielen gemacht",
                 ["Jedes Preset hat mindestens drei Makros, die nach ihrer Wirkung benannt sind, und reagiert auf das Modulationsrad. Du suchst nach Name, Kategorie oder Stichwort und markierst deine Favoriten.",
                  "Auf dem iPad ist alles für Finger bemessen. In einem Host läuft der Synth als AUv3-Instrument und teilt sich deine eigenen Presets mit der App."],
                 "Der Preset-Browser auf dem iPad mit Kategorien, Suchfeld und der Liste der 300 Presets"),
        "facts_title": "Was drinsteckt",
        "facts": [
            ("Oszillatoren", "Drei mit 71 Wellen und je bis zu acht Kopien; 1 und 2 spielen auch 50 Wavetables und deine eigenen WAV-Dateien"),
            ("Shaper", "Vier, in acht Betriebsarten, je zwei hintereinander auf Oszillator 1 und 2"),
            ("Filter", "Zwei: eines mit 16 Typen von Ladder bis Vokal, eines mit stufenlosem Übergang von Tiefpass zu Hochpass"),
            ("Modulation", "Fünf Hüllkurven, fünf LFOs (mit Stufen, von Hand gezeichnet, bis in den Hörbereich), 32 Plätze, acht Makros"),
            ("Effekte", "Delay, Hall und vier freie Plätze, in beliebiger Reihenfolge"),
            ("Spielen", "Bis zu 32 Stimmen, MPE, polyphoner Aftertouch, Arpeggiator, Unisono"),
            ("Stimmungen", "17 Skalen neben der üblichen zwölfstufig gleichstufigen Stimmung, dazu eigene Scala-Dateien"),
            ("Arbeiten", "Rückgängig und Wiederholen, A und B zum Vergleichen, eingebautes Handbuch (Englisch), Namen für VoiceOver"),
            ("Systeme", "iPad ab iPadOS 15, Mac ab macOS 12; App und AUv3"),
        ],
    },
}


def home(lang):
    t = HOME[lang]
    up = "" if lang == "en" else "../"
    url = SITE.get("app_store_url", "").strip()
    state = f'<a class="state" href="{html.escape(url)}">{t["buy"]}</a>' if url else f'<p class="state">{t["soon"]}</p>'
    features = "\n".join(
        f'<section class="feature"><div class="wrap"><div class="say"><h2>{h}</h2><p>{p}</p></div>\n'
        f'<div class="wide" tabindex="0" role="group" aria-label="{h}">{image(img, w, "(max-width:620px) 760px, min(90vw, 1200px)", alt, lang, "panel")}</div></div></section>'
        for h, p, img, w, alt in t["features"])
    h, paragraphs, alt = t["ipad"]
    facts = "\n".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in t["facts"])
    return t["title"], t["about"], f'''<div class="hero"><div class="wrap intro">
<div><h1>Karkinos K8</h1><p>{t["lead"]}</p>{state}</div>
<img class="crab" src="{up}img/crab.svg" width="900" height="900" alt="">
</div><div class="wrap">{image("panel", (2400, 1200), "min(90vw, 1200px)", t["panel"], lang, "panel", True)}</div></div>
{demo(lang)}
{features}
<section class="plate"><div class="wrap ipad"><div><h2>{h}</h2>{"".join(f"<p>{p}</p>" for p in paragraphs)}</div>
{image("ipad", (1600, 800), "(max-width:820px) 90vw, 740px", alt, lang)}</div></section>
<section><div class="wrap"><h2>{t["facts_title"]}</h2><dl class="facts">
{facts}
</dl></div></section>'''


def support(lang):
    if lang == "en":
        return "Support for Karkinos K8", "Help with Karkinos K8, and how to reach us.", f'''<h1>Support</h1>
<p>Is something not working, or is something missing? Write to us.</p>
{contact(lang)}
<p>It helps to know your device and its system version, the version of Karkinos K8 (click or tap the name on the panel to see it), and the host if you use the synth as a plug-in. Your own presets can be attached as files.</p>
<h2>First help</h2>
<h3>No sound</h3><p>Look at Volume, at Level of the Amp and at the Mixer. A closed filter (Cutoff at 0) is silent too. The Init button loads a sound that always plays.</p>
<h3>Crackling</h3><p>The device cannot keep up. Set Quality to Normal, lower the Polyphony, use copies inside the oscillators instead of voices in unison, or choose a larger buffer: in the host, in the Mac app under Options, or in the iPad app under Audio.</p>
<h3>It sounds out of tune</h3><p>Look at Tuning on the page Voice / FX: a scale may belong to the preset.</p>
<h3>A knob moves by itself</h3><p>The host automates it, or the matrix moves it. In the second case it has a violet ring.</p>
<h3>My host does not list the plug-in</h3><p>Open the app once and start the host again. The host has to support AUv3 instruments.</p>
<h3>Where are my presets?</h3><p>On the Mac in the folder Karkinos K8/Presets inside your Music folder; the User Folder button in the browser opens it. On the iPad, keep a finger on a preset to export, rename or delete it; the Import button there takes in a preset file.</p>
<h2>The manual</h2>
<p>The whole manual is in the synth: press the Manual button under the name. It works without the internet.</p>'''
    return "Hilfe zu Karkinos K8", "Hilfe zu Karkinos K8 und der Kontakt zu uns.", f'''<h1>Hilfe</h1>
<p>Etwas funktioniert nicht, oder dir fehlt etwas? Schreib uns.</p>
{contact(lang)}
<p>Hilfreich sind dein Gerät und seine Systemversion, die Version von Karkinos K8 (ein Klick oder Tipp auf den Namen auf dem Bedienfeld zeigt sie) und der Host, falls du den Synth als Plug-in benutzt. Eigene Presets kannst du als Datei anhängen.</p>
<h2>Erste Hilfe</h2>
<h3>Kein Ton</h3><p>Prüfe Volume, den Level des Amp und den Mixer. Auch ein geschlossenes Filter (Cutoff auf 0) ist stumm. Die Taste Init lädt einen Klang, der immer zu hören ist.</p>
<h3>Es knackt</h3><p>Das Gerät kommt nicht nach. Stell Quality auf Normal, verringere die Polyphony, nimm Kopien in den Oszillatoren statt Unisono-Stimmen oder wähle einen größeren Puffer: im Host, in der Mac-App unter Options oder in der iPad-App unter Audio.</p>
<h3>Es klingt verstimmt</h3><p>Sieh auf der Seite Voice / FX bei Tuning nach: Zum Preset kann eine Skala gehören.</p>
<h3>Ein Regler bewegt sich von selbst</h3><p>Der Host automatisiert ihn, oder die Matrix bewegt ihn. Im zweiten Fall hat er einen violetten Ring.</p>
<h3>Mein Host zeigt das Plug-in nicht</h3><p>Öffne die App einmal und starte den Host neu. Der Host muss AUv3-Instrumente unterstützen.</p>
<h3>Wo liegen meine Presets?</h3><p>Auf dem Mac im Ordner Karkinos K8/Presets in deinem Musikordner; die Taste User Folder im Browser öffnet ihn. Auf dem iPad hältst du den Finger auf ein Preset, um es zu exportieren, umzubenennen oder zu löschen. Die Taste Import nimmt dort eine Preset-Datei auf.</p>
<h2>Das Handbuch</h2>
<p>Das ganze Handbuch steckt im Synth: die Taste Manual unter dem Namen. Es ist auf Englisch und braucht kein Internet.</p>'''


GITHUB = "https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement"


def privacy(lang):
    if lang == "en":
        return "Privacy policy of Karkinos K8", "Karkinos K8 collects no data. What the app keeps on your device, and what happens when you visit this website.", f'''<h1>Privacy</h1>
<p><strong>Karkinos K8 collects nothing about you and sends nothing.</strong> This page says what the app keeps on your device, and what happens when you visit this website or write to us.</p>
<p class="note">As of {UPDATED[lang]}</p>
<h2>The app and the plug-in</h2>
<p>There is no account, no advertising, no tracking of what you do, and no third-party code that tracks you. Karkinos K8 works without the internet.</p>
<h3>What it keeps, on your device only</h3><p>The presets you save, with the author’s name you gave them; the last author’s name, to suggest it the next time; your favourites; the wavetables and scales you loaded, inside the presets and songs that use them; in the app also the sound you played last and the audio and MIDI settings. A host keeps your sound in its songs.</p>
<h3>What it reads</h3><p>The files you choose or drop on it, and its own preset folder. Bluetooth and MIDI only bring the notes and controllers you play.</p>
<h3>Deleting it</h3><p>Delete a preset, on the iPad in the browser, on the Mac in its folder, and its file is gone. On the iPad, deleting the app removes everything it stored itself; songs in hosts, exported files and backups stay. On the Mac the folder Karkinos K8 in your Music folder and the settings of the app in your Library stay until you delete them.</p>
<h3>What Apple may do</h3><p>Apple runs the App Store and handles the purchase; Apple’s own privacy policy applies there. If you have allowed your device to share analytics with app developers, Apple may pass on crash reports; they do not name you. A backup of your device holds your presets like any other file.</p>
<h2>This website</h2>
<p>This website sets no cookies, counts no visitors and loads nothing from other sites. Its fonts, its pictures and the demo song are stored with its pages.</p>
<p>It is hosted by GitHub Pages, a service of GitHub (GitHub, Inc., USA, or GitHub B.V., Netherlands). To deliver a page, GitHub’s servers receive your IP address, the page you asked for and what your browser sends with every request, and GitHub logs IP addresses for security. This data may be processed in the USA; GitHub takes part in the EU-U.S. Data Privacy Framework and also uses the EU’s standard contractual clauses. The legal basis is our legitimate interest in a website that works and is safe (Art. 6(1)(f) GDPR). More in <a href="{GITHUB}">GitHub’s privacy statement</a>.</p>
<h2>When you write to us</h2>
<p>We use your address and what you write only to answer you, and delete both when the matter is settled, unless the law requires us to keep them longer. The legal basis is Art. 6(1)(b) GDPR for questions about your purchase, otherwise Art. 6(1)(f) GDPR.</p>
<h2>Your rights</h2>
<p>Under the GDPR you may ask what we hold about you, have it corrected, deleted or handed over to you, and have its processing restricted. You may object to processing that rests on a legitimate interest, and you may complain to a data protection authority.</p>
<h2>Who is responsible</h2>
{address(lang)}
{contact(lang)}'''
    return "Datenschutzerklärung zu Karkinos K8", "Karkinos K8 sammelt keine Daten. Was die App auf deinem Gerät speichert und was beim Besuch dieser Website geschieht.", f'''<h1>Datenschutz</h1>
<p><strong>Karkinos K8 sammelt nichts über dich und sendet nichts.</strong> Hier steht, was die App auf deinem Gerät speichert und was geschieht, wenn du diese Website besuchst oder uns schreibst.</p>
<p class="note">Stand: {UPDATED[lang]}</p>
<h2>Die App und das Plug-in</h2>
<p>Es gibt kein Konto, keine Werbung, keine Auswertung deines Verhaltens und keinen fremden Code, der das täte. Karkinos K8 funktioniert ohne Internet.</p>
<h3>Was gespeichert wird, nur auf deinem Gerät</h3><p>Die Presets, die du sicherst, mit dem Autorennamen, den du ihnen gibst; den letzten Autorennamen als Vorschlag für das nächste Mal; deine Favoriten; geladene Wavetables und Skalen, und zwar in den Presets und Songs, die sie benutzen; in der App außerdem der zuletzt gespielte Klang und die Audio- und MIDI-Einstellungen. Ein Host speichert deinen Klang in seinen Songs.</p>
<h3>Was gelesen wird</h3><p>Die Dateien, die du auswählst oder auf das Bedienfeld ziehst, und der eigene Preset-Ordner. Über Bluetooth und MIDI kommen nur die Noten und Controller, die du spielst.</p>
<h3>Löschen</h3><p>Löschst du ein Preset, auf dem iPad im Browser, auf dem Mac in seinem Ordner, ist seine Datei weg. Auf dem iPad verschwindet mit der App alles, was sie selbst gespeichert hat; Songs in Hosts, exportierte Dateien und Backups bleiben. Auf dem Mac bleiben der Ordner Karkinos K8 in deinem Musikordner und die Einstellungen der App in deiner Library, bis du sie löschst.</p>
<h3>Was Apple tun kann</h3><p>Apple betreibt den App Store und wickelt den Kauf ab; dort gilt die Datenschutzerklärung von Apple. Hast du deinem Gerät erlaubt, Analysen mit Entwicklern zu teilen, kann Apple Absturzberichte weitergeben; sie nennen deinen Namen nicht. Ein Backup deines Geräts enthält deine Presets wie jede andere Datei.</p>
<h2>Diese Website</h2>
<p>Diese Website setzt keine Cookies, zählt keine Besuche und lädt nichts von anderen Seiten nach. Schriften, Bilder und der Demo-Song liegen direkt bei den Seiten.</p>
<p>Sie wird bei GitHub Pages gehostet, einem Dienst von GitHub (GitHub, Inc., USA, oder GitHub B.V., Niederlande). Um eine Seite auszuliefern, erhalten die Server von GitHub deine IP-Adresse, die aufgerufene Seite und das, was dein Browser bei jeder Anfrage mitsendet; IP-Adressen protokolliert GitHub zur Sicherheit. Dabei können Daten in den USA verarbeitet werden; GitHub nimmt am EU-U.S. Data Privacy Framework teil und verwendet außerdem die Standardvertragsklauseln der EU. Rechtsgrundlage ist unser berechtigtes Interesse an einer funktionierenden und sicheren Website (Art. 6 Abs. 1 lit. f DSGVO). Mehr steht in der <a href="{GITHUB}">Datenschutzerklärung von GitHub</a> (Englisch).</p>
<h2>Wenn du uns schreibst</h2>
<p>Wir verwenden deine Adresse und deine Nachricht nur, um dir zu antworten, und löschen beides, wenn die Sache erledigt ist, sofern wir es nicht gesetzlich länger aufbewahren müssen. Rechtsgrundlage ist bei Fragen zu deinem Kauf Art. 6 Abs. 1 lit. b DSGVO, sonst Art. 6 Abs. 1 lit. f DSGVO.</p>
<h2>Deine Rechte</h2>
<p>Nach der DSGVO kannst du Auskunft über deine Daten verlangen, sie berichtigen, löschen oder dir übertragen lassen und ihre Verarbeitung einschränken lassen. Einer Verarbeitung, die auf einem berechtigten Interesse beruht, kannst du widersprechen. Außerdem kannst du dich bei einer Datenschutzaufsichtsbehörde beschweren.</p>
<h2>Verantwortlich</h2>
{address(lang)}
{contact(lang)}'''


def legal(lang):
    vat = SITE.get("vat_id", "").strip()
    if lang == "en":
        return "Legal notice", "Who is behind Karkinos K8 and this website.", f'''<h1>Legal notice</h1>
<p>Information under § 5 of the German Digital Services Act (DDG)</p>
{address(lang)}
<h2>Contact</h2>
{contact(lang)}
{f"<h2>VAT</h2><p>VAT identification number: {html.escape(vat)}</p>" if vat else ""}
<h2>Trademarks and fonts</h2>
<p>Apple, App Store, iPad, iPadOS, Mac, macOS and VoiceOver are trademarks of Apple Inc. The font of this website is Inter, under the <a href="fonts/OFL-Inter.txt">SIL Open Font License 1.1</a>.</p>'''
    return "Impressum", "Wer hinter Karkinos K8 und dieser Website steht.", f'''<h1>Impressum</h1>
<p>Angaben gemäß § 5 DDG</p>
{address(lang)}
<h2>Kontakt</h2>
{contact(lang)}
{f"<h2>Umsatzsteuer</h2><p>Umsatzsteuer-Identifikationsnummer: {html.escape(vat)}</p>" if vat else ""}
<h2>Marken und Schriften</h2>
<p>Apple, App Store, iPad, iPadOS, Mac, macOS und VoiceOver sind Marken der Apple Inc. Die Schrift dieser Website ist Inter unter der <a href="../fonts/OFL-Inter.txt">SIL Open Font License 1.1</a> (Englisch).</p>'''


# ---------------------------------------------------------------- the frame

def page(lang, name, make):
    title, about, body = make(lang)
    if name != "index":
        body = f'<div class="wrap"><div class="text">{body}</div></div>'
    up = "" if lang == "en" else "../"
    file = "./" if name == "index" else f"{name}.html"
    other = "de" if lang == "en" else "en"
    there = ("de/" if lang == "en" else "../") + ("" if name == "index" else file)
    here = lambda n: ' aria-current="page"' if n == name else ""
    links = [f'<a href="{"./" if n == "index" else n + ".html"}"{here(n)}>{label}</a>' for n, label in NAV[lang]]
    switch = f'<a href="{there}" lang="{other}" hreflang="{other}">{"Deutsch" if lang == "en" else "English"}</a>'
    base = html.escape(SITE.get("base_url", "").rstrip("/"))
    head = ""
    if base:
        tail = "" if name == "index" else file
        head = (f'<link rel="canonical" href="{base}/{"" if lang == "en" else "de/"}{tail}">\n'
                f'<link rel="alternate" hreflang="en" href="{base}/{tail}">\n<link rel="alternate" hreflang="de" href="{base}/de/{tail}">\n'
                f'<meta property="og:image" content="{base}/img/share.jpg">\n')
    if MISSING:
        head += '<meta name="robots" content="noindex">\n'
    script = f'<script src="{up}demo.js"></script>\n' if name == "index" else ""
    who = html.escape(SITE.get("name", "").strip()) or "Karkinos K8"
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{about}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{about}">
<meta name="theme-color" content="#1c2128">
{head}<link rel="icon" href="{up}img/icon-180.png">
<link rel="apple-touch-icon" href="{up}img/icon-180.png">
<link rel="stylesheet" href="{up}style.css">
</head>
<body>
<a class="skip" href="#main">{"Skip to content" if lang == "en" else "Zum Inhalt"}</a>
<header class="top"><nav class="wrap" aria-label="{"Pages" if lang == "en" else "Seiten"}">
<a class="brand" href="./"><img src="{up}img/crab.svg" width="34" height="34" alt="">Karkinos K8</a>
{links[1]}
{switch}
</nav></header>
<main id="main">
{body}
</main>
<footer><nav class="wrap" aria-label="{"More pages" if lang == "en" else "Weitere Seiten"}"><span>© 2026 {who}</span>
{chr(10).join(links[1:])}
</nav></footer>
{script}</body>
</html>
'''


for lang in ("en", "de"):
    for name, make in (("index", home), ("support", support), ("privacy", privacy), ("legal", legal)):
        target = OUT / ("" if lang == "en" else "de") / f"{name}.html"
        target.write_text(page(lang, name, make), encoding="utf-8")
print("8 pages in", OUT)
if not SITE.get("base_url"):
    print("base_url is empty: no canonical address, no language links, no share picture")
if MISSING:
    print("still missing in site.json:", ", ".join(MISSING))
    if "--check" in sys.argv:
        sys.exit(1)
