from langchain_mcp_adapters.client import MultiServerMCPClient
import os
from dotenv import load_dotenv

load_dotenv()

mcp_agentic_rag_url = os.getenv('mcp_agentic_rag_url')
mcp_news_retriever_url = os.getenv('mcp_news_retriever_url')

# Connect to your MCP server (add auth headers if needed)
mcp_clients  = MultiServerMCPClient({
    "agentic_rag": {  # Server 1 (e.g., weather tools)
        "transport": "streamable_http",
        "url": mcp_agentic_rag_url,
        "headers": {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
    },
    "news_retriever": {  # Server 1 (e.g., weather tools)
        "transport": "streamable_http",
        "url": mcp_news_retriever_url,
        "headers": {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
    }
})

# Load remote MCP tools
async def get_tool_list(tool_names):
        
    tools = await mcp_clients.get_tools()
    selected_tools = [tool for tool in tools if tool.name in tool_names]
    
    return selected_tools