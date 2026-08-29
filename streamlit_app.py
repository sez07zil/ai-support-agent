"""Small Streamlit user interface for the AI Support Agent REST API."""

import httpx
import streamlit as st


DEFAULT_API_URL = "http://127.0.0.1:8000"


def request_api(method: str, api_url: str, path: str, **kwargs: object) -> httpx.Response:
    """Send a request to the local backend with one sensible timeout."""

    return httpx.request(method, f"{api_url.rstrip('/')}{path}", timeout=30, **kwargs)


st.set_page_config(page_title="AI Support Agent", page_icon="🛠️", layout="wide")
st.title("🛠️ AI Support Agent")
st.caption("Grounded answers from your own IT-support knowledge base.")

with st.sidebar:
    st.header("Backend")
    api_url = st.text_input("API URL", value=DEFAULT_API_URL)
    try:
        health = request_api("GET", api_url, "/api/v1/health")
        health.raise_for_status()
        st.success("Backend is online")
    except httpx.HTTPError:
        st.warning("Backend is offline. Start FastAPI first.")

    st.header("Knowledge base")
    uploaded_files = st.file_uploader(
        "Upload support documents",
        type=["md", "pdf", "txt"],
        accept_multiple_files=True,
        help="UTF-8 Markdown, plain-text, or text-based PDF files, up to 2 MB each.",
    )
    if st.button("Index uploaded documents", disabled=not uploaded_files):
        for uploaded_file in uploaded_files or []:
            try:
                response = request_api(
                    "POST",
                    api_url,
                    "/api/v1/documents",
                    files={
                        "file": (
                            uploaded_file.name,
                            uploaded_file.getvalue(),
                            "text/plain",
                        )
                    },
                )
                response.raise_for_status()
                result = response.json()
                st.success(f"{result['filename']}: {result['chunks_indexed']} chunks indexed")
            except httpx.HTTPError as error:
                st.error(f"Could not index {uploaded_file.name}: {error}")

    if st.button("Show indexed documents"):
        try:
            response = request_api("GET", api_url, "/api/v1/documents")
            response.raise_for_status()
            documents = response.json()
            if documents:
                st.json(documents)
            else:
                st.info("No documents indexed yet.")
        except httpx.HTTPError as error:
            st.error(f"Could not load documents: {error}")

question = st.text_area(
    "Your IT support question",
    placeholder="For example: How do I reset the VPN connection?",
    height=120,
)

if st.button("Ask agent", type="primary", disabled=len(question.strip()) < 3):
    with st.spinner("Searching the knowledge base..."):
        try:
            response = request_api("POST", api_url, "/api/v1/ask", json={"question": question})
            response.raise_for_status()
            result = response.json()
        except httpx.HTTPError as error:
            st.error(f"The request failed: {error}")
        else:
            st.subheader("Answer")
            st.write(result["answer"])
            if result.get("warning"):
                st.info(result["warning"])
            if result["citations"]:
                with st.expander("Sources"):
                    for citation in result["citations"]:
                        st.write(
                            f"- {citation['source']} (chunk {citation['chunk_index']}, "
                            f"relevance {citation['score']:.0%})"
                        )
            st.caption(
                "LLM used: "
                f"{'yes' if result['used_llm'] else 'no'} · "
                f"Tools: {', '.join(result['tools_used']) or 'none'}"
            )
