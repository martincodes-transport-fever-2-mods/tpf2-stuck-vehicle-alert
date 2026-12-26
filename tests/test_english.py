"""Fails if code, comments or docs contain German. Game texts (strings.lua) are translations and exempt."""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORDS = (r"\b(der|das|und|nicht|ist|mit|für|fuer|wird|wenn|auf|ein|eine|einen|werden|sind|nur|auch|von|zum|zur|bei|noch|"
         r"alle|keine|kein|kann|oder|sich|dem|den|aus|nach|ohne|dann|sonst|hier|schon|wie|ueber|fehlt|FEHLER|Fehler|Modi|Ketten|Sprachen|Meldegrenze|Meldung|Umbau|Parkplatz|Parkplaetze|Parkhaus|Fuellstand|Durchschnitt|Bedarf|Industrien|hoechstens|nie|keiner|neu|zu|bei)\b")
SKIP = ("strings.lua", "make_strings.py", "test_english.py")


def german_lines():
    for name in subprocess.check_output(["git", "-C", str(ROOT), "ls-files"], text=True).split("\n"):
        if not re.search(r"\.(lua|con|py|sh|md|txt)$", name) or name.endswith(SKIP) or name.endswith("workshop_description.txt"):
            continue
        for number, line in enumerate((ROOT / name).read_text(encoding="utf-8").split("\n"), 1):
            comment = re.match(r"\s*(--|#(?!!)).*" + WORDS, line)
            if comment or len(re.findall(WORDS, line)) >= (1 if name.startswith("tests/") else 2) or re.search(r"(--|#)\s.*[äöüÄÖÜß]", line):
                yield f"{name}:{number}: {line.strip()}"


if __name__ == "__main__":
    found = list(german_lines())
    print("\n".join(found) if found else "ok")
    raise SystemExit(1 if found else 0)
