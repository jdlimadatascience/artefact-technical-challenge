import os
from dotenv import load_dotenv
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from langgraph.prebuilt import create_react_agent

# Load environment variables
load_dotenv()

# --- 1. Tools (Business Logic) ---
@tool
def calculator(expression: str) -> str:
    """
    Calculates a simple mathematical expression.
    Input: string with the math (e.g., "2 + 2").
    """
    try:
        # Security sanitization
        sanitized_expression = expression.replace("x", "*").replace("X", "*").replace("^", "**")
        allowed_chars = "0123456789+-*/(). "
        
        if any(c not in allowed_chars for c in sanitized_expression):
            return "Error: Invalid characters in expression."
            
        return f"Result: {eval(sanitized_expression)}"
    except Exception as e:
        return f"Calculation error: {e}"

tools = [calculator]

# --- 2. Agent Factory ---
def initialize_agent():
    """
    Configures and returns the LangGraph agent.
    Returns None if the API key is not configured.
    """
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        return None

    # Llama 3.1 8B Model (Fast and Free)
    llm = ChatGroq(
        model="llama-3.1-8b-instant", 
        temperature=0,
        max_retries=2
    )
    
    # System Prompt (Personality and Rules)
    # The instructions are in English for better model performance,
    # but we instruct it to reply in the user's language.
    system_instruction = """
    You are a helpful and accurate assistant.
    
    YOUR AVAILABLE TOOLS:
    - Only the 'calculator'. NO OTHER.

    DECISION PROTOCOL:
    1. Does the question involve MATH (addition, subtraction, multiplication, division)?
       -> YES: You MUST use the 'calculator' tool.
    
    2. Is the question GENERAL knowledge?
       -> DO NOT try to use search tools (like google or brave).
       -> Answer using ONLY your INTERNAL KNOWLEDGE.
    
    3. Output Language: Always respond in the same language used by the user.
    """
    
    return create_react_agent(llm, tools, state_modifier=system_instruction)