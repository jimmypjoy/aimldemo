import logging
import sys
from datetime import date
from pathlib import Path

_src_dir = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_src_dir))

from dotenv import load_dotenv

load_dotenv(_src_dir.parent / ".env")

from google.adk.agents import Agent
from google.adk.agents.callback_context import CallbackContext
from google.adk.agents.readonly_context import ReadonlyContext
from google.adk.tools.mcp_tool import MCPToolset, StreamableHTTPConnectionParams

from config.settings import get_settings

settings = get_settings()
logger = logging.getLogger(__name__)


_SKILL_DIR = _src_dir / "skills" / "company_annual_review"
_SKILL_CONTENT = (_SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")


def build_instruction(context: ReadonlyContext) -> str:
    today = date.today().isoformat()
    return f"Today's date is {today}.\n\n{_SKILL_CONTENT}"


def log_session_start(callback_context: CallbackContext):
    """Logs the ADK session id once per session. The log format adds the
    trace_id, so this line links a session to its trace in Loki; in Tempo the
    session is the gen_ai.conversation.id attribute ADK sets on its spans.
    """
    if callback_context.state.get("adk_session_id_logged"):
        return None
    callback_context.state["adk_session_id_logged"] = True
    logger.info("session started | adk_session_id=%s", callback_context.session.id)
    return None


root_agent = Agent(
    # Named after its skill folder: the business agent name. ADK records it as
    # gen_ai.agent.name on the agent's spans and metrics, which is what the
    # "aimldemo / Business agents" Grafana dashboard groups by.
    name=_SKILL_DIR.name,
    model=settings.agent_model,
    description=(
        "Specialized agent that produces a Company Annual Review summary "
        "(revenue, market capitalization, internal rating, analyst name) "
        "using only the tools exposed by the mcp-demo MCP server."
    ),
    instruction=build_instruction,
    before_agent_callback=log_session_start,
    tools=[
        MCPToolset(
            connection_params=StreamableHTTPConnectionParams(
                url=f"{settings.mcp_server_url}/mcp"
            ),
        ),
    ],
)
