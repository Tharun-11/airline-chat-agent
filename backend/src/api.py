from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

try:
    from .airline_chatbot import RAGAnswerTool
except ImportError:
    from airline_chatbot import RAGAnswerTool


rag_tool = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global rag_tool
    rag_tool = RAGAnswerTool()
    yield


app = FastAPI(
    title="Airline FAQ RAG API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AskRequest(BaseModel):
    query: str = Field(min_length=1, max_length=2000)
    use_gen_ai: bool = True


class AskResponse(BaseModel):
    answer: str
    source_questions: list[str] | None = None
    source_question: str | None = None


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/ask", response_model=AskResponse)
def ask(request: AskRequest):
    if rag_tool is None:
        raise HTTPException(status_code=503, detail="RAG service is not ready")

    try:
        return rag_tool.get_answer(request.query, use_gen_ai=request.use_gen_ai)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Unable to answer query: {exc}") from exc
