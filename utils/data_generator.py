import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

def generate_sample_metrics(days=7, models=["GPT-4", "Claude-3", "Llama-2"]):
    """Generate sample evaluation metrics for demo purposes"""

    data = []
    base_date = datetime.now() - timedelta(days=days)

    for model in models:
        for day in range(days):
            current_date = base_date + timedelta(days=day)

            # Generate base performance with some model-specific characteristics
            if model == "GPT-4":
                base_accuracy = 0.92
                base_latency = 150
                base_memory = 1800
            elif model == "Claude-3":
                base_accuracy = 0.89
                base_latency = 180
                base_memory = 1600
            else:  # Llama-2
                base_accuracy = 0.85
                base_latency = 120
                base_memory = 2200

            # Add daily variations
            daily_data = {
                'date': current_date.strftime('%Y-%m-%d'),
                'model': model,
                'accuracy': max(0, min(1, base_accuracy + np.random.normal(0, 0.02))),
                'f1_score': max(0, min(1, base_accuracy - 0.03 + np.random.normal(0, 0.02))),
                'precision': max(0, min(1, base_accuracy + np.random.normal(0, 0.015))),
                'recall': max(0, min(1, base_accuracy - 0.01 + np.random.normal(0, 0.015))),
                'latency_p50': max(50, base_latency * 0.7 + np.random.normal(0, 20)),
                'latency_p95': max(100, base_latency + np.random.normal(0, 30)),
                'latency_p99': max(150, base_latency * 1.5 + np.random.normal(0, 50)),
                'memory_avg': max(500, base_memory + np.random.normal(0, 200)),
                'memory_peak': max(800, base_memory * 1.3 + np.random.normal(0, 300)),
                'error_rate': max(0, min(0.1, 0.005 + np.random.exponential(0.003))),
                'timeout_rate': max(0, min(0.05, 0.002 + np.random.exponential(0.001))),
                'throughput': max(10, 100 + np.random.normal(0, 15)),
                'requests_total': random.randint(8000, 12000)
            }

            data.append(daily_data)

    return pd.DataFrame(data)

def generate_detailed_latency_data(model="GPT-4", hours=24):
    """Generate hourly latency data for detailed analysis"""

    data = []
    base_date = datetime.now() - timedelta(hours=hours)

    for hour in range(hours):
        current_time = base_date + timedelta(hours=hour)

        # Simulate daily patterns (higher latency during peak hours)
        hour_of_day = current_time.hour
        if 9 <= hour_of_day <= 17:  # Business hours
            latency_multiplier = 1.3
        elif 20 <= hour_of_day <= 23:  # Evening peak
            latency_multiplier = 1.1
        else:
            latency_multiplier = 0.8

        base_latency = 150 * latency_multiplier

        hourly_data = {
            'timestamp': current_time,
            'model': model,
            'latency_p50': max(50, base_latency * 0.7 + np.random.normal(0, 15)),
            'latency_p95': max(100, base_latency + np.random.normal(0, 25)),
            'latency_p99': max(150, base_latency * 1.4 + np.random.normal(0, 40)),
            'requests_per_hour': random.randint(800, 1500)
        }

        data.append(hourly_data)

    return pd.DataFrame(data)

def save_sample_data():
    """Generate and save sample data files"""

    # Generate main metrics
    metrics_df = generate_sample_metrics(days=14)
    metrics_df.to_csv('data/sample_metrics.csv', index=False)

    # Generate detailed latency data
    latency_df = generate_detailed_latency_data(hours=72)
    latency_df.to_csv('data/latency_details.csv', index=False)

    print("Sample data generated successfully!")
    print(f"Metrics data: {len(metrics_df)} rows")
    print(f"Latency data: {len(latency_df)} rows")

if __name__ == "__main__":
    save_sample_data()