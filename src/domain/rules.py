from typing import List, Dict, Any, Optional
from .entities import DailyLog, Recommendation

# Confidence thresholds
AUTOMATIC_THRESHOLD = 70.0  # Recommendations with confidence >= 70% are automatic
MANUAL_REVIEW_THRESHOLD = 70.0  # Below this threshold requires manual review

class RuleEngine:
    @staticmethod
    def analyze_issues(log: DailyLog) -> List[str]:
        issues = []
        if log.hunger_morning > 7:
            issues.append('high_morning_hunger')
        if log.hunger_evening > 7:
            issues.append('high_evening_hunger')
        if log.energy_level < 4:
            issues.append('low_energy')
        if log.sleep_quality < 5:
            issues.append('poor_sleep')
        if log.training_intensity > 7 and log.calories < 1500 and log.calories > 0:
            issues.append('undereating_training')
        return issues

    @staticmethod
    def generate_recommendations(log: DailyLog, issues: List[str], avg_energy: float, 
                                 similar_days_count: int = 0, confidence_score: float = 50.0) -> List[Recommendation]:
        recs = []

        # Calculate base confidence for recommendations based on data quality
        base_confidence = min(100, confidence_score + (similar_days_count * 5))

        # Hunger Analysis
        if 'high_morning_hunger' in issues:
            confidence = min(95, base_confidence + 15)  # High confidence for clear issues
            recs.append(Recommendation(
                type='action',
                title='Skrati post',
                message=f"Jutarnja glad je visoka ({log.hunger_morning}/10). Predlažem skraćivanje posta na {log.fasting_hours - 2} sati.",
                reasoning='Prevelika glad može dovesti do prejedanja i pada energije.',
                confidence_score=confidence,
                is_automatic=confidence >= AUTOMATIC_THRESHOLD,
                explanation=f"Jutarnja glad od {log.hunger_morning}/10 prelazi prag od 7/10. Ovo ukazuje na to da je post predug za tvoj trenutni metabolizam.",
                supporting_data={
                    'hunger_morning': log.hunger_morning,
                    'current_fasting_hours': log.fasting_hours,
                    'suggested_fasting_hours': max(12, log.fasting_hours - 2)
                }
            ))

        if 'high_evening_hunger' in issues:
            confidence = min(95, base_confidence + 15)
            recs.append(Recommendation(
                type='action',
                title='Povećaj proteine/masti',
                message='Večernja glad je visoka. Povećaj proteine ili zdrave masti u posljednjem obroku.',
                reasoning='Proteini i masti duže zasićuju i stabilizuju šećer u krvi.',
                confidence_score=confidence,
                is_automatic=confidence >= AUTOMATIC_THRESHOLD,
                explanation=f"Večernja glad od {log.hunger_evening}/10 može biti uzrokovana nedovoljnim unosom proteina ili masti u zadnjem obroku.",
                supporting_data={
                    'hunger_evening': log.hunger_evening,
                    'current_meals': len(log.meals)
                }
            ))

        # Energy Analysis
        if 'low_energy' in issues:
            if log.training_intensity > 5:
                confidence = min(90, base_confidence + 20)
                recs.append(Recommendation(
                    type='action',
                    title='Povećaj ugljikohidrate',
                    message='Niska energija na dan sa treningom. Dodaj 30-50g UH u prvi obrok.',
                    reasoning='Intenzivan trening zahtijeva više glikogena za performanse.',
                    confidence_score=confidence,
                    is_automatic=confidence >= AUTOMATIC_THRESHOLD,
                    explanation=f"Energija od {log.energy_level}/10 uz trening intenziteta {log.training_intensity}/10 ukazuje na nedostatak glikogena.",
                    supporting_data={
                        'energy_level': log.energy_level,
                        'training_intensity': log.training_intensity,
                        'calories': log.calories
                    }
                ))
            else:
                confidence = min(85, base_confidence + 10)
                recs.append(Recommendation(
                    type='action',
                    title='Razmotri kraći post',
                    message='Niska energija bez treninga može značiti previše dug post ili malo kalorija.',
                    reasoning='Tijelo možda nema dovoljno resursa za osnovne funkcije.',
                    confidence_score=confidence,
                    is_automatic=confidence >= AUTOMATIC_THRESHOLD,
                    explanation=f"Energija od {log.energy_level}/10 bez treninga može biti posljedica predugog posta ({log.fasting_hours}h) ili nedovoljnog unosa kalorija ({log.calories} kcal).",
                    supporting_data={
                        'energy_level': log.energy_level,
                        'fasting_hours': log.fasting_hours,
                        'calories': log.calories
                    }
                ))

        # Sleep Analysis
        if 'poor_sleep' in issues:
            confidence = min(95, base_confidence + 20)
            recs.append(Recommendation(
                type='action',
                title='Prioritet: San',
                message='Loš san drastično utiče na glad i energiju. Pokušaj zadnji obrok jesti 3h prije spavanja.',
                reasoning='Nedostatak sna povećava grelin (hormon gladi).',
                confidence_score=confidence,
                is_automatic=confidence >= AUTOMATIC_THRESHOLD,
                explanation=f"Kvalitet sna od {log.sleep_quality}/10 je ispod optimalnog (5/10). Loš san direktno utiče na hormone gladi i energiju.",
                supporting_data={
                    'sleep_quality': log.sleep_quality,
                    'energy_level': log.energy_level
                }
            ))

        # Undereating Analysis
        if 'undereating_training' in issues:
            confidence = min(95, base_confidence + 25)
            recs.append(Recommendation(
                type='warning',
                title='Povećaj unos kalorija',
                message=f"Unio si samo {log.calories} kcal na dan teškog treninga. Ovo usporava metabolizam.",
                reasoning='Prenizak unos kalorija uz trening diže kortizol i troši mišiće.',
                confidence_score=confidence,
                is_automatic=confidence >= AUTOMATIC_THRESHOLD,
                explanation=f"Na dan treninga intenziteta {log.training_intensity}/10 unio si samo {log.calories} kcal, što je nedovoljno za održavanje metabolizma i mišićne mase.",
                supporting_data={
                    'calories': log.calories,
                    'training_intensity': log.training_intensity,
                    'recommended_min_calories': 1500
                }
            ))

        # Positive Reinforcement
        if avg_energy > 6 and not issues:
            confidence = min(90, base_confidence + 10)
            recs.append(Recommendation(
                type='success',
                title='Nastavi ovako!',
                message=f"Slični dani su imali prosječnu energiju {avg_energy:.1f}/10. Trenutni pristup funkcionira dobro.",
                reasoning='Podaci pokazuju pozitivan trend.',
                confidence_score=confidence,
                is_automatic=confidence >= AUTOMATIC_THRESHOLD,
                explanation=f"Analiza {similar_days_count} sličnih dana pokazuje prosječnu energiju od {avg_energy:.1f}/10, što ukazuje na dobar balans posta i ishrane.",
                supporting_data={
                    'avg_energy': avg_energy,
                    'similar_days_count': similar_days_count,
                    'current_energy': log.energy_level
                }
            ))

        return recs

    @staticmethod
    def calculate_reward(log: DailyLog) -> float:
        reward = 0
        reward += log.energy_level * 2
        reward -= max(0, log.hunger_morning - 7) * 3
        reward -= max(0, log.hunger_evening - 7) * 3
        
        if log.sleep_quality < 5 and log.energy_level < 5:
            reward -= 2
            
        if log.training_intensity > 5 and log.energy_level > 6:
            reward += 5
            
        if log.training_intensity > 7 and log.calories < 1500 and log.calories > 0:
            reward -= 5 
            
        reward += log.weight_change * -2
        return reward

    @staticmethod
    def calculate_advanced_metrics(memory_df: any) -> dict:
        if memory_df.empty:
            return {
                'learning_progress': 0,
                'consistency_score': 50,
                'metabolic_score': 50
            }
        
        # Learning Progress: based on 21 days
        learning_progress = min(100, (len(memory_df) / 21) * 100)
        
        # Consistency: based on last 7 rewards
        recent_days = memory_df.tail(7)
        if len(recent_days) >= 3:
            std = recent_days['reward'].std()
            consistency = max(0, 100 - (std * 8))
        else:
            consistency = 50

        # Metabolic Score: fasting vs energy correlation
        if len(memory_df) > 5:
            corr = memory_df[['fastingHours', 'energyLevel']].corr().iloc[0, 1]
            metabolic = 50 + (corr * 50)
        else:
            metabolic = 50
            
        return {
            'learning_progress': float(learning_progress),
            'consistency_score': float(consistency),
            'metabolic_score': float(metabolic)
        }

    @staticmethod
    def discover_insights(memory_df: any) -> list:
        if len(memory_df) < 5:
            return []
            
        insights = []
        
        # 1. Best fasting window
        best_fast = memory_df.groupby('fastingHours')['reward'].mean().idxmax()
        insights.append({
            'title': 'Optimalan prozor posta',
            'content': f'Tvoji podaci pokazuju da se najbolje osjećaš uz post od {best_fast}h.',
            'type': 'primary'
        })
        
        # 2. Training impact
        train_rewards = memory_df[memory_df['trainingIntensity'] > 5]['reward'].mean()
        rest_rewards = memory_df[memory_df['trainingIntensity'] <= 5]['reward'].mean()
        if train_rewards > rest_rewards:
            insights.append({
                'title': 'Uticaj treninga',
                'content': 'Dani sa treningom imaju bolji profil energije i raspoloženja.',
                'type': 'success'
            })
            
        return insights
    
    @staticmethod
    def calculate_confidence_score(similar_days_count: int, memory_size: int, issues_count: int) -> float:
        """
        Calculate overall confidence score (0-100) for the analysis.
        Higher confidence when:
        - More similar days found
        - More data in memory
        - Fewer issues detected (clearer patterns)
        """
        # Base confidence from similar days (max 50 points)
        similar_days_score = min(50, similar_days_count * 10)
        
        # Memory size contribution (max 20 points)
        memory_score = min(20, (memory_size / 21) * 20)
        
        # Issue clarity (max 30 points) - fewer issues = clearer pattern
        if issues_count == 0:
            clarity_score = 30
        elif issues_count == 1:
            clarity_score = 20
        elif issues_count == 2:
            clarity_score = 10
        else:
            clarity_score = 0
        
        total_confidence = similar_days_score + memory_score + clarity_score
        return min(100, max(0, total_confidence))
    
    @staticmethod
    def generate_explainability(log: DailyLog, similar_days_count: int, avg_energy: float, 
                                issues: List[str], confidence_score: float, memory_size: int) -> Dict[str, Any]:
        """
        Generate explainability data for the analysis.
        This helps users understand how the agent arrived at its recommendations.
        """
        return {
            'analysis_process': {
                'step1_sensing': {
                    'description': 'Prikupljanje podataka o današnjem danu',
                    'data_collected': {
                        'fasting_hours': log.fasting_hours,
                        'energy_level': log.energy_level,
                        'hunger_morning': log.hunger_morning,
                        'hunger_evening': log.hunger_evening,
                        'training_intensity': log.training_intensity,
                        'sleep_quality': log.sleep_quality
                    }
                },
                'step2_thinking': {
                    'description': 'Pronalaženje sličnih dana u memoriji i analiza obrazaca',
                    'similar_days_found': similar_days_count,
                    'avg_energy_in_similar': avg_energy,
                    'memory_size': memory_size,
                    'issues_detected': issues,
                    'confidence_calculation': {
                        'similar_days_contribution': min(50, similar_days_count * 10),
                        'memory_size_contribution': min(20, (memory_size / 21) * 20),
                        'clarity_contribution': 30 if len(issues) == 0 else (20 if len(issues) == 1 else (10 if len(issues) == 2 else 0)),
                        'total_confidence': confidence_score
                    }
                },
                'step3_acting': {
                    'description': 'Generisanje preporuka na osnovu analize',
                    'recommendation_count': len(issues) + (1 if avg_energy > 6 and not issues else 0),
                    'automatic_recommendations': confidence_score >= AUTOMATIC_THRESHOLD
                }
            },
            'confidence_breakdown': {
                'overall_confidence': confidence_score,
                'is_automatic': confidence_score >= AUTOMATIC_THRESHOLD,
                'requires_manual_review': confidence_score < AUTOMATIC_THRESHOLD,
                'factors': {
                    'data_quality': 'high' if similar_days_count >= 3 else 'medium' if similar_days_count > 0 else 'low',
                    'pattern_clarity': 'clear' if len(issues) <= 1 else 'moderate' if len(issues) == 2 else 'unclear',
                    'learning_stage': 'mature' if memory_size >= 21 else 'learning' if memory_size >= 7 else 'initial'
                }
            },
            'key_insights': {
                'similar_days_analysis': f"Pronađeno {similar_days_count} sličnih dana sa prosječnom energijom {avg_energy:.1f}/10",
                'current_vs_average': f"Tvoja energija danas: {log.energy_level}/10 vs prosjek sličnih dana: {avg_energy:.1f}/10",
                'pattern_detection': 'Jasni obrasci detektovani' if len(issues) <= 1 else 'Višestruki faktori utiču na rezultat'
            }
        }
    
    @staticmethod
    def generate_visualization_data(log: DailyLog, memory_df: Any, similar_days: Any) -> Dict[str, Any]:
        """
        Generate data for visualizations (charts, graphs, etc.)
        """
        if memory_df.empty:
            return {
                'energy_trend': [],
                'hunger_trend': [],
                'fasting_hours_distribution': [],
                'reward_timeline': []
            }
        
        # Energy trend (last 14 days)
        recent_days = memory_df.tail(14)
        energy_trend = [
            {'date': row['date'], 'energy': float(row['energyLevel'])}
            for _, row in recent_days.iterrows()
        ]
        
        # Hunger trend
        hunger_trend = [
            {
                'date': row['date'],
                'morning': float(row['hungerMorning']),
                'evening': float(row['hungerEvening'])
            }
            for _, row in recent_days.iterrows()
        ]
        
        # Fasting hours distribution
        fasting_dist = memory_df.groupby('fastingHours')['reward'].mean().reset_index()
        fasting_distribution = [
            {'fasting_hours': float(row['fastingHours']), 'avg_reward': float(row['reward'])}
            for _, row in fasting_dist.iterrows()
        ]
        
        # Reward timeline
        reward_timeline = [
            {'date': row['date'], 'reward': float(row['reward'])}
            for _, row in recent_days.iterrows()
        ]
        
        # Similar days comparison
        similar_comparison = []
        if not similar_days.empty:
            similar_comparison = [
                {
                    'date': row['date'],
                    'fasting_hours': float(row['fastingHours']),
                    'energy': float(row['energyLevel']),
                    'reward': float(row['reward'])
                }
                for _, row in similar_days.iterrows()
            ]
        
        return {
            'energy_trend': energy_trend,
            'hunger_trend': hunger_trend,
            'fasting_hours_distribution': fasting_distribution,
            'reward_timeline': reward_timeline,
            'similar_days_comparison': similar_comparison,
            'current_day': {
                'date': log.date,
                'energy': log.energy_level,
                'fasting_hours': log.fasting_hours,
                'hunger_morning': log.hunger_morning,
                'hunger_evening': log.hunger_evening
            }
        }
