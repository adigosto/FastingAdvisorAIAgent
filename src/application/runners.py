from typing import Dict, Any, Optional, Union
from ..core.interfaces import AgentRunner
from ..domain.entities import DailyLog, DailyAnalysis, Recommendation
from ..domain.rules import RuleEngine
from ..infrastructure.repositories import JsonMemoryRepository, SQLiteMemoryRepository
from ..infrastructure.ml import KNNAnalyzer

class AnalysisRunner(AgentRunner):
    """
    Runner for the 'Analyze' Agent Cycle:
    Sense: Input Data -> DailyLog
    Think: Find Similar Days + Check Rules -> Issues + Recommendations
    Act: Return formatted Analysis Result
    """
    def __init__(self, repository: Union[JsonMemoryRepository, SQLiteMemoryRepository]):
        self.repository = repository
        self.ml_analyzer = KNNAnalyzer(self.repository.load_all())
        self.current_input: Optional[Dict[str, Any]] = None

    def set_input(self, data: Dict[str, Any]):
        self.current_input = data

    async def run_cycle(self) -> DailyAnalysis:
        if not self.current_input:
             raise ValueError("No input provided to AnalysisRunner")

        # Refresh Memory Data
        memory_df = self.repository.load_all()
        self.ml_analyzer.update_memory(memory_df)

        # 1. SENSE
        log = DailyLog.from_dict(self.current_input)

        # 2. THINK
        # a. Memory Retrieval
        similar_days = self.ml_analyzer.find_similar_days(log.fasting_hours, log.training_intensity)
        avg_energy = self.ml_analyzer.get_avg_energy(similar_days)
        similar_days_count = len(similar_days)
        
        # Calculate confidence score
        confidence_score = RuleEngine.calculate_confidence_score(
            similar_days_count, len(memory_df), 0  # Issues count will be calculated next
        )
        
        confidence = 'high' if confidence_score >= 70 else 'medium' if confidence_score >= 40 else 'low'

        # b. Metrics Calculation
        metrics = RuleEngine.calculate_advanced_metrics(memory_df)

        # c. Rule-based Logic
        issues = RuleEngine.analyze_issues(log)
        
        # Recalculate confidence with actual issues count
        confidence_score = RuleEngine.calculate_confidence_score(
            similar_days_count, len(memory_df), len(issues)
        )
        confidence = 'high' if confidence_score >= 70 else 'medium' if confidence_score >= 40 else 'low'
        
        # 3. ACT - Generate Recommendations with confidence and explainability
        recommendations = RuleEngine.generate_recommendations(
            log, issues, avg_energy, similar_days_count, confidence_score
        )
        
        if confidence == 'low':
             recommendations.insert(0, Recommendation(
                 type='warning', 
                 title='Nedovoljno podataka', 
                 message='Nastavljam sa neutralnim preporukama dok ne skupim više informacija.',
                 reasoning='Malo sličnih dana u memoriji.',
                 confidence_score=confidence_score,
                 is_automatic=False,
                 explanation=f"Pronađeno je samo {similar_days_count} sličnih dana u memoriji od {len(memory_df)} ukupno. Potrebno je više podataka za preciznije preporuke."
             ))

        # Generate explainability data
        explainability = RuleEngine.generate_explainability(
            log, similar_days_count, avg_energy, issues, confidence_score, len(memory_df)
        )
        
        # Generate visualization data
        visualization_data = RuleEngine.generate_visualization_data(log, memory_df, similar_days)

        return DailyAnalysis(
            confidence=confidence,
            confidence_score=confidence_score,
            avg_energy_in_similar=avg_energy,
            issues=issues,
            recommendations=recommendations,
            learningProgress=metrics['learning_progress'],
            consistencyScore=metrics['consistency_score'],
            metabolicScore=metrics['metabolic_score'],
            visualization_data=visualization_data,
            explainability=explainability
        )

class LearningRunner(AgentRunner):
    """
    DEPRECATED: Use LearningAgent instead.
    
    This class has been replaced by backend.application.learning_agent.LearningAgent
    which combines learning and autonomous retraining into a single component.
    
    Runner for the 'Learn' Agent Cycle:
    Sense: Input Data
    Think: Calculate Reward
    Act: Save to Memory
    """
    def __init__(self, repository: Union[JsonMemoryRepository, SQLiteMemoryRepository]):
        self.repository = repository
        self.current_input: Optional[Dict[str, Any]] = None

    def set_input(self, data: Dict[str, Any]):
        self.current_input = data

    async def run_cycle(self) -> str:
        if not self.current_input:
             raise ValueError("No input provided to LearningRunner")

        # 1. SENSE
        log = DailyLog.from_dict(self.current_input)

        # 2. THINK
        reward = RuleEngine.calculate_reward(log)

        # 3. ACT / LEARN
        self.repository.save(log, reward)

        return f"Learned day: {log.date} with reward: {reward}"
