import streamlit as st
from backend import initialize_agent

# 1. Page Configuration
st.set_page_config(
    page_title="Artefact AI Assistant",
    page_icon="🤖",
    layout="centered"
)

# 2. Title and Caption
st.title("🤖 AI Assistant - Technical Challenge")
st.caption("Architecture: Frontend (Streamlit) + Backend (LangGraph/Groq)")

# 3. Agent Initialization (Cached)
@st.cache_resource
def get_cached_agent():
    return initialize_agent()

app = get_cached_agent()

# Visual Key Validation
if app is None:
    st.error("❌ CRITICAL ERROR: GROQ_API_KEY not found in .env file")
    st.info("Please create a .env file in the root directory containing: GROQ_API_KEY=gsk_...")
    st.stop()

# 4. State Management (Chat Memory)
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display History
for msg in st.session_state.messages:
    avatar = "🧑‍💻" if msg["role"] == "user" else "🤖"
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])

# 5. Input Capture and Response
if prompt := st.chat_input("Ask something (e.g., 'What is 25 * 4?' or 'Who was Turing?')"):
    
    # Display user prompt
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="🧑‍💻"):
        st.markdown(prompt)

    # Process AI response
    with st.chat_message("assistant", avatar="🤖"):
        placeholder = st.empty()
        placeholder.markdown("Thinking...")
        
        try:
            # Call Backend
            response = app.invoke({"messages": [("user", prompt)]})
            
            # --- VISUAL TOOL CHECK (The "Option 2" Feature) ---
            # We iterate through intermediate messages to find Tool Executions
            for msg in response['messages']:
                # In LangChain, a message with type='tool' means a tool returned a result
                if msg.type == 'tool':
                    with st.status("⚙️ Tool Activated: Calculator", state="complete"):
                        st.write(f"🔢 **Raw Output:** `{msg.content}`")
                        st.caption("✅ Python execution verified.")
            # --------------------------------------------------

            # Extract final text (last message)
            final_text = response['messages'][-1].content
            
            # Update UI
            placeholder.markdown(final_text)
            st.session_state.messages.append({"role": "assistant", "content": final_text})
            
        except Exception as e:
            placeholder.error(f"Backend error occurred: {e}")