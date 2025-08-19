"""
Context Engineering API - Main entry point with FastAPI app and interactive CLI testing
"""
import asyncio
import uvicorn
from fastapi import FastAPI
from routers.context_generator import router as context_router
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Context Engineering API",
    description="API for generating structured context using prompt engineering, history, memory, and RAG",
    version="1.0.0"
)

# Include routers
app.include_router(context_router, prefix="/api", tags=["context"])

@app.get("/")
async def root():
    return {"message": "Context Engineering API is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

async def interactive_cli_test():
    """Interactive CLI for testing context generation"""
    from routers.context_generator import generate_context_endpoint
    from schemas import ContextRequest
    
    print("🔧 Context Engineering API - Interactive Testing")
    print("=" * 50)
    
    while True:
        try:
            print("\nEnter test parameters (or 'quit' to exit):")
            
            # Get user input
            user_id = input("User ID: ").strip()
            if user_id.lower() == 'quit':
                break
                
            task_description = input("Task Description: ").strip()
            if not task_description:
                print("❌ Task description is required")
                continue
            
            # Get boolean flags
            use_history = input("Use History? (y/n): ").strip().lower() == 'y'
            use_memory = input("Use Memory? (y/n): ").strip().lower() == 'y'
            use_rag = input("Use RAG? (y/n): ").strip().lower() == 'y'
            
            # Get LLM response option
            include_llm_response = input("Include LLM Response? (y/n): ").strip().lower() == 'y'
            
            # Create request
            request = ContextRequest(
                user_id=user_id,
                task_description=task_description,
                use_history=use_history,
                use_memory=use_memory,
                use_rag=use_rag,
                include_llm_response=include_llm_response
            )
            
            print("\n🔄 Generating context...")
            
            # Call the endpoint
            response = await generate_context_endpoint(request)
            
            print("\n✅ Context Generated Successfully!")
            print("=" * 50)
            print(f"Context Sources Used: {', '.join(response.context_sources_used)}")
            print(f"\nStructured Prompt:\n{response.structured_prompt}")
            
            if response.llm_response:
                print(f"\nLLM Response:\n{response.llm_response}")
            
            if response.context_details:
                print(f"\nContext Details:")
                for key, value in response.context_details.items():
                    print(f"  {key}: {value}")
            
            print("=" * 50)
            
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            logger.error(f"CLI test error: {e}")

def run_server():
    """Run the FastAPI server"""
    uvicorn.run(app, host="0.0.0.0", port=5000)

def run_cli():
    """Run the interactive CLI"""
    asyncio.run(interactive_cli_test())

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "cli":
        # Run interactive CLI
        run_cli()
    else:
        # Run FastAPI server
        print("🚀 Starting Context Engineering API server on http://0.0.0.0:5000")
        print("💡 Run with 'python main.py cli' for interactive testing")
        run_server()
