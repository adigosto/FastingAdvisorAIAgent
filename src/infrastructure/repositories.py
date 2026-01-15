import pandas as pd
import os
import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Any, Optional
from ..domain.entities import DailyLog

class JsonMemoryRepository:
    def __init__(self, file_path: str = 'data/raw/memory.json'):
        self.file_path = file_path
        self._ensure_file()

    def _ensure_file(self):
        # We handle file existence check lazily or on init.
        # But pandas read_json handles it gracefully if we wrap it.
        if not os.path.exists(self.file_path):
             # Initialize structure
             df = pd.DataFrame(columns=[
                'date', 'fastingHours', 'calories', 'weight', 'sleepQuality',
                'hungerMorning', 'hungerEvening', 
                'energyLevel', 'trainingIntensity', 'weightChange', 'reward'
            ])
             # Check if dir exists, if not create it (e.g. backend/)
             os.makedirs(os.path.dirname(self.file_path), exist_ok=True)
             df.to_json(self.file_path, orient='records', indent=2)

    def load_all(self) -> pd.DataFrame:
        try:
            if os.path.exists(self.file_path):
                 df = pd.read_json(self.file_path, orient='records')
                 if df.empty:
                     return self._get_empty_df()
                 return df
            return self._get_empty_df()
        except Exception as e:
            print(f"Error loading memory: {e}")
            return self._get_empty_df()

    def save(self, log: DailyLog, reward: float):
        data = log.to_dict()
        data['reward'] = reward
        
        new_row = pd.DataFrame([data])
        current_df = self.load_all()
        
        updated_df = pd.concat([current_df, new_row], ignore_index=True)
        try:
            updated_df.to_json(self.file_path, orient='records', indent=2)
        except Exception as e:
            print(f"Error saving memory: {e}")

    def _get_empty_df(self) -> pd.DataFrame:
        return pd.DataFrame(columns=[
            'date', 'fastingHours', 'calories', 'weight', 'sleepQuality',
            'hungerMorning', 'hungerEvening', 
            'energyLevel', 'trainingIntensity', 'weightChange', 'reward'
        ])


class SQLiteMemoryRepository:
    """SQLite-based memory repository that saves all entries without overwriting"""
    
    def __init__(self, db_path: str = 'data/processed/memory.db'):
        self.db_path = db_path
        self._ensure_db()
    
    def _ensure_db(self):
        """Create database and table if they don't exist"""
        os.makedirs(os.path.dirname(self.db_path) if os.path.dirname(self.db_path) else '.', exist_ok=True)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS daily_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                fastingHours REAL NOT NULL,
                calories REAL,
                weight REAL,
                sleepQuality INTEGER,
                hungerMorning INTEGER NOT NULL,
                hungerEvening INTEGER NOT NULL,
                energyLevel INTEGER NOT NULL,
                trainingIntensity INTEGER NOT NULL,
                weightChange REAL,
                reward REAL NOT NULL,
                meals TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_date ON daily_logs(date)
        ''')
        
        conn.commit()
        conn.close()
    
    def save(self, log: DailyLog, reward: float):
        """Save a day's data to the database"""
        data = log.to_dict()
        data['reward'] = reward
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        date = data.get('date', datetime.now().strftime('%Y-%m-%d'))
        meals_json = json.dumps(data.get('meals', []))
        
        try:
            cursor.execute('''
                INSERT INTO daily_logs (
                    date, fastingHours, calories, weight, sleepQuality,
                    hungerMorning, hungerEvening, energyLevel, trainingIntensity,
                    weightChange, reward, meals
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                date,
                float(data.get('fastingHours', 16)),
                float(data.get('calories', 0) or 0),
                float(data.get('weight', 0) or 0),
                int(data.get('sleepQuality', 7) or 7),
                int(data.get('hungerMorning', 5)),
                int(data.get('hungerEvening', 5)),
                int(data.get('energyLevel', 5)),
                int(data.get('trainingIntensity', 0)),
                float(data.get('weightChange', 0)),
                float(reward),
                meals_json
            ))
            
            conn.commit()
        except sqlite3.Error as e:
            print(f"Error saving to database: {e}")
            conn.rollback()
        finally:
            conn.close()
    
    def load_all(self) -> pd.DataFrame:
        """Load all records from database as pandas DataFrame"""
        try:
            conn = sqlite3.connect(self.db_path)
            
            df = pd.read_sql_query('''
                SELECT 
                    date, fastingHours, calories, weight, sleepQuality,
                    hungerMorning, hungerEvening, energyLevel, trainingIntensity,
                    weightChange, reward, meals
                FROM daily_logs
                ORDER BY date, created_at
            ''', conn)
            
            conn.close()
            
            if not df.empty and 'meals' in df.columns:
                df['meals'] = df['meals'].apply(
                    lambda x: json.loads(x) if x and x != 'null' else []
                )
            
            if not df.empty and 'date' in df.columns:
                df['date'] = df['date'].apply(self._normalize_date)
            
            return df if not df.empty else self._get_empty_df()
        except Exception as e:
            print(f"Error loading from database: {e}")
            return self._get_empty_df()
    
    def _normalize_date(self, date_val):
        """Normalize date to YYYY-MM-DD format"""
        if pd.isna(date_val):
            return datetime.now().strftime('%Y-%m-%d')
        
        if isinstance(date_val, str) and len(date_val) == 10 and date_val.count('-') == 2:
            return date_val
        
        if isinstance(date_val, (int, float)):
            try:
                if date_val > 1e11:
                    date_val = date_val / 1000
                return datetime.fromtimestamp(date_val).strftime('%Y-%m-%d')
            except:
                return datetime.now().strftime('%Y-%m-%d')
        
        try:
            return datetime.strptime(str(date_val), '%Y-%m-%d').strftime('%Y-%m-%d')
        except:
            return datetime.now().strftime('%Y-%m-%d')
    
    def _get_empty_df(self) -> pd.DataFrame:
        """Return empty DataFrame with correct columns"""
        return pd.DataFrame(columns=[
            'date', 'fastingHours', 'calories', 'weight', 'sleepQuality',
            'hungerMorning', 'hungerEvening', 
            'energyLevel', 'trainingIntensity', 'weightChange', 'reward', 'meals'
        ])
    
    def get_count(self) -> int:
        """Get total number of records"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('SELECT COUNT(*) FROM daily_logs')
            count = cursor.fetchone()[0]
            conn.close()
            return count
        except:
            return 0
