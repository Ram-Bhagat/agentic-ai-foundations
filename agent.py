"""Minimal AI Agent implementation using the OpenAI Chat Completions API.

Demonstrates the core agentic loop (LLM -> Tool Call -> Tool Execution -> Final Answer)
without relying on external agent frameworks.
"""

import json
from typing import Any
from openai import OpenAI
from tools import calculator, get_current_time


class Agent:
    """A tool-calling AI agent that iteratively reasons and invokes local Python functions."""

    def __init__(self, api_key: str, instructions: str) -> None:
        # Using Groq's OpenAI-compatible endpoint; swap base_url/model for OpenAI or other providers.
        self.client = OpenAI(
            api_key=api_key,
            base_url="https://api.groq.com/openai/v1",
        )

        self.model = "openai/gpt-oss-20b"
        self.instructions = instructions

        # Registry mapping tool names (as seen by the LLM) to actual Python callables.
        self.available_functions = {
            "calculator": calculator,
            "get_current_time": get_current_time,
        }

        # JSON Schema definitions that tell the LLM what tools exist and what arguments they expect.
        self.tools: list[dict[str, Any]] = [
            {
                "type": "function",
                "function": {
                    "name": "calculator",
                    "description": "Add two numbers",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "a": {"type": "integer"},
                            "b": {"type": "integer"},
                        },
                        "required": ["a", "b"],
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "get_current_time",
                    "description": "Get current date and time in India",
                    "parameters": {
                        "type": "object",
                        "properties": {},
                        "required": [],
                    },
                },
            },
        ]

    def run(self, user_prompt: str) -> str:
        """Execute the agent loop until the model returns a final text answer or hits MAX_ITERATIONS."""
        messages: list[dict[str, Any]] = [
            {"role": "system", "content": self.instructions},
            {"role": "user", "content": user_prompt},
        ]

        # Safety guard to prevent infinite tool-calling loops and runaway API costs.
        MAX_ITERATIONS = 5

        for iteration in range(MAX_ITERATIONS):
            print(f"\n[Agent Iteration: {iteration + 1}]")

            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    tools=self.tools,
                    tool_choice="auto",  # Let the model decide whether to answer directly or call a tool.
                )

                message = response.choices[0].message

                # Base case: no tool calls means the model is ready with its final response.
                if not message.tool_calls:
                    return message.content or ""

                # Append the assistant's tool-call request so the conversation history stays valid.
                messages.append(message.model_dump(exclude_none=True))

                for tool_call in message.tool_calls:
                    function_name = tool_call.function.name

                    try:
                        arguments = json.loads(tool_call.function.arguments)
                        function_to_call = self.available_functions.get(function_name)

                        if function_to_call is None:
                            raise ValueError(f"Unknown tool: {function_name}")

                        result = function_to_call(**arguments)
                    except Exception as error:
                        # Feed errors back to the model so it can recover or explain the failure honestly.
                        result = f"Tool execution failed: {error}"

                    print(f"\n[Tool Called: {function_name}]")
                    print(f"[Tool Result: {result}]")

                    # Every tool result must reference the exact tool_call_id it answers.
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": str(result),
                    })

            except Exception as error:
                return f"Agent Error: {error}"

        return "Maximum iterations reached. Agent stopped."
