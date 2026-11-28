import streamlit as st
from app.chain import answer
from app import memory

# ---------------------------------------------------------
# 1. PAGE CONFIGURATION & STYLING
# ---------------------------------------------------------
st.set_page_config(
    page_title="KBase GraphRAG Copilot",
    page_icon="🤖",
    layout="centered"
)

st.title("🤖 KBase Copilot")
st.markdown("Ask questions about the manufacturing SOPs in the knowledge graph.")

# ---------------------------------------------------------
# 2. SIDEBAR (Settings & Debugging)
# ---------------------------------------------------------
with st.sidebar:
    st.header("⚙️ System Settings")
    st.markdown("**LLM:** Groq (Primary) ➔ Ollama (Fallback)")
    st.markdown("**Retrieval:** Hybrid (Vector + Graph)")
    
    st.divider()
    
    # Reset button
    if st.button("🔄 Reset Conversation & Memory", use_container_width=True):
        memory.reset()
        st.session_state.messages = []
        st.rerun()

# ---------------------------------------------------------
# 3. INITIALIZE CHAT HISTORY
# ---------------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

# ---------------------------------------------------------
# 4. DISPLAY PREVIOUS CHAT MESSAGES
# ---------------------------------------------------------
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        
        # If it's an assistant message and has sources, show them in a dropdown
        if msg["role"] == "assistant" and "sources" in msg and msg["sources"]:
            with st.expander("📚 View Sources"):
                for src in msg["sources"]:
                    st.caption(f"• {src}")

# ---------------------------------------------------------
# 5. CHAT INPUT & BACKEND CALL
# ---------------------------------------------------------
if prompt := st.chat_input("Ask a question..."):
    
    # A. Save & display user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # B. Call backend & display assistant message
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                # This calls our entire RAG pipeline
                result = answer(prompt)
                
                ans_text = result["answer"]
                sources = result.get("sources", [])
                
                # Display the answer
                st.markdown(ans_text)
                
                # Display sources
                if sources:
                    with st.expander("📚 View Sources"):
                        for src in sources:
                            st.caption(f"• {src}")
                            
                # Save assistant message to history
                st.session_state.messages.append({
                    "role": "assistant", 
                    "content": ans_text,
                    "sources": sources
                })
                
            except Exception as e:
                st.error(f"Error: {str(e)}")