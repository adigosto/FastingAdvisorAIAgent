import pandas as pd
import numpy as np
from sklearn.neighbors import NearestNeighbors
from typing import List, Tuple

class KNNAnalyzer:
    def __init__(self, memory_df: pd.DataFrame):
        self.memory = memory_df

    def update_memory(self, memory_df: pd.DataFrame):
        self.memory = memory_df

    def find_similar_days(self, fasting_hours: float, training_intensity: int, k: int = 5) -> pd.DataFrame:
        if len(self.memory) < 3:
            return pd.DataFrame()

        features = ['fastingHours', 'trainingIntensity']
        X = self.memory[features].values
        query = np.array([[fasting_hours, training_intensity]])

        n_neighbors = min(k, len(self.memory))
        nbrs = NearestNeighbors(n_neighbors=n_neighbors, algorithm='auto').fit(X)
        distances, indices = nbrs.kneighbors(query)
        
        return self.memory.iloc[indices[0]]

    def get_avg_energy(self, similar_days: pd.DataFrame) -> float:
        if similar_days.empty:
            return 5.0
        return float(similar_days['energyLevel'].mean())
