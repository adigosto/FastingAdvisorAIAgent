"""
Application Services Layer
Encapsulates business logic and orchestration, keeping Web layer thin.
"""
from typing import Dict, Any, Union
import pandas as pd
from ..domain.rules import RuleEngine
from ..infrastructure.repositories import JsonMemoryRepository, SQLiteMemoryRepository


class MemoryService:
    """
    Service for memory statistics and insights.
    Removes business logic from Web layer.
    """
    
    def __init__(self, repository: Union[JsonMemoryRepository, SQLiteMemoryRepository]):
        self.repository = repository
    
    async def get_statistics(self) -> Dict[str, Any]:
        """
        Get comprehensive memory statistics.
        Returns same format as original API for backward compatibility.
        """
        memory_df = self.repository.load_all()
        
        if memory_df.empty:
            return {
                'totalDays': 0,
                'patterns': [],
                'trends': [],
                'insights': [],
                'autonomous_learning': None
            }
        
        # Calculate patterns
        patterns = self._calculate_patterns(memory_df)
        
        # Calculate trends (last 50 entries)
        trends = self._calculate_trends(memory_df)
        
        # Discover insights
        insights = RuleEngine.discover_insights(memory_df)
        
        return {
            'totalDays': len(memory_df),
            'patterns': patterns,
            'trends': trends,
            'insights': insights
        }
    
    def _calculate_patterns(self, memory_df: pd.DataFrame) -> list:
        """Calculate patterns grouped by context"""
        # Add context column
        memory_df = memory_df.copy()
        memory_df['context'] = memory_df.apply(
            lambda row: f"{'Trening' if row['trainingIntensity'] > 0 else 'Odmor'} ({int(row['fastingHours'])}h post)", 
            axis=1
        )
        
        patterns = memory_df.groupby('context').agg({
            'reward': 'mean',
            'energyLevel': 'mean',
            'date': 'count'
        }).rename(columns={
            'date': 'count',
            'reward': 'avgReward',
            'energyLevel': 'avgEnergy'
        }).reset_index()
        
        return patterns.to_dict('records')
    
    def _calculate_trends(self, memory_df: pd.DataFrame) -> list:
        """Calculate trends from last 50 entries"""
        trends_df = memory_df.tail(50)[['date', 'reward', 'energyLevel']].copy()
        
        # Ensure proper data types
        trends_df['reward'] = trends_df['reward'].fillna(0).astype(float)
        trends_df['energyLevel'] = trends_df['energyLevel'].fillna(5).astype(int)
        trends_df['date'] = trends_df['date'].astype(str)
        
        return trends_df.to_dict('records')
