"""
FastAPI router for context generation endpoints
"""
from fastapi import APIRouter, HTTPException, Depends
from schemas import ContextRequest, ContextResponse
from services.llm_interface import LLMInterface
from utils.prompt_builder import PromptBuilder
from services.history import HistoryService
from services.memory import MemoryService
from services.rag import RAGService
from config import config, LLMProvider
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

# Initialize services
history_service = HistoryService()
memory_service = MemoryService()
rag_service = RAGService()
llm_interface = LLMInterface()
prompt_builder = PromptBuilder()

@router.post("/generate-context", response_model=ContextResponse)
async def generate_context_endpoint(request: ContextRequest) -> ContextResponse:
    """
    Generate structured context based on selected sources and optionally get LLM response
    """
    try:
        logger.info(f"Generating context for user {request.user_id}, task: {request.task_description}")
        
        # Collect context from selected sources
        context_sources_used = []
        context_data = {}
        
        # Fetch history if requested
        if request.use_history:
            try:
                user_history = await history_service.get_user_history(request.user_id)
                team_history = await history_service.get_team_history(request.user_id)
                context_data['history'] = {
                    'user_history': user_history,
                    'team_history': team_history
                }
                context_sources_used.append("history")
                logger.info(f"Retrieved history: {len(user_history)} user entries, {len(team_history)} team entries")
            except Exception as e:
                logger.warning(f"Failed to retrieve history: {e}")
        
        # Fetch memory if requested
        if request.use_memory:
            try:
                memory_data = await memory_service.get_relevant_memory(request.user_id, request.task_description)
                context_data['memory'] = memory_data
                context_sources_used.append("memory")
                logger.info(f"Retrieved memory: {len(memory_data)} entries")
            except Exception as e:
                logger.warning(f"Failed to retrieve memory: {e}")
        
        # Fetch RAG documents if requested
        if request.use_rag:
            try:
                rag_documents = await rag_service.retrieve_relevant_documents(request.task_description)
                context_data['rag'] = rag_documents
                context_sources_used.append("rag")
                logger.info(f"Retrieved RAG documents: {len(rag_documents)} documents")
            except Exception as e:
                logger.warning(f"Failed to retrieve RAG documents: {e}")
        
        # Build structured prompt
        structured_prompt = prompt_builder.build_prompt(
            task_description=request.task_description,
            context_data=context_data,
            additional_context=request.additional_context
        )
        
        llm_response = None
        llm_provider_used = None
        
        # Generate LLM response if requested
        if request.include_llm_response:
            try:
                # Determine LLM provider
                provider = LLMProvider(request.llm_provider) if request.llm_provider else config.DEFAULT_LLM_PROVIDER
                
                # Validate provider configuration
                if not config.validate_provider_config(provider):
                    raise HTTPException(
                        status_code=400, 
                        detail=f"LLM provider '{provider}' is not properly configured. Please check API keys and configuration."
                    )
                
                llm_response = await llm_interface.generate_response(
                    prompt=structured_prompt,
                    provider=provider
                )
                llm_provider_used = provider.value
                logger.info(f"Generated LLM response using {provider}")
            except Exception as e:
                logger.error(f"Failed to generate LLM response: {e}")
                raise HTTPException(status_code=500, detail=f"Failed to generate LLM response: {str(e)}")
        
        # Prepare context details for response
        context_details = {
            "sources_count": {
                "history_entries": len(context_data.get('history', {}).get('user_history', [])) + len(context_data.get('history', {}).get('team_history', [])),
                "memory_entries": len(context_data.get('memory', [])),
                "rag_documents": len(context_data.get('rag', []))
            },
            "prompt_length": len(structured_prompt),
            "context_sources": context_sources_used
        }
        
        return ContextResponse(
            user_id=request.user_id,
            task_description=request.task_description,
            context_sources_used=context_sources_used,
            structured_prompt=structured_prompt,
            llm_response=llm_response,
            context_details=context_details,
            llm_provider_used=llm_provider_used
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in context generation: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@router.get("/providers")
async def get_available_providers():
    """Get list of available and configured LLM providers"""
    providers_status = {}
    
    for provider in LLMProvider:
        providers_status[provider.value] = {
            "available": config.validate_provider_config(provider),
            "model": config.get_model_for_provider(provider)
        }
    
    return {
        "providers": providers_status,
        "default_provider": config.DEFAULT_LLM_PROVIDER.value
    }
