"""Chatbot API endpoints"""

from fastapi import APIRouter, Depends, HTTPException
from app.schemas.chatbot import ChatRequest, ChatResponse, SuggestionRequest
from app.ml.model_manager import ModelManager
from app.main import app
from typing import List

router = APIRouter()


def get_model_manager() -> ModelManager:
    """Get model manager from app state"""
    return app.state.model_manager


@router.post("/message", response_model=ChatResponse)
async def send_message(
    request: ChatRequest,
    model_manager: ModelManager = Depends(get_model_manager)
):
    """Send a message to the chatbot"""
    try:
        chatbot = model_manager.get_chatbot()

        response = await chatbot.chat(
            user_message=request.message,
            session_id=request.session_id,
            context=request.context
        )

        return response

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing message: {str(e)}"
        )


@router.post("/suggestions", response_model=List[str])
async def get_search_suggestions(
    request: SuggestionRequest,
    model_manager: ModelManager = Depends(get_model_manager)
):
    """Get AI-powered search suggestions"""
    try:
        chatbot = model_manager.get_chatbot()

        suggestions = await chatbot.generate_search_suggestions(
            partial_query=request.query,
            industry=request.industry
        )

        return suggestions

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error generating suggestions: {str(e)}"
        )


@router.delete("/session/{session_id}")
async def clear_chat_session(
    session_id: str,
    model_manager: ModelManager = Depends(get_model_manager)
):
    """Clear chat conversation history"""
    try:
        chatbot = model_manager.get_chatbot()
        chatbot.clear_conversation(session_id)

        return {"status": "success", "message": "Session cleared"}

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error clearing session: {str(e)}"
        )
