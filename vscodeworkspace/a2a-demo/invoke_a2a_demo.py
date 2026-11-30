"""A2A demo runner.

Starts Agent 2 and Agent 1 as separate A2A servers, sends CITY_NAME to Agent 1
over A2A, prints the combined answer, then shuts both agents down.

Flow: this script -> Agent 1 (A2A) -> Agent 2 (A2A) -> Agent 1 -> this script

  python a2a-demo/invoke_a2a_demo.py
"""

import asyncio
import os
import subprocess
import sys
import threading
import time

import httpx
from a2a.client import ClientConfig, create_client
from a2a.helpers import get_artifact_text, get_message_text, new_text_message
from a2a.types import Role, SendMessageRequest
from dotenv import load_dotenv

CITY_NAME = "Piscatway,NJ"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))

AGENT1_URL = f"http://{os.getenv('AGENT1_HOST', '127.0.0.1')}:{os.getenv('AGENT1_PORT', '8001')}"
AGENT2_URL = f"http://{os.getenv('AGENT2_HOST', '127.0.0.1')}:{os.getenv('AGENT2_PORT', '8002')}"
CARD_PATH = "/.well-known/agent-card.json"


def start_agent(name: str) -> subprocess.Popen:
    """Start agent<N>/agent.py and echo its log lines prefixed with [name]."""
    proc = subprocess.Popen(
        [sys.executable, "-u", os.path.join(BASE_DIR, name, "agent.py")],
        cwd=os.path.join(BASE_DIR, name),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
    )

    def echo() -> None:
        for line in proc.stdout:
            print(f"  [{name}] {line.rstrip()}")

    threading.Thread(target=echo, daemon=True).start()
    return proc


def wait_until_ready(url: str, proc: subprocess.Popen, timeout: float = 60) -> None:
    """Poll the agent's Agent Card until the server answers."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        if proc.poll() is not None:
            raise RuntimeError(f"Agent at {url} exited during startup (see its log above).")
        try:
            if httpx.get(url + CARD_PATH).status_code == 200:
                return
        except httpx.TransportError:
            pass
        time.sleep(0.5)
    raise TimeoutError(f"Agent at {url} did not start within {timeout}s.")


def response_text(response) -> str:
    """Pull the text out of an A2A response (a Task or a Message)."""
    if response.HasField("message"):
        return get_message_text(response.message)
    if response.HasField("task"):
        task = response.task
        text = "\n".join(t for t in (get_artifact_text(a) for a in task.artifacts) if t)
        if not text and task.status.HasField("message"):
            text = get_message_text(task.status.message)
        return text
    return ""


async def ask_agent1(city: str) -> str:
    """Discover Agent 1 from its Agent Card, then send it one A2A message."""
    async with httpx.AsyncClient(timeout=180) as http:
        client = await create_client(
            AGENT1_URL, client_config=ClientConfig(httpx_client=http, streaming=False)
        )
        request = SendMessageRequest(message=new_text_message(city, role=Role.ROLE_USER))
        texts = [response_text(r) async for r in client.send_message(request)]
        await client.close()
    return "\n".join(t for t in texts if t)


def main() -> None:
    agents = []
    try:
        print("Starting Agent 2 (city infrastructure)...")
        agents.append(start_agent("agent2"))
        wait_until_ready(AGENT2_URL, agents[-1])

        print("Starting Agent 1 (city guide)...")
        agents.append(start_agent("agent1"))
        wait_until_ready(AGENT1_URL, agents[-1])

        print(f"\nSending '{CITY_NAME}' to Agent 1 over A2A...\n")
        answer = asyncio.run(ask_agent1(CITY_NAME))

        print("\n" + "=" * 60)
        print(answer or "(no text in Agent 1's response)")
        print("=" * 60)
    finally:
        print("\nShutting down agents...")
        for proc in agents:
            proc.terminate()
        for proc in agents:
            proc.wait(timeout=10)


if __name__ == "__main__":
    main()
