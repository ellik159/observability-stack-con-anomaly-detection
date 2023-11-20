import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import pickle
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
import requests
from prometheus_client import Gauge, Counter

# hack: this import order is a bit messy but works
from src.config import settings
from src.logger import logger

# TODO: maybe use a different algorithm? Isolation Forest works ok for now


class AnomalyDetector:
    """ML-based anomaly detection for metrics"""
    
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.last_training = None
        self.contamination = 0.1  # expected % of anomalies
        
        # metrics for anomaly detection results
        self.anomaly_score_gauge = Gauge(
            'anomaly_score',
            'Anomaly score for metric',
            ['metric_name']
        )
        
        self.anomalies_detected = Counter(
            'anomalies_detected_total',
            'Total anomalies detected',
            ['metric_name']
        )
    
    def fetch_prometheus_data(self, query: str, hours: int = 24) -> Optional[List[float]]:
        """Fetch metric data from Prometheus"""
        try:
            end_time = datetime.now()
            start_time = end_time - timedelta(hours=hours)
            
            # prometheus query API
            url = f"http://localhost:9090/api/v1/query_range"
            params = {
                'query': query,
                'start': start_time.timestamp(),
                'end': end_time.timestamp(),
                'step': '60s'  # 1 minute resolution
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            if data['status'] == 'success' and data['data']['result']:
                # extract values
                values = [float(v[1]) for v in data['data']['result'][0]['values']]
                return values
            
            return None
            
        except Exception as e:
            logger.error(f"Error fetching Prometheus data: {e}")
            return None
    
    def train_model(self, data: List[float]) -> bool:
        """Train the anomaly detection model"""
        try:
            if len(data) < 10:
                logger.warning("Not enough data to train model")
                return False
            
            # reshape data
            X = np.array(data).reshape(-1, 1)
            
            # normalize
            X_scaled = self.scaler.fit_transform(X)
            
            # train Isolation Forest
            self.model = IsolationForest(
                contamination=self.contamination,
                random_state=42,
                n_estimators=100
            )
            self.model.fit(X_scaled)
            
            self.last_training = datetime.now()
            logger.info(f"Model trained with {len(data)} samples")
            
            return True
            
        except Exception as e:
            logger.error(f"Error training model: {e}")
            return False
    
    def detect_anomaly(self, value: float, metric_name: str = 'default') -> Tuple[bool, float]:
        """Detect if a value is anomalous"""
        if self.model is None:
            logger.warning("Model not trained yet")
            return False, 0.0
        
        try:
            # prepare input
            X = np.array([[value]])
            X_scaled = self.scaler.transform(X)
            
            # predict (-1 = anomaly, 1 = normal)
            prediction = self.model.predict(X_scaled)[0]
            
            # get anomaly score (more negative = more anomalous)
            score = -self.model.score_samples(X_scaled)[0]
            
            # normalize score to 0-1 range
            normalized_score = min(max(score, 0), 1)
            
            is_anomaly = prediction == -1 or normalized_score > settings.ANOMALY_THRESHOLD
            
            # update metrics
            self.anomaly_score_gauge.labels(metric_name=metric_name).set(normalized_score)
            
            if is_anomaly:
                self.anomalies_detected.labels(metric_name=metric_name).inc()
                logger.warning(f"Anomaly detected in {metric_name}: value={value}, score={normalized_score:.3f}")
            
            return is_anomaly, normalized_score
            
        except Exception as e:
            logger.error(f"Error detecting anomaly: {e}")
            return False, 0.0
    
    def should_retrain(self) -> bool:
        """Check if model should be retrained"""
        if self.last_training is None:
            return True
        
        time_since_training = (datetime.now() - self.last_training).total_seconds()
        return time_since_training > settings.MODEL_UPDATE_INTERVAL
    
    def save_model(self, path: str = 'models/anomaly_model.pkl'):
        """Save trained model to disk"""
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, 'wb') as f:
                pickle.dump({
                    'model': self.model,
                    'scaler': self.scaler,
                    'last_training': self.last_training
                }, f)
            logger.info(f"Model saved to {path}")
        except Exception as e:
            logger.error(f"Error saving model: {e}")
    
    def load_model(self, path: str = 'models/anomaly_model.pkl'):
        """Load trained model from disk"""
        try:
            if not os.path.exists(path):
                return False
            
            with open(path, 'rb') as f:
                data = pickle.load(f)
                self.model = data['model']
                self.scaler = data['scaler']
                self.last_training = data['last_training']
            
            logger.info(f"Model loaded from {path}")
            return True
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            return False


# global detector instance
detector = AnomalyDetector()
