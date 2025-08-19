"""
Pydantic models for input/output validation
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

class ContextRequest(BaseModel):
    """Request model for context generation"""
    user_id: str = Field(..., description="Unique identifier for the user")
    task_description: str = Field(..., description="Description of the task to generate context for")
    use_history: bool = Field(default=True, description="Include user/team history in context")
    use_memory: bool = Field(default=True, description="Include short-term memory in context")
    use_rag: bool = Field(default=True, description="Include RAG-retrieved documents in context")
    include_llm_response: bool = Field(default=False, description="Generate LLM response using the context")
    llm_provider: Optional[str] = Field(default=None, description="Specific LLM provider to use")
    additional_context: Optional[str] = Field(default=None, description="Additional context to include")

class ContextResponse(BaseModel):
    """Response model for context generation"""
    user_id: str
    task_description: str
    context_sources_used: List[str] = Field(description="List of context sources that were used")
    structured_prompt: str = Field(description="The generated structured prompt")
    llm_response: Optional[str] = Field(default=None, description="LLM response if requested")
    context_details: Optional[Dict[str, Any]] = Field(default=None, description="Details about context used")
    generation_timestamp: datetime = Field(default_factory=datetime.utcnow)
    llm_provider_used: Optional[str] = Field(default=None, description="LLM provider that was used")

class HistoryEntry(BaseModel):
    """Model for history entries"""
    timestamp: datetime
    action: str
    details: str
    outcome: Optional[str] = None

class MemoryEntry(BaseModel):
    """Model for memory entries"""
    key: str
    value: str
    timestamp: datetime
    ttl_seconds: Optional[int] = None

class RAGDocument(BaseModel):
    """Model for RAG documents"""
    id: str
    title: str
    content: str
    source: str
    relevance_score: Optional[float] = None
    metadata: Optional[Dict[str, Any]] = None

class TeamMember(BaseModel):
    """Model for team members"""
    user_id: str
    name: str
    role: str
    skills: List[str]
    current_tasks: List[str]

class Task(BaseModel):
    """Model for tasks"""
    task_id: str
    title: str
    description: str
    status: str
    assigned_to: List[str]
    created_at: datetime
    due_date: Optional[datetime] = None
    priority: str = "medium"
