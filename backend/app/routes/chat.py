from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Dict, List

from app.core.security import get_current_user_id
from app.services.llm import build_context, fake_llm_answer

router = APIRouter()


class ChatRequest(BaseModel):
    user_id: str
    question: str


@router.post("")
async def chat_endpoint(req: ChatRequest, auth_user_id: str = Depends(get_current_user_id)) -> Dict:
    if req.user_id != auth_user_id:
        raise HTTPException(status_code=403, detail="Forbidden: user mismatch")

    context = build_context(
        user_id=req.user_id,
        lecture_dir="/workspace/lecture_materials",
        data_dir="/workspace/data/storage",
        reports_dir="/workspace/data/reports",
    )

    answer = fake_llm_answer(context, req.question)

    return {"answer": answer, "citations": [], "model": "gpt-4o-mini"}
