"""Agent 2 - City Infrastructure agent, served over A2A.

Lists a city's main highways and education institutions. It knows nothing
about Agent 1: it is a standalone A2A server that any A2A client can call.

  python agent2/agent.py   ->  Agent Card: http://127.0.0.1:8002/.well-known/agent-card.json
"""

import os
import warnings

import uvicorn
from dotenv import load_dotenv
from google.adk.a2a.utils.agent_to_a2a import to_a2a
from google.adk.agents import Agent

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))
# ADK flags its A2A integration as experimental on every use; hide that notice.
warnings.filterwarnings("ignore", message=r"\[EXPERIMENTAL\]")

HOST = os.getenv("AGENT2_HOST", "127.0.0.1")
PORT = int(os.getenv("AGENT2_PORT", "8002"))

root_agent = Agent(
    name="city_infrastructure_agent",
    model=os.getenv("MODEL", "gemini-3.8-flash"),
    description="Lists the main highways and education institutions of a city.",
    instruction=(
        "You are given a city name. Reply with two short bulleted lists:\n"
        "1. Main highways - the 3 to 5 most important highways or expressways serving the city.\n"
        "2. Education institutions - the 3 to 5 best-known universities or colleges in the city.\n"
        "Only cover highways and education. No general description of the city."
    ),
)

# to_a2a wraps the ADK agent in an A2A server: it publishes the Agent Card
# (built from the agent's name and description) and handles A2A JSON-RPC calls.
a2a_app = to_a2a(root_agent, host=HOST, port=PORT)

if __name__ == "__main__":
    uvicorn.run(a2a_app, host=HOST, port=PORT)
