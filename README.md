# AI Support Agent

Ein professionelles Portfolio-Projekt für einen nachvollziehbaren IT-Support-Agenten. Er beantwortet Fragen anhand einer lokalen Wissensdatenbank, zeigt verwendete Quellen und wählt passende Tools für Status- und Incident-Fragen aus.

> Alle Services, Incidents und Dokumente in diesem Repository sind lokale Demo-Daten. Es werden keine Unternehmensdaten oder Live-Systeme verwendet.

![Chat-Oberfläche](docs/screenshots/chat-ui.jpg)

![RAG-Quellen im Chat](docs/screenshots/rag-sources.jpg)

## Funktionen

- RAG-Pipeline mit lokalen Dokumenten, Chunks, Embeddings und semantischer Suche.
- Transparente Quellen mit Dateiname, Chunk-Nummer und Relevanz-Score.
- Agent-Router mit `knowledge_base_search`, `service_status`, `incident_lookup` und `system_information`.
- Optionale quellengebundene Antworten über die OpenAI Responses API.
- Streamlit-Chatoberfläche mit Verlauf, Upload, Quellen, Tools, Ladeanzeige und Fehlermeldungen.
- FastAPI, Swagger UI, automatisierte Tests, Evaluation und Docker Compose.

## Architektur

```mermaid
flowchart LR
    User["Nutzerin / Nutzer"] --> UI["Streamlit Chat UI"]
    UI --> API["FastAPI /api/v1/ask"]
    API --> Agent["SupportAgent + Tool Router"]
    Agent -->|"Anleitung"| KB["knowledge_base_search"]
    Agent -->|"Verfügbarkeit"| Status["service_status"]
    Agent -->|"Offene Störungen"| Incidents["incident_lookup"]
    KB --> Chroma["ChromaDB · lokale Vektorsuche"]
    Chroma --> Docs["Markdown · Text · PDF"]
    KB --> LLM["OpenAI Responses API (optional)"]
    Status --> Mock["Lokale Mock-JSON-Daten"]
    Incidents --> Mock
```

Eine ausführlichere Erklärung steht in [docs/architecture.md](docs/architecture.md).

## Schnellstart mit Docker

Voraussetzung: Docker Desktop läuft.

```bash
cd /Users/oussamaharb/Documents/ai-support-agent
cp .env.example .env
docker compose up --build
```

Danach öffnen:

| Anwendung | Adresse |
| --- | --- |
| Chat-Oberfläche | http://127.0.0.1:8501 |
| API-Status | http://127.0.0.1:8000/api/v1/health |
| Swagger UI für Entwicklung | http://127.0.0.1:8000/docs |

Beenden mit `Ctrl + C`. Im Hintergrund starten: `docker compose up --build -d`. Anhalten: `docker compose down`.

## Lokaler Start ohne Docker

```bash
cd /Users/oussamaharb/Documents/ai-support-agent
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

In einem zweiten Terminal:

```bash
cd /Users/oussamaharb/Documents/ai-support-agent
source .venv/bin/activate
streamlit run streamlit_app.py
```

## LLM und Sicherheit

Wissensdatenbank, Vector Database und Demo-Tools funktionieren lokal und kostenlos. Die optionale OpenAI-Integration ist standardmäßig deaktiviert und benötigt eigenes API-Guthaben. Ohne eine bewusste Aktivierung liefert der Agent sicher die besten Dokumentauszüge statt einer erfundenen Antwort.

Sensible Werte gehören ausschließlich in die lokale Datei `.env`. Sie ist über `.gitignore` geschützt und wird nie ins Repository übernommen. API-Schlüssel werden weder geloggt noch in Code, README, Tests oder Screenshots angezeigt.

## RAG in einfacher Sprache

1. Dokumente werden als Text eingelesen.
2. Der Text wird in Abschnitte von maximal 900 Zeichen mit 150 Zeichen Überlappung geteilt.
3. ChromaDB erzeugt lokal für jeden Abschnitt einen Zahlenvektor mit `ONNXMiniLM_L6_V2`.
4. Bei einer Frage ergänzt die Suche wenige häufige deutsche Support-Begriffe lokal um passende englische Suchbegriffe und sucht dann ähnliche Vektoren über Cosine Similarity.
5. Treffer unter dem Mindestscore von `0.35` werden verworfen.
6. Bis zu vier passende Abschnitte werden als Quellen angezeigt und können dem optionalen LLM als Kontext dienen.

## Beispielanfragen

| Frage | Erwartetes Tool |
| --- | --- |
| „Wie verbinde ich mich erneut mit dem VPN?“ | `knowledge_base_search` |
| „Ist der VPN-Service verfügbar?“ | `service_status` |
| „Welche offenen Incidents betreffen Email?“ | `incident_lookup` |
| „Welche Python-Version nutzt dieses System?“ | `system_information` |

## REST API

| Methode | Endpunkt | Zweck |
| --- | --- | --- |
| `GET` | `/api/v1/health` | Status des Backends |
| `POST` | `/api/v1/ask` | Frage an den Agenten |
| `POST` | `/api/v1/documents` | Dokument hochladen und indexieren |
| `POST` | `/api/v1/documents/reindex` | gespeicherte Dokumente neu indexieren |
| `GET` | `/api/v1/documents` | indexierte Dokumente auflisten |

```bash
curl -X POST http://127.0.0.1:8000/api/v1/ask \
  -H 'Content-Type: application/json' \
  -d '{"question":"Ist der VPN-Service verfügbar?"}'
```

## Tests und Evaluation

```bash
source .venv/bin/activate
pytest -q
python scripts/evaluate_retrieval.py
```

Die Tests decken Chunking, Tool-Auswahl, Demo-Tools, API-Validierung und Fallbacks ab. Die Evaluation enthält bekannte, unbekannte und ähnlich formulierte Fragen, mehrere Quellen sowie alle Agent-Tools. Sie misst Tool-Auswahl, Quellen, einfache Antwortmerkmale und Antwortzeit. Die Halluzinationsbewertung bei aktivem LLM bleibt bewusst ein manueller Review-Schritt. Details: [docs/evaluation.md](docs/evaluation.md).

## Technologien

- Python 3.13, FastAPI, Uvicorn und Pydantic
- Streamlit und HTTPX
- ChromaDB mit lokalen ONNX-Embeddings
- OpenAI Python SDK / Responses API (optional)
- Pytest
- Docker und Docker Compose

## Projektstruktur

```text
app/             Agent, API, Konfiguration, RAG und Tools
data/documents/  Demo-Wissensdatenbank
data/mock/       lokale Service- und Incident-Testdaten
data/vector_db/  lokale Laufzeitdaten, nicht in Git
docs/            Architektur, Evaluation und Screenshots
tests/           automatisierte Tests
```

## Bekannte Grenzen und nächste Schritte

- Tool-Auswahl folgt transparenten Schlüsselwortregeln. Später kann ein LLM-Router mit klaren Evaluationsgrenzen ergänzt werden.
- Service-Status und Incidents sind lokale JSON-Mock-Daten, keine Live-Integrationen.
- Das lokale Embedding-Modell eignet sich für eine Demo; große Wissensbestände brauchen einen größeren Evaluationssatz und abgestimmte Grenzwerte.
- Für Produktion fehlen bewusst Authentifizierung, Berechtigungen, Audit-Logging, Rate Limits und echte Datenquellen.

## Lizenz

Dieses Projekt ist ein Lern- und Portfolio-Projekt.
