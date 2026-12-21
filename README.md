# AVA-ARCH

Eine Python-Bibliothek zur **strukturellen** Analyse von Schriftzeichensequenzen:
Markov-Modelle, Entropie, LZ78, optionale neuronale Merkmalsextraktion und
Visualisierung. Das Projekt entschlüsselt keine Schriften und trifft keine
Aussagen über die Bedeutung historischer Zeichen. Mitgelieferte Beispiele
verwenden synthetische Daten.

## Installation und Beispiele

Python 3.10–3.12:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[test]'
python -m unittest discover -s tests -v
ava-arch analyze --text 'abab' --window-size 2
ava-arch analyze --script inscription.txt
python examples/analyze_ancient_script.py --output ./plots
```

TensorFlow ist eine große Abhängigkeit und wird für neuronale Funktionen erst
beim Aufruf benötigt. Das Beispiel trainiert mit `--neural` ein kleines
LSTM-Modell auf synthetischen Zufallsdaten und speichert mit `--output` vier
Grafiken. Trainingsergebnisse sind keine wissenschaftliche Evidenz. Für
Server ohne Bildschirm `MPLBACKEND=Agg` setzen.

```python
from ava_arch import MarkovChain, shannon_entropy

chain = MarkovChain(order=1).train("abacaba")
print(chain.analyze_transitions())
print(shannon_entropy("abacaba"))  # Bits
```

### CLI und API

Die CLI gibt JSON mit Frequenzen, Markov-Übergängen, Shannon-/Rényi-Entropie,
LZ78-Phrasenzahl und nicht überlappenden Entropiefenstern aus. Die Analyse
verarbeitet höchstens 10.000 Unicode-Codepoints pro Eingabe.

```bash
uvicorn ava_arch.api:app --host 127.0.0.1 --port 8000
curl -X POST http://127.0.0.1:8000/analyze \
  -H 'Content-Type: application/json' \
  -d '{"text":"abab","alpha":2,"window_size":2}'
```

Swagger/OpenAPI ist unter <http://127.0.0.1:8000/docs> verfügbar. `POST
/generate` erzeugt reproduzierbare synthetische Zeichenfolgen; `/ws/analyze`
liefert Analysen über WebSocket. `entropy_windows` liefert Daten zur
Visualisierung, aber keine interaktive Heatmap. `docker compose up --build`
startet den API-Container, lokal an `127.0.0.1:8000` gebunden.

Das lokale Dashboard <http://127.0.0.1:8000/dashboard> verwaltet
Informationskugeln per Seriennummer. Die Daten werden standardmäßig in
`~/.local/share/ava-arch/information-orbs.json` gespeichert und lassen sich über
`GET /orbs/export/json` als JSON-Protokoll exportieren. `AVA_ARCH_ORB_DATA`
kann einen anderen lokalen Pfad festlegen. Das Dashboard führt keine Shell-
oder Remote-Befehle aus und verbindet sich nicht automatisch mit GitHub oder
anderen Anwendungen.

Live-Updates werden ohne zusätzliche Abhängigkeit über SSE verteilt:
`GET /interconnect/events` sendet zuerst einen Snapshot und danach Ereignisse
`kugel-changed`. `POST /interconnect/update` akzeptiert `sn`, `newData` und
optional `linkTo`; die Daten werden zusammengeführt und lokal gespeichert.
Nur bereits vorhandene Kugeln können verknüpft werden. Zum lokalen Start auf
Port 8765:

```bash
uvicorn ava_arch.api:app --host 127.0.0.1 --port 8765
python -m unittest discover -s tests -p 'test_interfaces.py' -v
```

Das ist ein einzelner lokaler API-Prozess, kein dauerhafter Cloud-Dienst und
keine Verbindung zu GitHub, Snapchat, Siri oder anderen Anwendungen.

Weitere Informationen: [Dokumentation](docs/README.md),
[mathematische Grundlagen](docs/MATHEMATICAL_FOUNDATIONS.md),
[Anwendungsleitfaden](docs/USAGE_GUIDE.md). Lizenz: [MIT](LICENSE).

## Wissenschaftliche Grenzen und Sicherheit

Die Kennzahlen sind empirische Statistiken, keine Entropieraten oder
Entzifferungsergebnisse. `ava_arch.analysis` wertet Codepoints einschließlich
Leerzeichen und Satzzeichen direkt aus; `ScriptProcessor` bietet optionale
Unicode-Normalisierung und Zeichenextraktion. Datenaufbereitung muss bei
Vergleichen dokumentiert werden. LZ78 zählt Phrasen, einschließlich eines
unvollständigen Schlussfragments. Synthetische Sequenzen werden gleichverteilt
und unabhängig aus dem Alphabet gezogen und modellieren keine historische
Schrift.

Die Analyse-API hat derzeit keine Authentifizierung, TLS, Ratenbegrenzung oder
vorgeschaltete Begrenzung der JSON-Request-Body-Größe. Kugeldaten werden lokal
als JSON-Datei gespeichert; SSE-Abonnenten und Ereignisverläufe sind nur im
laufenden Prozess vorhanden. Den Service nicht ohne zusätzliche
Schutzmaßnahmen öffentlich betreiben.
