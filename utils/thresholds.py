PRODUCTION_THRESHOLDS = {
    "accuracy": {
        "excellent": 0.95,
        "good": 0.90,
        "warning": 0.85,
        "critical": 0.80
    },
    "f1_score": {
        "excellent": 0.90,
        "good": 0.85,
        "warning": 0.80,
        "critical": 0.75
    },
    "latency_p95": {
        "excellent": 100,  # ms
        "good": 250,
        "warning": 500,
        "critical": 1000
    },
    "latency_p99": {
        "excellent": 200,  # ms
        "good": 500,
        "warning": 1000,
        "critical": 2000
    },
    "memory_usage": {
        "excellent": 1024,  # MB
        "good": 2048,
        "warning": 4096,
        "critical": 8192
    },
    "error_rate": {
        "excellent": 0.001,  # 0.1%
        "good": 0.005,      # 0.5%
        "warning": 0.01,    # 1%
        "critical": 0.05    # 5%
    }
}

def get_status_color(metric_name, value):
    if metric_name not in PRODUCTION_THRESHOLDS:
        return "gray"

    thresholds = PRODUCTION_THRESHOLDS[metric_name]

    # For error rate, lower is better
    if metric_name == "error_rate":
        if value <= thresholds["excellent"]:
            return "green"
        elif value <= thresholds["good"]:
            return "lightgreen"
        elif value <= thresholds["warning"]:
            return "orange"
        else:
            return "red"

    # For latency and memory, lower is better
    elif metric_name in ["latency_p95", "latency_p99", "memory_usage"]:
        if value <= thresholds["excellent"]:
            return "green"
        elif value <= thresholds["good"]:
            return "lightgreen"
        elif value <= thresholds["warning"]:
            return "orange"
        else:
            return "red"

    # For accuracy and f1, higher is better
    else:
        if value >= thresholds["excellent"]:
            return "green"
        elif value >= thresholds["good"]:
            return "lightgreen"
        elif value >= thresholds["warning"]:
            return "orange"
        else:
            return "red"

def get_status_text(metric_name, value):
    color = get_status_color(metric_name, value)
    status_map = {
        "green": "✅ Production Ready",
        "lightgreen": "🟡 Good",
        "orange": "⚠️ Needs Attention",
        "red": "🔴 Critical Issue"
    }
    return status_map.get(color, "❓ Unknown")