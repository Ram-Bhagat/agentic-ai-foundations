"""CLI entry point for running the Agent interactively."""

import os
from dotenv import load_dotenv
from agent import Agent

# Load environment variables from a local .env file if present.
load_dotenv()

api_key = os.getenv("AI_API_KEY")
if not api_key:
    raise RuntimeError("AI_API_KEY is missing. Copy .env.example to .env and set your key.")

with open("instructions.md", "r", encoding="utf-8") as file:
    instructions = file.read()

agent = Agent(api_key, instructions)

while True:
    user_prompt = input("\nYou: ")

    if user_prompt.lower() in ["exit", "quit"]:
        print("Agent stopped.")
        break

    response = agent.run(user_prompt)
    print("\nFinal Answer:", response)
