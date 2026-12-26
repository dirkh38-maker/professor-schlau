# Professor Schlau

Ein leichtgewichtiger, deutschsprachiger KI-Assistent für **lokale Ollama-Modelle** mit bewusst verwaltetem Langzeitgedächtnis. Gedacht für Menschen, die einen persönlichen KI-Assistenten auf ihrem eigenen Rechner ausprobieren möchten, ohne eine Cloud-API für die lokale Chatfunktion zu benötigen.

**Status:** Früher Open-Source-Prototyp (v0.1.1). Eine breite öffentliche Nutzung ist noch nicht nachgewiesen. Fehlerberichte und echte Erfahrungsberichte sind willkommen.

## Schnellstart

### Voraussetzungen

- [Python 3.10 oder neuer](https://python.org/downloads/)
- [Ollama](https://ollama.com/download) installiert und gestartet
- Ein lokal installiertes Modell, z. B. `ollama pull qwen2.5:3b`. Modelle können mehrere GB benötigen; die passende Größe hängt vom verfügbaren Arbeitsspeicher ab.
- Die Dateien dieses Repositorys: **Code → Download ZIP**, anschließend entpacken; alternativ mit Git klonen.

### Windows

1. Starte Ollama.
2. Doppelklicke im entpackten Projektordner auf `start-windows.bat` oder führe `python app.py` aus.
3. Wähle im automatisch geöffneten Browser dein bereits installiertes Modell aus und schreibe deine erste Nachricht.

### macOS und Linux

Öffne ein Terminal im Projektordner und führe aus:

```bash
python3 app.py
```

Der Browser öffnet die lokale Oberfläche. Wenn das nicht automatisch klappt, kopiere die im Terminal ausgegebene Adresse. Beende die Anwendung mit **Strg+C** im Terminal.

Keine Python-Zusatzpakete erforderlich. Ollama muss unter `127.0.0.1:11434` erreichbar sein.

## Funktionen

- Modellauswahl aus bereits installierten Ollama-Modellen
- Chatverlauf innerhalb der laufenden Browserseite
- Explizites, dauerhaftes Speichern und Entfernen von Notizen in SQLite; Notizen werden ausgewählten Chats als Kontext mitgegeben.
- Export aller gespeicherten Notizen als versionierte JSON-Datei über **Notizen exportieren**. Die App verändert die Notizen dabei nicht. Ein Import über die Oberfläche ist noch nicht verfügbar.
- Manuelle externe Websuche, deren Ergebnisse du selbst in den Chat kopieren kannst.
- Deutsche Oberfläche, keine API-Schlüssel für den lokalen Betrieb.

## So nutzt du das Gedächtnis

1. Schreibe beispielsweise „Ich interessiere mich für Modellbau“ in das Notizfeld und klicke auf **Notiz speichern**.
2. Frage im Chat „Welche Hobbys habe ich?“.
3. Lass **Gespeicherte Notizen verwenden** aktiviert, wenn der Assistent die Notizen berücksichtigen soll.
4. Über **Notizen exportieren** kannst du eine lesbare Sicherung als JSON herunterladen. Entferne nicht mehr benötigte Notizen manuell.

Das Modell wird dadurch nicht trainiert; die Notizen sind zusätzlicher Kontext. Antworten können trotzdem unvollständig oder falsch sein.

## Häufige Probleme

| Problem | Was du prüfen kannst |
| --- | --- |
| Python wird nicht gefunden | Python installieren und unter Windows gegebenenfalls dem PATH hinzufügen. |
| Ollama antwortet nicht | Prüfen, ob Ollama läuft; `ollama list` zeigt installierte Modelle. |
| Kein Modell auswählbar | Ein lokales Modell installieren und auf Aktualisieren klicken. |
| Antwort dauert lange | Ein kleineres Modell ausprobieren; Geschwindigkeit hängt von Hardware und Modell ab. |
| Browser öffnet sich nicht | Die im Terminal angezeigte lokale URL manuell öffnen. |

## Datenschutz und Grenzen

Der Webserver lauscht ausschließlich auf 127.0.0.1, benutzt einen zufälligen Port und einen pro Start erzeugten Anfrage-Token. Notizen liegen in `~/.professor-schlau/memory.sqlite3` ohne integrierte Verschlüsselung. Auch JSON-Exporte sind unverschlüsselt; bewahre sie sicher auf. Der Chatverlauf selbst wird nicht dauerhaft gespeichert. Die Websuche sendet nur den eingegebenen Suchbegriff an DuckDuckGo, wenn du aktiv auf Suchen klickst. Automatische Internetrecherche, Bildgenerierung und Dokumentimport sind noch nicht implementiert.

Für ausschließlich lokalen Betrieb nur lokale Modellgewichte verwenden; Ollama-Cloudmodelle bzw. Cloud-Aliasse nicht verwenden. Die App blockiert übliche Cloud-Modellnamensendungen, kann aber die tatsächliche Ausführungsumgebung eines kundenspezifischen Modells nicht garantieren. KI-Antworten können Fehler enthalten.

## Entwicklung und Mitmachen

```bash
python -m unittest -v
```

Die Tests verwenden ein temporäres Gedächtnis und simulieren Antworten des Ollama-Endpunkts. Ein installiertes Modell ist für diese Unit-Tests nicht erforderlich.

Siehe [CONTRIBUTING.md](CONTRIBUTING.md) für Fehlerberichte und Beiträge und [CHANGELOG.md](CHANGELOG.md) für Versionsänderungen.

Geplante Verbesserungen: Notizimport mit Vorschau, bessere Kontextauswahl, Streaming, plattformübergreifende Tests.

Lizenz: MIT (siehe [LICENSE](LICENSE)). Modelle unterliegen ihren eigenen Lizenzen.
