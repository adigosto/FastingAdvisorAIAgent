from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any

# Use the new layered architecture
from src.infrastructure.repositories import SQLiteMemoryRepository
from src.application.runners import AnalysisRunner
from src.application.learning_agent import LearningAgent
from src.application.services import MemoryService
from src.application.dtos import AnalysisResponseDTO, LearningResponseDTO

app = FastAPI(title="Fasting Advisor Agent (Clean Architecture)")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify the exact origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components with SQLite database
repository = SQLiteMemoryRepository('data/processed/memory.db')
analysis_runner = AnalysisRunner(repository)
learning_agent = LearningAgent(repository)
memory_service = MemoryService(repository)

# Pydantic Models
class Meal(BaseModel):
    protein: float
    carbs: float
    fats: float

class DayData(BaseModel):
    date: Optional[str] = None
    fastingHours: float
    meals: List[Meal]
    calories: Optional[float] = None  # NEW
    weight: Optional[float] = None    # NEW
    sleepQuality: Optional[int] = None # NEW (1-10)
    hungerMorning: int
    hungerEvening: int
    energyLevel: int
    trainingIntensity: int
    weightChange: float  # Deprecated in favor of absolute weight, but kept for compat

class Recommendation(BaseModel):
    type: str
    title: str
    message: str
    reasoning: Optional[str] = None

class AnalysisResponse(BaseModel):
    analysis: Dict[str, Any]
    recommendations: List[Recommendation]

@app.post("/api/analyze", response_model=AnalysisResponse)
async def analyze_day(data: DayData):
    try:
        day_dict = data.dict()
        
        # Use the runner architecture
        analysis_runner.set_input(day_dict)
        result = await analysis_runner.run_cycle()
        
        # Use DTO to convert domain entity to API response
        return AnalysisResponseDTO.from_domain(result)
        
    except Exception as e:
        import traceback
        print(f"Error in analyze_day: {e}")
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/learn")
async def learn_day(data: DayData):
    try:
        day_dict = data.dict()
        
        # Use unified learning agent (handles both save and retrain)
        result = await learning_agent.learn(day_dict)
        
        # Use DTO to format response
        return LearningResponseDTO.from_result(
            result['message'],
            result['retrain_result']
        )
        
    except Exception as e:
        import traceback
        print(f"Error in learn_day: {e}")
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/memory")
async def get_memory():
    """Get memory statistics using the service layer"""
    try:
        # Use service to get statistics
        stats = await memory_service.get_statistics()
        
        # Add autonomous learning status
        learning_status = learning_agent.get_learning_status()
        stats['autonomous_learning'] = learning_status
        
        return stats
        
    except Exception as e:
        import traceback
        print(f"Error in get_memory: {e}")
        print(traceback.format_exc())
        return {'totalDays': 0, 'patterns': [], 'trends': [], 'insights': []}

@app.get("/api/learning/status")
async def get_learning_status():
    """Get status of learning system"""
    return learning_agent.get_learning_status()

@app.post("/api/learning/retrain")
async def force_retrain():
    """Force an immediate model retrain"""
    result = learning_agent.force_retrain()
    return result

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
