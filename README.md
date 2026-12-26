# Professor Schlau

Ein leichtgewichtiger, deutschsprachiger KI-Assistent für lokale Ollama-Modelle mit bewusst verwaltetem Langzeitgedächtnis.

## Schnellstart (Windows, macOS, Linux)
1. Python 3.10+ installieren: https://python.org/downloads/
2. Ollama installieren und starten: https://ollama.com/download
3. Ein Modell in Ollama installieren, sofern noch keines vorhanden ist, z.B. `ollama pull qwen2.5:3b`. Je nach verfügbarer Hardware kann das Modell mehrere GB belegen.
4. Unter Windows `start-windows.bat` doppelklicken oder im Projektordner `python app.py` ausführen (macOS/Linux: `python3 app.py`).
5. Im automatisch geöffneten Browser dein bereits installiertes Modell auswählen und chatten.

Keine Python-Zusatzpakete erforderlich. Ollama muss auf 127.0.0.1:11434 erreichbar sein.

## Funktionen
- Modellauswahl aus bereits installierten Ollama-Modellen
- Chatverlauf innerhalb der laufenden Browserseite
- Explizites, dauerhaftes Speichern und Entfernen von Notizen in SQLite; Notizen werden ausgewählten Chats als Kontext mitgegeben.
- Manuelle externe Websuche, deren Ergebnisse du selbst in den Chat kopieren kannst.
- Deutsche Oberfläche, keine API-Schlüssel für den lokalen Betrieb.

## Datenschutz und Grenzen
Der Webserver lauscht ausschließlich auf 127.0.0.1, benutzt einen zufälligen Port und einen pro Start erzeugten Anfrage-Token. Notizen liegen in `~/.professor-schlau/memory.sqlite3` ohne integrierte Verschlüsselung. Der Chatverlauf selbst wird nicht dauerhaft gespeichert. Die Anwendung trainiert das Modell nicht; das Gedächtnis ist Kontext. Die Websuche sendet nur den eingegebenen Suchbegriff an DuckDuckGo, wenn du aktiv auf Suchen klickst. Automatische Internetrecherche, Bildgenerierung und Dokumentimport sind noch nicht implementiert.

Für ausschließlich lokalen Betrieb nur lokale Modellgewichte verwenden; Ollama-Cloudmodelle bzw. Cloud-Aliasse nicht verwenden. Die App blockiert übliche Cloud-Modellnamensendungen, kann aber die tatsächliche Ausführungsumgebung eines kundenspezifischen Modells nicht garantieren. KI-Antworten können Fehler enthalten.

## Entwicklung
`python -m unittest -v` startet die Tests mit einem simulierten Ollama-Endpunkt.
Mögliche nächste Schritte: Quellenimport auf ausdrücklichen Wunsch, exportierbare Notizen, bessere Kontextauswahl, Streaming, plattformübergreifende Tests.

## Mitmachen
Fehlerberichte und Verbesserungsvorschläge sind willkommen. Bitte keine persönlichen Daten oder Zugangsdaten veröffentlichen. Das Projekt ist ein früher Prototyp; es gibt noch keine nachgewiesene öffentliche Nutzerbasis.

Lizenz: MIT (siehe LICENSE). Modelle unterliegen ihren eigenen Lizenzen.
