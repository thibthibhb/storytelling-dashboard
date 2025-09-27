# 📊 Model Evaluation Dashboard

A comprehensive Streamlit dashboard for evaluating ML model performance and production readiness.

## 🚀 Features

### 📈 Accuracy & F1 Metrics
- Performance trends over time
- Accuracy, F1, Precision, Recall tracking
- Production readiness thresholds
- Historical performance comparison

### ⚡ Latency Analysis
- P50, P95, P99 latency monitoring
- Hourly latency heatmaps
- Real-time performance tracking
- SLA compliance monitoring

### 💾 Memory Management
- Average and peak memory usage
- Memory efficiency analysis
- Usage distribution visualization
- Resource optimization insights

### 🛡️ Robustness & Reliability
- Error rate monitoring
- Timeout tracking
- SLA compliance dashboard
- Uptime analysis

## 🎯 Production Readiness Indicators

The dashboard uses a traffic light system:
- 🟢 **Green**: Production ready
- 🟡 **Yellow**: Needs attention
- 🔴 **Red**: Critical issues

### Thresholds
- **Accuracy**: >95% excellent, >90% good, >85% warning
- **Latency P95**: <100ms excellent, <250ms good, <500ms warning
- **Error Rate**: <0.1% excellent, <0.5% good, <1% warning
- **Memory Usage**: <1GB excellent, <2GB good, <4GB warning

## 🏃‍♂️ Quick Start

### Prerequisites
- Python 3.8+
- pip

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd storytelling-dashboard
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Generate sample data:
```bash
python utils/data_generator.py
```

4. Run the dashboard:
```bash
streamlit run app.py
```

5. Open your browser to `http://localhost:8501`

## 📁 Project Structure

```
storytelling-dashboard/
├── app.py                 # Main Streamlit application
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── .streamlit/
│   └── config.toml       # Streamlit configuration
├── data/
│   ├── sample_metrics.csv    # Generated sample data
│   └── latency_details.csv   # Detailed latency data
└── utils/
    ├── __init__.py
    ├── data_generator.py     # Sample data generation
    └── thresholds.py         # Production thresholds
```

## 📊 Data Format

### Metrics Data (`sample_metrics.csv`)
```csv
date,model,accuracy,f1_score,precision,recall,latency_p50,latency_p95,latency_p99,memory_avg,memory_peak,error_rate,timeout_rate,throughput,requests_total
```

### Latency Data (`latency_details.csv`)
```csv
timestamp,model,latency_p50,latency_p95,latency_p99,requests_per_hour
```

## 🎨 Customization

### Adding New Models
1. Update the data generator in `utils/data_generator.py`
2. Add model-specific performance characteristics
3. Regenerate sample data

### Modifying Thresholds
Edit `utils/thresholds.py` to adjust production readiness criteria:

```python
PRODUCTION_THRESHOLDS = {
    "accuracy": {
        "excellent": 0.95,
        "good": 0.90,
        "warning": 0.85,
        "critical": 0.80
    }
    # ... other metrics
}
```

### Custom Visualizations
The dashboard uses Plotly for interactive charts. Modify `app.py` to add new visualizations or metrics.

## 🎯 Demo Script for Stakeholders

### Key Talking Points

1. **Executive Summary** (30 seconds)
   - "This dashboard provides real-time visibility into our ML model performance"
   - "Traffic light system shows production readiness at a glance"

2. **Production Readiness** (1 minute)
   - Navigate to Overall Status section
   - Highlight green/yellow/red indicators
   - Explain what each metric means for business

3. **Performance Deep Dive** (2 minutes)
   - **Accuracy Tab**: "Our models maintain 92%+ accuracy"
   - **Latency Tab**: "Sub-200ms response times for 95% of requests"
   - **Memory Tab**: "Efficient resource utilization"
   - **Robustness Tab**: "99.5%+ uptime with error monitoring"

4. **Decision Making** (1 minute)
   - Show SLA compliance section
   - Demonstrate filtering by date range
   - Explain how to identify issues before they impact users

### Demo Flow
1. Start with overall dashboard view
2. Select different models to compare
3. Navigate through each tab methodically
4. End with SLA compliance summary

## 🔧 Deployment

### Local Development
```bash
streamlit run app.py
```

### Production Deployment

#### Option 1: Streamlit Cloud
1. Push to GitHub
2. Connect to Streamlit Cloud
3. Deploy with one click

#### Option 2: Docker
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "app.py"]
```

#### Option 3: Cloud Platforms
- Deploy to AWS EC2, Google Cloud Run, or Azure Container Instances
- Use the provided `requirements.txt` for dependencies

## 📈 Real Data Integration

To use with your actual evaluation data:

1. Replace sample data files in `/data/` directory
2. Ensure CSV format matches the expected schema
3. Update data loading logic in `app.py` if needed
4. Modify thresholds based on your model requirements

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License.

## 🎯 Interview Impact

This dashboard demonstrates:
- **Technical Skills**: Streamlit, Plotly, pandas, data visualization
- **Business Acumen**: Production readiness, SLA monitoring, stakeholder communication
- **System Thinking**: End-to-end ML evaluation pipeline
- **Communication**: Clear visual storytelling for technical and non-technical audiences

Perfect for showcasing your ability to translate complex ML metrics into actionable business insights!