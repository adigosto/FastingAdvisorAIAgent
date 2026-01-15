"""
Quick test script to verify server can start
"""
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    print("Testing imports...")
    from backend.main import app
    print("[OK] Imports successful")
    
    print("\nTesting repository initialization...")
    from backend.infrastructure.repositories import SQLiteMemoryRepository
    repo = SQLiteMemoryRepository('backend/memory.db')
    print("[OK] Repository initialized")
    
    print("\nTesting runners initialization...")
    from backend.application.runners import AnalysisRunner, LearningRunner
    analysis_runner = AnalysisRunner(repo)
    learning_runner = LearningRunner(repo)
    print("[OK] Runners initialized")
    
    print("\nTesting autonomous learner initialization...")
    from backend.application.autonomous_learner import AutonomousLearner
    learner = AutonomousLearner(repo)
    print("[OK] Autonomous learner initialized")
    
    print("\n[OK] All components initialized successfully!")
    print("\nServer should be ready to start. Run: python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000")
    
except Exception as e:
    print(f"\n[ERROR] Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
