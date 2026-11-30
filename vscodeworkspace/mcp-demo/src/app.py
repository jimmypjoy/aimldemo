import logging

from mcp.server.mcpserver import MCPServer

from config.settings import get_settings
from tools.company_details_tool import get_company_details
from tools.document_query_tool import query_document
from tools.market_capitalization_tool import market_capitalization_web_search

logger = logging.getLogger(__name__)

settings = get_settings()

# MCP SDK 2.x traces every inbound message itself: a SERVER span such as
# "tools/call get_company_details", parented from the W3C trace context the
# client sends in the JSON-RPC request's params._meta (SEP-414), with tool
# failures marked as errors.
mcp = MCPServer(name="document-query-mcp")

mcp.add_tool(query_document)
mcp.add_tool(market_capitalization_web_search)
mcp.add_tool(get_company_details)

asgi_app = mcp.streamable_http_app(host=settings.mcp_host)

logger.info(
    "document-query-mcp initialised | document_service_url=%s",
    settings.document_service_url,
)
