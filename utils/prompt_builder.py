"""
Utility for building structured prompts from selected context sources
"""
from typing import Dict, Any, List, Optional
from datetime import datetime
from schemas import HistoryEntry, MemoryEntry, RAGDocument
import logging

logger = logging.getLogger(__name__)

class PromptBuilder:
    """Builder for creating structured prompts from context data"""
    
    def __init__(self):
        self.system_template = "You are an AI assistant specialized in context-aware task planning and execution. You have access to relevant context from multiple sources including user history, team memory, and knowledge documents. Use this context to provide comprehensive, accurate, and actionable responses."
    
    def build_prompt(self, 
                    task_description: str, 
                    context_data: Dict[str, Any], 
                    additional_context: Optional[str] = None) -> str:
        """
        Build a structured prompt from task description and context data
        """
        try:
            prompt_parts = []
            
            # Add clean system context
            prompt_parts.append("SYSTEM: " + self.system_template)
            prompt_parts.append("")
            
            # Add task description
            prompt_parts.append(f"CURRENT TASK: {task_description}")
            prompt_parts.append("")
            
            # Add history context if available
            if 'history' in context_data:
                history_section = self._build_history_section(context_data['history'])
                if history_section:
                    prompt_parts.append(history_section)
                    prompt_parts.append("")
            
            # Add memory context if available
            if 'memory' in context_data:
                memory_section = self._build_memory_section(context_data['memory'])
                if memory_section:
                    prompt_parts.append(memory_section)
                    prompt_parts.append("")
            
            # Add RAG context if available
            if 'rag' in context_data:
                rag_section = self._build_rag_section(context_data['rag'])
                if rag_section:
                    prompt_parts.append(rag_section)
                    prompt_parts.append("")
            
            # Add additional context if provided
            if additional_context:
                prompt_parts.append(f"ADDITIONAL CONTEXT: {additional_context}")
                prompt_parts.append("")
            
            # Add clean instructions
            prompt_parts.append("INSTRUCTIONS: Based on the above context, analyze the current task and provide a comprehensive response that leverages relevant information from history, memory, and knowledge base. Suggest actionable next steps and highlight any important considerations.")
            
            # Join all parts
            structured_prompt = "\n".join(prompt_parts)
            
            logger.info(f"Built structured prompt with {len(prompt_parts)} sections, total length: {len(structured_prompt)}")
            return structured_prompt
            
        except Exception as e:
            logger.error(f"Error building prompt: {e}")
            # Return a basic prompt as fallback
            return f"Task: {task_description}\n\nPlease provide assistance with this task."
    
    def _build_history_section(self, history_data: Dict[str, Any]) -> str:
        """Build the history section of the prompt"""
        try:
            history_parts = ["HISTORICAL CONTEXT:"]
            
            # User history - clean format
            user_history = history_data.get('user_history', [])
            if user_history:
                history_parts.append("Recent user activities:")
                for entry in user_history[:3]:  # Limit to last 3 entries for clarity
                    date = entry.timestamp.strftime("%b %d")
                    history_parts.append(f"• {entry.action} on {date}. {entry.outcome or entry.details or ''}")
            
            # Team history - clean format
            team_history = history_data.get('team_history', [])
            if team_history:
                if user_history:
                    history_parts.append("")
                history_parts.append("Recent team activities:")
                for entry in team_history[:2]:  # Limit to last 2 entries for clarity
                    date = entry.timestamp.strftime("%b %d")
                    history_parts.append(f"• {entry.action} on {date}. {entry.outcome or entry.details or ''}")
            
            return "\n".join(history_parts) if len(history_parts) > 1 else ""
            
        except Exception as e:
            logger.error(f"Error building history section: {e}")
            return ""
    
    def _build_memory_section(self, memory_data: List[MemoryEntry]) -> str:
        """Build the memory section of the prompt"""
        try:
            if not memory_data:
                return ""
            
            memory_parts = ["RECENT MEMORY:"]
            
            for entry in memory_data[:3]:  # Limit to 3 most recent
                memory_parts.append(f"• {entry.key.replace('_', ' ').title()}: {entry.value}")
            
            return "\n".join(memory_parts)
            
        except Exception as e:
            logger.error(f"Error building memory section: {e}")
            return ""
    
    def _build_rag_section(self, rag_data: List[RAGDocument]) -> str:
        """Build the RAG section of the prompt"""
        try:
            if not rag_data:
                return ""
            
            rag_parts = ["RELEVANT KNOWLEDGE:"]
            
            for doc in rag_data[:3]:  # Limit to top 3 most relevant documents
                # Clean, concise format
                rag_parts.append(f"• {doc.title}: {doc.content[:200]}{'...' if len(doc.content) > 200 else ''}")
                
            return "\n".join(rag_parts)
            
        except Exception as e:
            logger.error(f"Error building RAG section: {e}")
            return ""
    
    def build_simple_prompt(self, task_description: str, context_summary: str = "") -> str:
        """Build a simple prompt without complex context structure"""
        try:
            parts = [
                "=== TASK ===",
                task_description,
                ""
            ]
            
            if context_summary:
                parts.extend([
                    "=== CONTEXT ===",
                    context_summary,
                    ""
                ])
            
            parts.append("Please provide assistance with this task based on the available context.")
            
            return "\n".join(parts)
            
        except Exception as e:
            logger.error(f"Error building simple prompt: {e}")
            return f"Task: {task_description}"
    
    def extract_context_summary(self, context_data: Dict[str, Any]) -> str:
        """Extract a brief summary of all context sources"""
        try:
            summary_parts = []
            
            # Summarize history
            if 'history' in context_data:
                user_history = context_data['history'].get('user_history', [])
                team_history = context_data['history'].get('team_history', [])
                if user_history or team_history:
                    summary_parts.append(f"History: {len(user_history)} user entries, {len(team_history)} team entries")
            
            # Summarize memory
            if 'memory' in context_data:
                memory_data = context_data['memory']
                if memory_data:
                    summary_parts.append(f"Memory: {len(memory_data)} recent context entries")
            
            # Summarize RAG
            if 'rag' in context_data:
                rag_data = context_data['rag']
                if rag_data:
                    summary_parts.append(f"Knowledge: {len(rag_data)} relevant documents")
            
            return "; ".join(summary_parts) if summary_parts else "No context available"
            
        except Exception as e:
            logger.error(f"Error extracting context summary: {e}")
            return "Context summary unavailable"
