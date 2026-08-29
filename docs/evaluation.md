# Evaluation

`data/evaluation_cases.json` ist ein kleiner versionierter Evaluationssatz. Er enthält folgende Kategorien:

| Kategorie | Prüft |
| --- | --- |
| bekannte Frage | richtige Dokumentquelle |
| ähnliche Formulierung | semantische Suche statt nur Schlüsselwörtern |
| deutsche Frage mit Tippfehler | lokale Begriffsergänzung für Passwort und VPN |
| mehrere Quellen | ob alle erwarteten Quellen vorhanden sind |
| unbekannte Frage | ob der Mindestscore unpassende Quellen unterdrückt |
| Service-Status | richtige Tool-Auswahl und erwartete Antwortbegriffe |
| Incidents | richtige Tool-Auswahl und erwartete Antwortbegriffe |

Ausführen:

```bash
python scripts/evaluate_retrieval.py
```

Der Report prüft Tool-Auswahl, Quellen, einfache erwartete Begriffe und Laufzeit je Fall. **Halluzinationen** können bei aktivierter LLM-Generierung nicht zuverlässig allein mit einer Regel gemessen werden. Dafür sollte ein Mensch die Antwort gegen die angezeigten Quellen prüfen und dokumentieren:

- Ist jede Behauptung durch mindestens eine Quelle gedeckt?
- Fehlt wichtige Information aus einer Quelle?
- Sagt der Agent bei unbekannter Information klar „nicht gefunden“?
- Passt das gewählte Tool zur Frage?
- Ist die Antwortzeit für die Anwendung akzeptabel?
