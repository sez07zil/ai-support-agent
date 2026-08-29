# Architekturübersicht

Der Agent ist absichtlich in kleine, verständliche Bausteine geteilt:

| Baustein | Aufgabe |
| --- | --- |
| Streamlit | Chatoberfläche, Dokument-Upload und transparente Anzeige von Quellen und Tools |
| FastAPI | Validiert Anfragen und stellt die REST-API bereit |
| `SupportAgent` | Wählt ein Tool aus und erstellt die Antwort |
| Tool Router | Ordnet Schlüsselwörter einer von vier Fähigkeiten zu |
| ChromaDB | Speichert lokale Textvektoren dauerhaft und sucht ähnliche Inhalte |
| OpenAIAnswerGenerator | Optionale, quellengebundene Textgenerierung |
| Mock Tools | Simulieren Service-Status und Incidents ohne Live-Systeme |

## Entscheidungslogik

Der Router ist im aktuellen Projekt regelbasiert. Dadurch lässt sich jede Entscheidung leicht testen:

1. Fragen mit „Incident“ oder „Störung“ nutzen `incident_lookup`.
2. Fragen nach Status, Verfügbarkeit oder Ausfall nutzen `service_status`.
3. Fragen zu Betriebssystem oder Python nutzen `system_information`.
4. Alle übrigen Fragen nutzen `knowledge_base_search`.

Die Knowledge-Base-Suche ergänzt eine Antwort nur mit gefundenen Dokument-Chunks. Falls keine passenden Chunks den Mindestscore erreichen, sagt der Agent transparent, dass keine lokale Information vorliegt.

Für häufige deutsche Support-Begriffe wie „Passwort“, „VPN“ und „Postfach“ ergänzt die lokale Suche passende englische Fachbegriffe. Das verbessert die Suche für einfache Tippfehler, weil das verwendete lokale Embedding-Modell vor allem mit englischen Supporttexten trainiert wurde. Die originale Frage bleibt dabei immer erhalten; es wird kein Übersetzungsdienst oder externes LLM aufgerufen.

## Datenschutz und Geheimnisse

- Die Vektordatenbank liegt lokal unter `data/vector_db` und ist von Git ausgeschlossen.
- `.env` ist von Git ausgeschlossen; nur die Vorlage `.env.example` wird versioniert.
- Mock-Daten sind öffentlich erfundene Demo-Inhalte.
- Externe OpenAI-Aufrufe sind optional und verwenden nur die zur Beantwortung benötigten gefundenen Chunks.
