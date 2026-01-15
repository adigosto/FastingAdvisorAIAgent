"""
Data Transfer Objects (DTOs)
Handle conversion between domain entities and API responses.
"""
from typing import Dict, Any, List
from dataclasses import asdict
from ..domain.entities import DailyAnalysis, Recommendation


class AnalysisResponseDTO:
    """
    Converts DailyAnalysis domain entity to API response format.
    Maintains backward compatibility with existing frontend.
    """
    
    @staticmethod
    def from_domain(analysis: DailyAnalysis) -> Dict[str, Any]:
        """Convert DailyAnalysis to API response format"""
        result_dict = asdict(analysis)
        
        # Build analysis section
        analysis_data = {
            'confidence': result_dict.get('confidence', 'low'),
            'confidence_score': result_dict.get('confidence_score', 0.0),
            'avgEnergyInSimilar': result_dict.get('avg_energy_in_similar', 5.0),
            'issues': result_dict.get('issues', []),
            'similar_days_count': result_dict.get('explainability', {}).get('analysis_process', {}).get('step2_thinking', {}).get('similar_days_found', 0),
            'learningProgress': result_dict.get('learningProgress', 0.0),
            'consistencyScore': result_dict.get('consistencyScore', 50.0),
            'metabolicScore': result_dict.get('metabolicScore', 50.0),
            'visualization_data': result_dict.get('visualization_data'),
            'explainability': result_dict.get('explainability')
        }
        
        # Build recommendations section
        recommendations = []
        for rec in result_dict.get('recommendations', []):
            recommendations.append({
                'type': rec.get('type', 'info'),
                'title': rec.get('title', ''),
                'message': rec.get('message', ''),
                'reasoning': rec.get('reasoning', ''),
                'confidence_score': rec.get('confidence_score', 0.0),
                'is_automatic': rec.get('is_automatic', False),
                'explanation': rec.get('explanation'),
                'supporting_data': rec.get('supporting_data')
            })
        
        return {
            'analysis': analysis_data,
            'recommendations': recommendations
        }


class LearningResponseDTO:
    """
    Converts learning result to API response format.
    """
    
    @staticmethod
    def from_result(message: str, retrain_result: Dict[str, Any]) -> Dict[str, Any]:
        """Convert learning result to API response format"""
        return {
            'status': 'success',
            'message': message,
            'retraining': retrain_result
        }
