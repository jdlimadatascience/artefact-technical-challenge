# AI Assistant with Tool Calling (Artefact Challenge)

This project implements an AI Assistant capable of distinguishing between general knowledge questions and mathematical calculations, autonomously activating an external calculator tool when necessary. The solution was designed with a focus on **inference speed**, **code modularity**, and **robust prompt engineering**.

## 🧠 Architecture & Logic

The project follows a strict **Separation of Concerns** principle to ensure maintainability and scalability. The application is decoupled into two distinct layers:

### 1. Backend (`backend.py`)
This layer handles the core intelligence and business logic.

* **Orchestration:** Powered by **LangGraph** (specifically the `create_react_agent` prebuilt). I chose LangGraph over legacy linear chains because it provides superior state management and a graph-based execution flow, which is essential for stable agentic behaviors.

* **Inference Engine:** Uses **Groq API** running **Llama 3.1 8B Instant**.

* **Tool Definition:** Contains the logic for the calculator tool and the strict type hinting required for the LLM to understand how to invoke it.

### 2. Frontend (`app.py`)
This layer handles user interaction and state persistence.

* **Framework:** Built with **Streamlit**. This choice allows for rapid prototyping of a chat interface entirely in Python, removing the overhead of managing a separate JavaScript frontend for this specific challenge scope.

* **Session Management:** Manages the `st.session_state` to preserve conversation history, ensuring the ag  ent retains context across multiple turns.

---

## 💡 Key Design Decisions

Here is the reasoning behind the specific technical choices made during implementation:

### ⚡ Optimizing for Latency (Why Groq?)
For a chat-based assistant, response time is critical for user experience. I selected **Groq** hosting the **Llama 3.1 8B Instant** model because it offers near-instant inference speeds (LPU architecture). This minimizes the delay between the user asking a math question, the agent deciding to call a tool, the tool executing, and the final answer being generated.

### 🛡️ System Protocol & Hallucination Control
Smaller models (like 8B parameters) often have a strong bias towards "web searching" for factual queries due to their training data. To counter this:

* I implemented a **Strict Decision Protocol** within the System Prompt.

* The prompt explicitly forbids the use of non-existent tools (like "google_search" or "brave_search") and forces the model to rely on **Internal Knowledge** for general queries.

* This ensures the agent only attempts to invoke the `calculator` when mathematically necessary, preventing runtime errors associated with invalid tool calls.

### 🧩 The ReAct Pattern
I utilized the **ReAct (Reason + Act)** paradigm. This allows the model to "think" before acting. When a user asks a math question, the model generates a thought trace (e.g., *"I need to calculate this expression"*), invokes the tool, observes the output, and then synthesizes the final response. This is more reliable than asking a generic LLM to do math directly, as LLMs are probabilistic token predictors, not calculators.

---

## 🛠️ Installation & Execution

### Prerequisites
* Python 3.10+
* A Groq API Key (Free tier available)

### Steps

1.  **Clone the repository:**
    ```bash
    git clone <your-repo-url>
    cd <your-folder>
    ```

2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Configure Environment:**
    Create a `.env` file in the root directory containing your key:
    ```env
    GROQ_API_KEY=gsk_your_key_here...
    ```

4.  **Run the Application:**
    ```bash
    streamlit run app.py
    ```

---

## 📚 What I Learned

* **Prompt Engineering for Reliability:** I learned how to implement strict "guardrails" within the System Prompt. It is not enough to just define tools; one must also explicitly constrain the model's behavior to prevent it from hallucinating tools it *thinks* it should have based on its training data.
* **Frontend/Backend Integration:** I practiced clean architecture by decoupling the Streamlit frontend from the AI backend logic, making the code more modular and easier to test.

## 🚀 Future Improvements (With more time)

If I had more time to work on this project, I would implement:

1.  **Docker Support:**
    * I would containerize the application (Dockerfile + docker-compose) to ensure it runs consistently across any environment, simplifying the deployment process and eliminating "works on my machine" issues.

2.  **Multi-Model Agnosticism:**
    * I would refactor the backend to allow the user to select their preferred LLM provider directly from the UI (e.g., switching between **OpenAI GPT-4**, **Google Gemini**, or **Hugging Face** models), allowing users to bring their own API keys for different services.