"""Agent 1 - City Guide agent, served over A2A.

Writes a brief description of a city, then calls Agent 2 over A2A (as a tool)
for the city's highways and education institutions, and combines both answers.

  python agent1/agent.py   ->  Agent Card: http://127.0.0.1:8001/.well-known/agent-card.json
"""

import os
import warnings

import uvicorn
from dotenv import load_dotenv
from google.adk.a2a.utils.agent_to_a2a import to_a2a
from google.adk.agents import Agent
from google.adk.agents.remote_a2a_agent import AGENT_CARD_WELL_KNOWN_PATH, RemoteA2aAgent
from google.adk.tools.agent_tool import AgentTool

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))
# ADK flags its A2A integration as experimental on every use; hide that notice.
warnings.filterwarnings("ignore", message=r"\[EXPERIMENTAL\]")

HOST = os.getenv("AGENT1_HOST", "127.0.0.1")
PORT = int(os.getenv("AGENT1_PORT", "8001"))
AGENT2_URL = f"http://{os.getenv('AGENT2_HOST', '127.0.0.1')}:{os.getenv('AGENT2_PORT', '8002')}"

# A local stand-in for the remote Agent 2. It reads Agent 2's Agent Card and
# sends it A2A messages; Agent 1's code never sees how Agent 2 works inside.
city_infrastructure_agent = RemoteA2aAgent(
    name="city_infrastructure_agent",
    description="Remote A2A agent: lists the main highways and education institutions of a city.",
    agent_card=f"{AGENT2_URL}{AGENT_CARD_WELL_KNOWN_PATH}",
)

root_agent = Agent(
    name="city_guide_agent",
    model=os.getenv("MODEL", "gemini-3.8-flash"),
    description="Gives a brief description of a city, with its main highways and education institutions.",
    instruction=(
        "The user gives you a city name.\n"
        "1. Write a brief description of the city (3 to 4 sentences: where it is, "
        "what it is known for, its character). Do not mention highways or education.\n"
        "2. Call the city_infrastructure_agent tool with the city name to get its "
        "main highways and education institutions.\n"
        "3. Reply with exactly two sections:\n"
        "## Overview (Agent 1)\n<your description>\n"
        "## Highways & Education (Agent 2)\n<the tool's answer, unchanged>"
    ),
    # AgentTool (not sub_agents): Agent 2's answer comes back to Agent 1 as a
    # tool result, so Agent 1 can combine it with its own answer.
    tools=[AgentTool(agent=city_infrastructure_agent)],
)

a2a_app = to_a2a(root_agent, host=HOST, port=PORT)

if __name__ == "__main__":
    uvicorn.run(a2a_app, host=HOST, port=PORT)
