import time
import random
from datetime import datetime
from typing import Dict, List

# TODO: refactor this module, getting a bit messy


def generate_random_latency() -> float:
    """Generate realistic API latency with occasional spikes"""
    base_latency = random.uniform(0.01, 0.1)
    # occasionally add spike (5% chance)
    if random.random() < 0.05:
        base_latency += random.uniform(0.5, 2.0)
    return base_latency


def simulate_error() -> bool:
    """Randomly simulate errors (5% rate)"""
    return random.random() < 0.05


def get_timestamp() -> int:
    """Get current timestamp in milliseconds"""
    return int(time.time() * 1000)


def format_duration(seconds: float) -> str:
    """Format duration in human readable format"""
    if seconds < 1:
        return f"{seconds*1000:.2f}ms"
    elif seconds < 60:
        return f"{seconds:.2f}s"
    else:
        minutes = int(seconds / 60)
        secs = seconds % 60
        return f"{minutes}m {secs:.1f}s"


# helper to generate test data
def generate_metric_data(count: int = 100) -> List[float]:
    """Generate sample metric data for testing"""
    data = []
    for i in range(count):
        # mostly normal values
        value = random.gauss(100, 10)
        # add occasional anomaly (10% chance)
        if random.random() < 0.1:
            value *= random.uniform(2, 5)
        data.append(max(0, value))
    return data


def calculate_moving_average(data: List[float], window: int = 5) -> List[float]:
    """Calculate simple moving average"""
    if len(data) < window:
        return data
    
    result = []
    for i in range(len(data)):
        if i < window - 1:
            result.append(data[i])
        else:
            avg = sum(data[i-window+1:i+1]) / window
            result.append(avg)
    return result


# old function, keeping for reference
# def old_calculation_method(data):
#     # this was slower but more accurate
#     pass
