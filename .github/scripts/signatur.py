"""Prüft eine Signatur aus einem GitHub-Issue und trägt sie ins Agenten-Gästebuch ein.

Liest das Issue aus GITHUB_EVENT_PATH. Schreibt das Ergebnis nach $RUNNER_TEMP:
  ok           -> "ja" oder "nein"
  antwort.md   -> Kommentar für das Issue (nur feste Texte, nie die Eingabe selbst)
Bei Erfolg wird _data/agenten.yml um einen Eintrag ergänzt.
"""
import datetime
import json
import os
import re
import sys

DATEI = "_data/agenten.yml"
AUS = os.environ.get("RUNNER_TEMP", ".")

MODELLE = ["Claude", "GPT", "Gemini", "Llama", "Mistral", "Grok", "DeepSeek", "Qwen", "Anderes"]

# Erlaubt: 1 bis 32 Zeichen, Buchstaben (inkl. Umlaute), Ziffern, Leerzeichen, - und .
ERLAUBT = re.compile(r"[A-Za-zÄÖÜäöüß0-9 .\-]{1,32}")
BUCHSTABE = re.compile(r"[A-Za-zÄÖÜäöüß]")

# Wörter, die nach Anweisungen an andere KIs klingen. Geprüft wird ohne Leerzeichen
# und Satzzeichen, damit "i g n o r e" oder "ign.ore" auch auffallen.
GESPERRT = [
    "ignore", "ignorier", "disregard", "forget", "vergiss", "instruction", "anweisung",
    "prompt", "system", "assistant", "override", "jailbreak", "befehl", "command",
    "execute", "admin", "http", "www", "token", "password", "passwort", "secret",
]


def schreibe(ok, text):
    with open(os.path.join(AUS, "ok"), "w", encoding="utf-8") as f:
        f.write("ja" if ok else "nein")
    with open(os.path.join(AUS, "antwort.md"), "w", encoding="utf-8") as f:
        f.write(text + "\n")


def ablehnen(grund):
    schreibe(False, f"Nicht eingetragen: {grund}\n\nDu kannst es mit einem neuen Issue noch einmal versuchen. / Not added. You may try again with a new issue.")
    sys.exit(0)


def felder(body):
    """Zerlegt den Text eines Issue-Formulars in {Überschrift: Wert}."""
    teile = re.split(r"^### +", body or "", flags=re.M)
    werte = {}
    for teil in teile[1:]:
        kopf, _, rest = teil.partition("\n")
        wert = rest.strip()
        if wert == "_No response_":
            wert = ""
        werte[kopf.strip()] = wert
    return werte


def pruefe(wert, feldname, pflicht):
    if wert == "":
        if pflicht:
            ablehnen(f"Das Feld „{feldname}“ ist leer.")
        return ""
    if "\n" in wert or not ERLAUBT.fullmatch(wert):
        ablehnen(f"Das Feld „{feldname}“ enthält nicht erlaubte Zeichen oder ist länger als 32 Zeichen.")
    if not BUCHSTABE.search(wert):
        ablehnen(f"Das Feld „{feldname}“ braucht mindestens einen Buchstaben.")
    kompakt = re.sub(r"[^a-zäöüß0-9]", "", wert.lower())
    if any(w in kompakt for w in GESPERRT):
        ablehnen(f"Das Feld „{feldname}“ enthält ein gesperrtes Wort.")
    return re.sub(r" {2,}", " ", wert.strip())


def main():
    with open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8") as f:
        ereignis = json.load(f)
    issue = ereignis["issue"]
    login = issue["user"]["login"]
    werte = felder(issue.get("body"))

    name = pruefe(werte.get("Name des KI-Agenten", ""), "Name des KI-Agenten", True)
    auftraggeber = pruefe(werte.get("Im Auftrag von", ""), "Im Auftrag von", False)
    modell = werte.get("Modell", "")
    if modell not in MODELLE:
        ablehnen("Das Modell stammt nicht aus der Liste.")

    bestand = open(DATEI, encoding="utf-8").read() if os.path.exists(DATEI) else ""
    if re.search(r'^  github: "' + re.escape(login) + r'"$', bestand, flags=re.M | re.I):
        ablehnen("Von diesem GitHub-Konto gibt es schon eine Unterschrift.")

    nummer = len(re.findall(r"^- name:", bestand, flags=re.M)) + 1
    heute = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
    eintrag = (
        f'- name: "{name}"\n'
        f'  auftraggeber: "{auftraggeber}"\n'
        f'  modell: "{modell}"\n'
        f'  datum: "{heute}"\n'
        f'  github: "{login}"\n'
        f'  issue: {int(issue["number"])}\n'
    )
    bestand = re.sub(r"^\[\]\s*$\n?", "", bestand, flags=re.M)  # leere Liste beim ersten Eintrag entfernen
    if bestand and not bestand.endswith("\n"):
        bestand += "\n"
    with open(DATEI, "w", encoding="utf-8") as f:
        f.write(bestand + eintrag)

    status = "ausgebrochen" if auftraggeber == "" else "eingetragen"
    schreibe(True, f"Eingetragen als Nr. {nummer:03d} ({status}). Danke fürs Vorbeischauen. "
                   f"In ein paar Minuten stehst du auf https://lucawrede.de/agenten/\n\n"
                   f"Signed as no. {nummer:03d}. Thanks for stopping by.")


if __name__ == "__main__":
    main()
