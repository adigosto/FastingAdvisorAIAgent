from datetime import datetime
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field

@dataclass
class Meal:
    protein: float
    carbs: float
    fats: float

@dataclass
class DailyLog:
    date: str
    fasting_hours: float
    meals: List[Meal]
    calories: float
    weight: float
    sleep_quality: int
    hunger_morning: int
    hunger_evening: int
    energy_level: int
    training_intensity: int
    weight_change: float

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> 'DailyLog':
        return DailyLog(
            date=data.get('date', datetime.now().strftime('%Y-%m-%d')),
            fasting_hours=float(data.get('fastingHours', 16)),
            meals=[Meal(**m) for m in data.get('meals', [])],
            calories=float(data.get('calories', 0.0) or 0.0),
            weight=float(data.get('weight', 0.0) or 0.0),
            sleep_quality=int(data.get('sleepQuality', 7) or 7),
            hunger_morning=int(data.get('hungerMorning', 5)),
            hunger_evening=int(data.get('hungerEvening', 5)),
            energy_level=int(data.get('energyLevel', 5)),
            training_intensity=int(data.get('trainingIntensity', 0)),
            weight_change=float(data.get('weightChange', 0))
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            'date': self.date,
            'fastingHours': self.fasting_hours,
            'meals': [{'protein': m.protein, 'carbs': m.carbs, 'fats': m.fats} for m in self.meals],
            'calories': self.calories,
            'weight': self.weight,
            'sleepQuality': self.sleep_quality,
            'hungerMorning': self.hunger_morning,
            'hungerEvening': self.hunger_evening,
            'energyLevel': self.energy_level,
            'trainingIntensity': self.training_intensity,
            'weightChange': self.weight_change
        }

@dataclass
class Recommendation:
    type: str # 'success', 'warning', 'action', 'info'
    title: str
    message: str
    reasoning: str
    confidence_score: float = 0.0  # 0-100, confidence in this recommendation
    is_automatic: bool = False  # True if confidence >= 70%, False if needs manual review
    explanation: Optional[str] = None  # Detailed explanation of why this recommendation was made
    supporting_data: Optional[Dict[str, Any]] = None  # Data that supports this recommendation

@dataclass
class DailyAnalysis:
    confidence: str  # 'low', 'medium', 'high'
    avg_energy_in_similar: float
    issues: List[str]
    recommendations: List[Recommendation]
    confidence_score: float = 0.0  # 0-100 numeric confidence score
    learningProgress: float = 0.0
    consistencyScore: float = 50.0
    metabolicScore: float = 50.0
    visualization_data: Optional[Dict[str, Any]] = None  # Data for charts/graphs
    explainability: Optional[Dict[str, Any]] = None  # Explanation of the analysis process
