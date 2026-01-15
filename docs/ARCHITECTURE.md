# Fasting Advisor - Architecture Documentation

## Overview
The Fasting Advisor application has been refactored into a clean, layered architecture with autonomous learning capabilities.

## Architecture Layers

### 1. Domain Layer (`backend/domain/`)
Contains core business logic and entities:
- **entities.py**: Core data structures (DailyLog, Recommendation, DailyAnalysis)
- **rules.py**: Business rules, recommendation generation, confidence calculation, explainability

### 2. Application Layer (`backend/application/`)
Contains use cases and orchestration:
- **runners.py**: Agent runners (AnalysisRunner, LearningRunner) with tick/step methods
- **autonomous_learner.py**: Autonomous learning module with automatic model retraining

### 3. Infrastructure Layer (`backend/infrastructure/`)
Contains technical implementations:
- **repositories.py**: Data access (JsonMemoryRepository, SQLiteMemoryRepository)
- **ml.py**: ML models and analyzers (KNNAnalyzer)

### 4. Web Layer (`backend/web/` and `backend/main.py`)
Contains API endpoints and HTTP handling:
- **main.py**: FastAPI application with REST endpoints
- **web/main.py**: Alternative web implementation (if needed)

## Key Features

### 1. Continuous Agent Execution
- **Tick/Step Methods**: All runners implement `tick()` and `step()` methods for continuous execution
- **Usage**: 
  ```python
  result = await runner.step(input_data)  # Single step with input
  result = await runner.tick()  # Single step using current state
  ```

### 2. Autonomous Learning
- **Automatic Retraining**: Model retrains automatically when 5+ new entries are added
- **Status Endpoint**: `/api/learning/status` - Check learning system status
- **Force Retrain**: `/api/learning/retrain` - Manually trigger retraining
- **Quality Metrics**: Tracks data quality, coverage, and diversity

### 3. Explainability
- **Analysis Process**: Detailed explanation of Sense -> Think -> Act cycle
- **Confidence Breakdown**: Shows factors contributing to confidence score
- **Key Insights**: Highlights important patterns and comparisons
- **Recommendation Explanations**: Each recommendation includes detailed reasoning

### 4. Visualizations
- **Energy Trends**: Last 14 days energy levels
- **Hunger Trends**: Morning and evening hunger patterns
- **Fasting Distribution**: Distribution of fasting hours vs rewards
- **Reward Timeline**: Historical reward progression
- **Similar Days Comparison**: Comparison with similar historical days

### 5. Confidence Thresholds
- **Automatic Recommendations**: Confidence ≥ 70% → Automatic suggestion
- **Manual Review**: Confidence < 70% → Requires manual review
- **Confidence Calculation**: Based on:
  - Similar days found (max 50 points)
  - Memory size (max 20 points)
  - Pattern clarity (max 30 points)

## API Endpoints

### `/api/analyze` (POST)
Analyze a day's data and get recommendations.
- **Request**: DayData (fasting hours, meals, metrics, etc.)
- **Response**: Analysis with recommendations, explainability, and visualization data

### `/api/learn` (POST)
Save a day's data to memory and trigger autonomous learning check.
- **Request**: DayData
- **Response**: Success message + retraining status

### `/api/memory` (GET)
Get memory statistics, patterns, trends, and insights.
- **Response**: Total days, patterns, trends, insights, autonomous learning status

### `/api/learning/status` (GET)
Get status of autonomous learning system.
- **Response**: Retraining status, entry counts, thresholds

### `/api/learning/retrain` (POST)
Force an immediate model retrain.
- **Response**: Retraining result and metrics

## Data Flow

1. **Sense**: Input data → DailyLog entity
2. **Think**: 
   - Find similar days using KNN
   - Calculate confidence score
   - Identify issues using rules
   - Generate recommendations with confidence
3. **Act**: 
   - Return analysis with recommendations
   - Include explainability and visualization data
4. **Learn**: 
   - Save to repository
   - Check if retraining needed
   - Update ML models if threshold reached

## Confidence Scoring

Confidence is calculated on a 0-100 scale:
- **Similar Days** (0-50 points): More similar days = higher confidence
- **Memory Size** (0-20 points): More historical data = higher confidence
- **Pattern Clarity** (0-30 points): Fewer issues = clearer patterns

## Autonomous Learning

The autonomous learner:
- Monitors new entries added to memory
- Retrains models when threshold (5 new entries) is reached
- Calculates model quality metrics (coverage, diversity)
- Can run continuously in background or be triggered manually

## Future Enhancements

- Background task for continuous learning loop
- Advanced ML models (neural networks, gradient boosting)
- Real-time visualization updates
- Multi-user support with user-specific models
- Export/import of learning data
