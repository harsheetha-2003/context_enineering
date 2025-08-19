# Context Engineering API

## Overview

This FastAPI-based project implements a Context Engineering API that explores context engineering techniques specifically designed for AI agents. The system generates structured context using multiple sources including user history, short-term memory, and retrieval-augmented generation (RAG). The API accepts various input parameters such as user ID, task descriptions, and context source preferences, then builds structured prompts for LLM consumption. The project serves as a simulation of a "Context-Aware Task Planner for Teams" demonstrating how different context sources can be dynamically combined to enhance AI agent performance.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Application Structure
The project follows a modular FastAPI architecture with clear separation of concerns. The main application (`main.py`) serves as the entry point with both web API and interactive CLI testing capabilities. The routing layer (`routers/context_generator.py`) handles HTTP endpoints, while business logic is encapsulated in dedicated service modules for history management, memory storage, RAG simulation, and LLM interfacing.

### Context Generation Pipeline
The core architecture implements a flexible context aggregation system where users can selectively enable different context sources (history, memory, RAG) through boolean flags. The `PromptBuilder` utility combines these sources into structured prompts following a standardized template format. This design allows for dynamic context composition based on specific use cases and requirements.

### Service Layer Design
Each context source is managed by a dedicated service:
- **HistoryService**: Manages user and team historical data with dummy simulation capabilities
- **MemoryService**: Implements short-term memory with TTL-based expiration using in-memory storage
- **RAGService**: Simulates document retrieval with relevance scoring and metadata filtering
- **LLMInterface**: Provides unified access to multiple LLM providers through a single interface

### Multi-Provider LLM Support
The system implements a provider-agnostic LLM interface supporting OpenAI, Azure OpenAI, Google Gemini, and Claude (via AWS Bedrock or direct Anthropic API). The architecture uses a factory pattern with runtime provider selection, allowing dynamic switching between different LLM services based on configuration or request parameters.

### Data Modeling and Validation
Pydantic models define the API contract with comprehensive input/output validation. The schema design supports extensible context requests with optional parameters and detailed response structures including metadata about context sources used and generation timestamps.

## External Dependencies

### LLM Provider APIs
- **OpenAI API**: Direct integration for GPT-4o model access
- **Azure OpenAI**: Enterprise-grade OpenAI access through Microsoft Azure
- **Google Gemini**: Google's latest generative AI model (gemini-2.5-flash)
- **Anthropic Claude**: Access via AWS Bedrock or direct Anthropic API
- **AWS Services**: Boto3 integration for Bedrock-based Claude access

### Core Framework Dependencies
- **FastAPI**: Primary web framework for API development
- **Pydantic**: Data validation and settings management
- **Uvicorn**: ASGI server for FastAPI application hosting

### Development and Testing Tools
- **Python Logging**: Built-in logging for debugging and monitoring
- **Asyncio**: Asynchronous programming support for concurrent operations
- **Environment Variables**: Configuration management through OS environment variables

### Planned Storage Solutions
The current implementation uses in-memory storage for demonstration purposes. Production deployment would integrate:
- **Redis**: For persistent memory storage with TTL support
- **PostgreSQL**: For historical data and user information persistence
- **Vector Database**: For RAG document embeddings and similarity search (e.g., Pinecone, Weaviate)