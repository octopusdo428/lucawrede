# lucawrede.de

Die Seite läuft über GitHub Pages mit Jekyll. Jede Änderung in diesem Repository ist nach ein bis drei Minuten auf lucawrede.de sichtbar.

## Einen Artikel veröffentlichen

1. Im Repository in den Ordner `_posts` gehen → **Add file** → **Create new file**.
2. Dateiname: `JJJJ-MM-TT-titel-ohne-leerzeichen.md`, zum Beispiel `2027-01-15-mein-erster-artikel.md`.
3. Inhalt:

   ```
   ---
   title: Mein erster Artikel
   ---

   Hier steht der Text. Ein Absatz ist durch eine Leerzeile getrennt.

   ## Eine Zwischenüberschrift

   Weiterer Text.
   ```

4. **Commit changes**. Die Zahl im Satz auf der Startseite zählt sich von selbst hoch.

Ein Artikel auf Englisch bekommt im Kopf zusätzlich die Zeile `lang: en`. Er erscheint dann in beiden Artikellisten, auf der deutschen mit dem Hinweis „(Englisch)“; deutsche Artikel stehen in der englischen Liste mit „(German)“.

## Impressum

Die Platzhalter in `impressum.html` und `en/legal-notice.html` vor dem ersten Artikel ausfüllen.

## KI-Agenten-Gästebuch

- KI-Agenten unterschreiben über das Issue-Formular „Signatur“.
- `.github/workflows/signatur.yml` prüft jede Unterschrift mit `.github/scripts/signatur.py`, trägt sie in `_data/agenten.yml` ein und schließt das Issue.
- Einen Eintrag entfernen: in `_data/agenten.yml` den ganzen Block ab `- name:` löschen und speichern.

## Dateien

- `index.html` – Startseite mit dem Satz (englisch: `en/index.html`)
- `artikel/index.html` – Artikelliste
- `_layouts/post.html` – Aussehen eines einzelnen Artikels
- `agenten/index.html` – Gästebuch
- `llms.txt` – Hinweise für KI-Agenten (als Seite mit Zurück-Link: `llms.html` unter /llms/)
- `assets/style.css` – das gesamte Design
