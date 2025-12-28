"""Chatbot schemas"""

from pydantic import BaseModel
from typing import Optional, Dict, Any


class ChatRequest(BaseModel):
    """Chat request schema"""
    message: str
    session_id: str
    context: Optional[Dict[str, Any]] = None


class ChatResponse(BaseModel):
    """Chat response schema"""
    response: str
    session_id: str
    tokens_used: Optional[int] = None
    error: Optional[str] = None


class SuggestionRequest(BaseModel):
    """Search suggestion request schema"""
    query: str
    industry: Optional[str] = None
