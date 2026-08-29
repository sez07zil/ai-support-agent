"""Professional Streamlit chat interface for the local AI Support Agent."""

import os
from typing import Any

import httpx
import streamlit as st


DEFAULT_API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")


def request_api(method: str, api_url: str, path: str, **kwargs: object) -> httpx.Response:
    """Send one request to the backend with a user-friendly timeout."""

    return httpx.request(method, f"{api_url.rstrip('/')}{path}", timeout=30, **kwargs)


def render_agent_response(result: dict[str, Any]) -> None:
    """Render an answer and all transparency information in one place."""

    st.markdown(result["answer"])
    if result.get("warning"):
        st.info(result["warning"])

    tools = result.get("tools_used", [])
    citations = result.get("citations", [])
    first, second, third = st.columns(3)
    first.metric("Antwortmodus", "LLM" if result.get("used_llm") else "Lokal")
    second.metric("Verwendete Tools", len(tools))
    third.metric("Quellen", len(citations))

    if tools:
        st.caption(f"Tools: {', '.join(tools)}")
    if citations:
        with st.expander("Verwendete Quellen", expanded=False):
            for citation in citations:
                st.markdown(
                    f"- **{citation['source']}** · Abschnitt "
                    f"{citation['chunk_index']} · Relevanz {citation['score']:.0%}"
                )


def render_history() -> None:
    """Display the message history stored for this browser session."""

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            if message["role"] == "user":
                st.markdown(message["content"])
            elif "error" in message:
                st.error(message["error"])
            else:
                render_agent_response(message["result"])


def index_uploaded_documents(api_url: str, uploaded_files: list[Any]) -> None:
    """Upload and index selected files while keeping errors visible."""

    for uploaded_file in uploaded_files:
        try:
            response = request_api(
                "POST",
                api_url,
                "/api/v1/documents",
                files={
                    "file": (
                        uploaded_file.name,
                        uploaded_file.getvalue(),
                        uploaded_file.type or "application/octet-stream",
                    )
                },
            )
            response.raise_for_status()
            result = response.json()
            st.success(f"{result['filename']}: {result['chunks_indexed']} Abschnitte indexiert")
        except httpx.HTTPError as error:
            st.error(f"{uploaded_file.name} konnte nicht indexiert werden: {error}")


st.set_page_config(page_title="AI Support Agent", page_icon="🛠️", layout="wide")
st.markdown(
    """
    <style>
      .block-container { max-width: 980px; padding-top: 2.5rem; }
      [data-testid="stMetricValue"] { font-size: 1.05rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.header("Verbindung")
    api_url = DEFAULT_API_URL
    try:
        health = request_api("GET", api_url, "/api/v1/health")
        health.raise_for_status()
        st.success("Backend ist online")
    except httpx.HTTPError:
        st.warning("Backend ist offline. Starte zuerst FastAPI oder Docker Compose.")

    st.divider()
    st.header("Wissensdatenbank")
    uploaded_files = st.file_uploader(
        "Support-Dokumente hinzufügen",
        type=["md", "pdf", "txt"],
        accept_multiple_files=True,
        help="Markdown, Text oder textbasierte PDFs, jeweils bis 2 MB.",
    )
    if st.button("Dokumente indexieren", disabled=not uploaded_files, use_container_width=True):
        with st.spinner("Dokumente werden verarbeitet …"):
            index_uploaded_documents(api_url, uploaded_files or [])

    if st.button("Indexierte Dokumente anzeigen", use_container_width=True):
        try:
            response = request_api("GET", api_url, "/api/v1/documents")
            response.raise_for_status()
            documents = response.json()
            if documents:
                st.dataframe(documents, use_container_width=True, hide_index=True)
            else:
                st.info("Noch keine Dokumente indexiert.")
        except httpx.HTTPError as error:
            st.error(f"Dokumente konnten nicht geladen werden: {error}")

    st.divider()
    if st.button("Chat leeren", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

st.title("AI Support Agent")
st.caption("Nachvollziehbare IT-Support-Antworten aus lokalen Dokumenten und sicheren Demo-Tools.")

if not st.session_state.messages:
    st.info(
        "Beispiele: „Wie verbinde ich mich erneut mit dem VPN?“, "
        "„Ist der VPN-Service verfügbar?“ oder „Welche offenen Incidents gibt es?“"
    )

render_history()

prompt = st.chat_input("Stelle eine IT-Support-Frage …")
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Agent analysiert die Frage und sucht Informationen …"):
            try:
                response = request_api("POST", api_url, "/api/v1/ask", json={"question": prompt})
                response.raise_for_status()
                result = response.json()
            except httpx.HTTPError as error:
                message = (
                    "Die Anfrage an das Backend ist fehlgeschlagen. "
                    f"Prüfe die Backend-URL und den Serverstatus. Details: {error}"
                )
                st.error(message)
                st.session_state.messages.append({"role": "assistant", "error": message})
            else:
                render_agent_response(result)
                st.session_state.messages.append({"role": "assistant", "result": result})
