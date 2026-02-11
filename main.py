import uuid
from contextlib import asynccontextmanager
from typing import Optional, Any, Dict, List

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from psycopg.rows import dict_row
from psycopg_pool import AsyncConnectionPool

from langchain_core.messages import HumanMessage
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver

from langchain.agents import create_agent
from llm.gemini_3_flash_preview import llm
from tools.fetch_mcp_tools import get_tool_list
from tools.custom_tools import get_current_datetime
from postgres.connection import DB_URI
from prompts.system_prompt import system_prompt_v2


import asyncio
asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())


TOOLS_REQUIRED = [
    "fundamental_qhcodes",
    "fetch_news_data",
    "fetch_treasury_commentary_data",
    "fetch_overnight_commentary_data",
    "fetch_treasury_data",
    "fetch_overnight_data",
    "fetch_fundamental_data",
]


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1)
    chat_id: Optional[str] = None


class ChatResponse(BaseModel):
    chat_id: str
    reply: str


class AppState:
    pool: Optional[AsyncConnectionPool] = None
    checkpointer: Optional[AsyncPostgresSaver] = None
    agent: Any = None
    ready: bool = False


STATE = AppState()


def _extract_text_from_message_content(content: Any) -> str:
    if content is None:
        return ""
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, dict):
        if isinstance(content.get("text"), str):
            return content["text"].strip()
        return str(content).strip()
    if isinstance(content, list):
        parts: List[str] = []
        for p in content:
            if isinstance(p, str):
                parts.append(p)
            elif isinstance(p, dict) and isinstance(p.get("text"), str):
                parts.append(p["text"])
            else:
                parts.append(str(p))
        return "".join(parts).strip()
    return str(content).strip()


@asynccontextmanager
async def lifespan(app: FastAPI):
    selected_tools = await get_tool_list(TOOLS_REQUIRED)
    selected_tools.append(get_current_datetime)

    pool = AsyncConnectionPool(
        conninfo=DB_URI,
        min_size=4,
        max_size=20,
        kwargs={"autocommit": True, "row_factory": dict_row},
    )

    checkpointer = AsyncPostgresSaver(pool)
    await checkpointer.setup()

    agent = create_agent(
        llm,
        selected_tools,
        system_prompt=system_prompt_v2,
        checkpointer=checkpointer,
    )

    STATE.pool = pool
    STATE.checkpointer = checkpointer
    STATE.agent = agent
    STATE.ready = True

    try:
        yield
    finally:
        STATE.ready = False
        await pool.close()


app = FastAPI(title="News Mate API", version="1.0.0", lifespan=lifespan)


@app.get("/healthz")
async def healthz():
    return {"ok": True, "ready": STATE.ready}


@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    if not STATE.ready or STATE.agent is None:
        raise HTTPException(status_code=503, detail="Agent not ready")

    chat_id = req.chat_id or str(uuid.uuid4())

    config = {"configurable": {"thread_id": chat_id}}

    try:
        result: Dict[str, Any] = await STATE.agent.ainvoke(
            {"messages": [HumanMessage(content=req.message)]},
            config,
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Agent invocation failed: {type(e).__name__}: {e}",
        )

    try:
        last_msg = result["messages"][-1]
        reply = _extract_text_from_message_content(getattr(last_msg, "content", None))
    except Exception:
        reply = ""

    return ChatResponse(chat_id=chat_id, reply=reply)
