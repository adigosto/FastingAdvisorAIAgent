"""
DEPRECATED: Autonomous Learning Module

This module has been replaced by backend.application.learning_agent.LearningAgent
which combines data saving and autonomous retraining into a single unified component.

Automatically retrains models when sufficient new data is available.
"""
import asyncio
from typing import Dict, Any, Optional, Union
from datetime import datetime, timedelta
from ..infrastructure.repositories import JsonMemoryRepository, SQLiteMemoryRepository
from ..infrastructure.ml import KNNAnalyzer
from ..domain.rules import RuleEngine


class AutonomousLearner:
    """
    Autonomous learning module that automatically retrains models
    when new data becomes available.
    """
    
    def __init__(self, repository: Union[JsonMemoryRepository, SQLiteMemoryRepository],
                 retrain_threshold: int = 5,  # Retrain after 5 new entries
                 min_data_points: int = 10):  # Minimum data points needed
        self.repository = repository
        self.retrain_threshold = retrain_threshold
        self.min_data_points = min_data_points
        self.last_retrain_count = 0
        self.last_retrain_date = None
        self.ml_analyzer: Optional[KNNAnalyzer] = None
        self._initialize_analyzer()
    
    def _initialize_analyzer(self):
        """Initialize the ML analyzer with current data"""
        memory_df = self.repository.load_all()
        self.ml_analyzer = KNNAnalyzer(memory_df)
        self.last_retrain_count = len(memory_df) if not memory_df.empty else 0
    
    async def check_and_retrain(self) -> Dict[str, Any]:
        """
        Check if retraining is needed and perform it if conditions are met.
        Returns status information about the retraining process.
        """
        memory_df = self.repository.load_all()
        current_count = len(memory_df) if not memory_df.empty else 0
        
        # Check if we have enough data
        if current_count < self.min_data_points:
            return {
                'retrained': False,
                'reason': 'insufficient_data',
                'current_count': current_count,
                'required_count': self.min_data_points,
                'message': f'Potrebno je najmanje {self.min_data_points} unosa za retreniranje. Trenutno: {current_count}'
            }
        
        # Check if enough new data has been added since last retrain
        new_entries = current_count - self.last_retrain_count
        
        if new_entries >= self.retrain_threshold:
            # Perform retraining
            self.ml_analyzer.update_memory(memory_df)
            self.last_retrain_count = current_count
            self.last_retrain_date = datetime.now()
            
            # Calculate model quality metrics
            metrics = self._calculate_model_quality(memory_df)
            
            return {
                'retrained': True,
                'reason': 'threshold_reached',
                'new_entries': new_entries,
                'total_entries': current_count,
                'retrain_date': self.last_retrain_date.isoformat(),
                'metrics': metrics,
                'message': f'Model je retreniran sa {new_entries} novih unosa. Ukupno: {current_count}'
            }
        
        return {
            'retrained': False,
            'reason': 'threshold_not_reached',
            'new_entries': new_entries,
            'required_new_entries': self.retrain_threshold,
            'current_count': current_count,
            'message': f'Potrebno je još {self.retrain_threshold - new_entries} novih unosa za retreniranje.'
        }
    
    def _calculate_model_quality(self, memory_df) -> Dict[str, Any]:
        """Calculate quality metrics for the retrained model"""
        if memory_df.empty or len(memory_df) < 3:
            return {
                'data_quality': 'low',
                'coverage': 0.0,
                'diversity': 0.0
            }
        
        # Coverage: How many different fasting hours and training intensities we have
        unique_fasting = memory_df['fastingHours'].nunique()
        unique_training = memory_df['trainingIntensity'].nunique()
        coverage = min(100, ((unique_fasting * unique_training) / 50) * 100)
        
        # Diversity: Variance in key metrics (higher variance = more diverse data)
        energy_variance = memory_df['energyLevel'].var()
        reward_variance = memory_df['reward'].var()
        diversity = min(100, ((energy_variance + reward_variance) / 20) * 100)
        
        # Overall data quality
        if coverage >= 70 and diversity >= 50:
            quality = 'high'
        elif coverage >= 40 and diversity >= 30:
            quality = 'medium'
        else:
            quality = 'low'
        
        return {
            'data_quality': quality,
            'coverage': float(coverage),
            'diversity': float(diversity),
            'unique_fasting_hours': int(unique_fasting),
            'unique_training_levels': int(unique_training),
            'total_entries': len(memory_df)
        }
    
    async def continuous_learning_loop(self, check_interval_seconds: int = 3600):
        """
        Continuously check for new data and retrain when needed.
        This runs in the background.
        """
        while True:
            try:
                result = await self.check_and_retrain()
                if result['retrained']:
                    print(f"[Autonomous Learner] {result['message']}")
                    print(f"[Autonomous Learner] Model quality: {result['metrics']}")
                await asyncio.sleep(check_interval_seconds)
            except Exception as e:
                print(f"[Autonomous Learner] Error in learning loop: {e}")
                await asyncio.sleep(check_interval_seconds)
    
    def get_learning_status(self) -> Dict[str, Any]:
        """Get current status of the autonomous learning system"""
        memory_df = self.repository.load_all()
        current_count = len(memory_df) if not memory_df.empty else 0
        new_entries = current_count - self.last_retrain_count
        
        return {
            'total_entries': current_count,
            'last_retrain_count': self.last_retrain_count,
            'new_entries_since_retrain': new_entries,
            'entries_until_next_retrain': max(0, self.retrain_threshold - new_entries),
            'last_retrain_date': self.last_retrain_date.isoformat() if self.last_retrain_date else None,
            'retrain_threshold': self.retrain_threshold,
            'min_data_points': self.min_data_points,
            'ready_for_retrain': new_entries >= self.retrain_threshold and current_count >= self.min_data_points
        }
    
    def force_retrain(self) -> Dict[str, Any]:
        """Force an immediate retrain regardless of thresholds"""
        memory_df = self.repository.load_all()
        if len(memory_df) < self.min_data_points:
            return {
                'retrained': False,
                'reason': 'insufficient_data',
                'message': f'Nedovoljno podataka za retreniranje. Potrebno: {self.min_data_points}, Dostupno: {len(memory_df)}'
            }
        
        self.ml_analyzer.update_memory(memory_df)
        self.last_retrain_count = len(memory_df)
        self.last_retrain_date = datetime.now()
        metrics = self._calculate_model_quality(memory_df)
        
        return {
            'retrained': True,
            'reason': 'forced',
            'total_entries': len(memory_df),
            'retrain_date': self.last_retrain_date.isoformat(),
            'metrics': metrics,
            'message': 'Model je uspješno retreniran.'
        }
