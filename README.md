# Agentic AI Foundations (From Scratch)

A minimal, framework-free implementation of an **AI Agent** in Python using the OpenAI Chat Completions SDK (configured for Groq's OpenAI-compatible API).

This repository is designed for **learning**: instead of hiding the agent loop behind frameworks like LangChain or CrewAI, it shows how tool-calling, message history, and iteration guards actually work under the hood.

---

## How the Agent Loop Works

```mermaid
flowchart LR
    U[User Prompt] --> LLM[LLM Chat Completion]
    LLM -->|No tool_calls| F[Final Answer]
    LLM -->|tool_calls requested| T[Execute Local Python Tool]
    T -->|Append role: tool + tool_call_id| LLM
```

1. **System + User Prompt:** `main.py` loads `instructions.md` and sends it with your prompt to `Agent.run()`.
2. **Model Decision (`tool_choice="auto"`):** The LLM either replies directly or returns structured `tool_calls` (function name + JSON arguments).
3. **Tool Execution:** `agent.py` looks up the function in `available_functions`, executes it, and catches any errors so the model can handle failures gracefully.
4. **Loop Until Done:** The tool output is appended with `role: "tool"` and the matching `tool_call_id`, then sent back to the LLM until it produces a final answer or reaches `MAX_ITERATIONS` (`5`).

---

## Project Structure

| File | Purpose |
| :--- | :--- |
| `agent.py` | Core `Agent` class, JSON tool schemas, and the `MAX_ITERATIONS` reasoning loop |
| `tools.py` | Plain Python functions (`calculator`, `get_current_time`) exposed to the agent |
| `instructions.md` | System prompt defining agent behavior and honesty rules |
| `main.py` | Interactive CLI loop (`exit` or `quit` to stop) |
| `.env.example` | Template for your `AI_API_KEY` |

---

## Quickstart

**Prerequisites:** Python 3.10+ and a free [Groq API key](https://console.groq.com/) (or any OpenAI-compatible API key).

1. **Clone the repository and create a virtual environment:**
   ```bash
   git clone https://github.com/<your-username>/agentic-ai-foundations.git
   cd agentic-ai-foundations

   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # Linux / macOS
   source .venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure your API key:**
   ```bash
   cp .env.example .env
   # Add your Groq (or OpenAI-compatible) API key to .env
   ```

4. **Run the agent:**
   ```bash
   python main.py
   ```

---

## Example Interaction

```text
You: What is the time in India and what is 42 + 58?

[Agent Iteration: 1]

[Tool Called: get_current_time]
[Tool Result: 25-12-2026 07:30:15 AM]

[Tool Called: calculator]
[Tool Result: 100]

[Agent Iteration: 2]

Final Answer: The current time in India is 25-12-2026 07:30:15 AM, and 42 + 58 is 100.
```

---

## Key Concepts Demonstrated

- **Tool Schema vs. Implementation:** Separating the JSON schema (`self.tools`) from the Python functions (`self.available_functions`).
- **Conversation State:** Why `message.model_dump(exclude_none=True)` and `tool_call_id` must be preserved in `messages`.
- **Infinite Loop Protection:** Using `MAX_ITERATIONS` to cap reasoning steps and API usage.
- **Graceful Tool Errors:** Returning `"Tool execution failed: ..."` to the LLM instead of crashing the program.
