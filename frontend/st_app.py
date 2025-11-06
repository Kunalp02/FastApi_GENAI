# frontend/streamlit_app.py
import streamlit as st
import requests
import os
import json

# ✅ Directly set the backend URL — no need for secrets.toml
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:50000")

st.set_page_config(page_title="RAG Client", layout="wide")
st.title("Local RAG Client")

# --- Sidebar: Document Ingestion ---
st.sidebar.header("Ingest documents")
source = st.sidebar.text_input("Source (file path / folder / URL)")
uploaded_file = st.sidebar.file_uploader("Upload PDF (optional)", type=["pdf"])

if st.sidebar.button("Ingest"):
    if uploaded_file:
        st.warning("Uploading file to backend storage uploads/ and starting ingest.")
        upload_path = os.path.join("uploads", uploaded_file.name)
        os.makedirs("uploads", exist_ok=True)
        with open(upload_path, "wb") as f:
            f.write(uploaded_file.getvalue())
        payload = {"source": upload_path}
    else:
        payload = {"source": source}

    try:
        resp = requests.post(f"{BACKEND_URL}/ingest", json=payload)
        st.json(resp.json())
    except Exception as e:
        st.error(f"Failed to contact backend: {e}")

# --- Sidebar: Tools ---
st.sidebar.header("Tools")
if st.sidebar.button("Refresh Tools"):
    try:
        resp = requests.get(f"{BACKEND_URL}/tools")
        tools = resp.json()
        st.session_state["tools"] = tools
    except Exception as e:
        st.error(f"Error fetching tools: {e}")

st.write("### Available tools:")
tools = st.session_state.get("tools", [])
for t in tools:
    st.write(f"- **{t['name']}**: {t.get('description','')}")

# --- Query the Knowledge Base ---
st.header("Query the knowledge base")
query = st.text_area("Ask a question")
top_k = st.number_input("Top K", value=5, min_value=1, max_value=50)

if st.button("Ask"):
    payload = {"query": query, "top_k": int(top_k)}
    with st.spinner("Contacting backend..."):
        try:
            resp = requests.post(f"{BACKEND_URL}/query", json=payload)
            st.write("### Answer")
            st.write(resp.json().get("answer"))
        except Exception as e:
            st.error(f"Backend query failed: {e}")

# --- Retrieve Documents ---
st.header("Retrieve documents only")
rquery = st.text_input("Retrieve query")
r_k = st.number_input("Retrieve top-k", value=5, min_value=1, max_value=50, key="retrieve_k")

if st.button("Retrieve"):
    try:
        resp = requests.get(f"{BACKEND_URL}/retrieve", params={"query": rquery, "n": r_k})
        results = resp.json().get("results", [])
        for r in results:
            st.write(r.get("text")[:1000])
            st.caption(r.get("metadata"))
    except Exception as e:
        st.error(f"Retrieval failed: {e}")

# --- Run Tool Directly ---
st.header("Run a tool directly")
tool_choice = st.selectbox("Tool", options=[t["name"] for t in tools] if tools else [])
tool_args = st.text_area("Tool args as JSON (e.g. {\"query\": \"SELECT ...\"})")

if st.button("Run Tool"):
    try:
        args = json.loads(tool_args) if tool_args else {}
    except Exception as e:
        st.error(f"Invalid JSON: {e}")
        args = {}

    try:
        resp = requests.post(f"{BACKEND_URL}/run_tool", json={"tool": tool_choice, "args": args})
        st.write(resp.json())
    except Exception as e:
        st.error(f"Tool execution failed: {e}")
