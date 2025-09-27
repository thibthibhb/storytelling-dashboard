import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import json
import os
from utils.thresholds import get_status_color, get_status_text, PRODUCTION_THRESHOLDS

st.set_page_config(
    page_title="Model Evaluation Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

@st.cache_data
def load_data():
    """Load sample data for the dashboard"""
    try:
        metrics_df = pd.read_csv('data/sample_metrics.csv')
        latency_df = pd.read_csv('data/latency_details.csv')
        return metrics_df, latency_df
    except FileNotFoundError:
        st.error("Data files not found. Please run utils/data_generator.py first.")
        return None, None

def create_metric_card(title, value, threshold_key, format_str="{:.2f}"):
    """Create a metric card with status indicator"""
    color = get_status_color(threshold_key, value)
    status = get_status_text(threshold_key, value)

    col1, col2 = st.columns([3, 1])
    with col1:
        st.metric(title, format_str.format(value))
    with col2:
        st.markdown(f"<div style='background-color: {color}; padding: 5px; border-radius: 5px; text-align: center; color: white; font-weight: bold; margin-top: 10px;'>{status.split()[0]}</div>", unsafe_allow_html=True)

st.title("🤖 Model Evaluation Dashboard")
st.markdown("*Production Readiness Assessment for ML Models*")

metrics_df, latency_df = load_data()

if metrics_df is not None:
    with st.sidebar:
        st.header("Configuration")
        available_models = metrics_df['model'].unique()
        model_name = st.selectbox("Select Model", available_models)

        # Filter data for selected model
        model_data = metrics_df[metrics_df['model'] == model_name]

        # Date filtering
        min_date = pd.to_datetime(model_data['date']).min()
        max_date = pd.to_datetime(model_data['date']).max()
        date_range = st.date_input("Date Range", value=[min_date, max_date], min_value=min_date, max_value=max_date)

        if len(date_range) == 2:
            start_date, end_date = date_range
            model_data = model_data[
                (pd.to_datetime(model_data['date']) >= pd.to_datetime(start_date)) &
                (pd.to_datetime(model_data['date']) <= pd.to_datetime(end_date))
            ]

    # Overall Status
    latest_data = model_data.iloc[-1] if len(model_data) > 0 else None

    if latest_data is not None:
        st.subheader("📊 Overall Production Readiness")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            create_metric_card("Accuracy", latest_data['accuracy'], "accuracy", "{:.1%}")

        with col2:
            create_metric_card("F1 Score", latest_data['f1_score'], "f1_score", "{:.1%}")

        with col3:
            create_metric_card("P95 Latency", latest_data['latency_p95'], "latency_p95", "{:.0f}ms")

        with col4:
            create_metric_card("Error Rate", latest_data['error_rate'], "error_rate", "{:.2%}")

    tabs = st.tabs(["📈 Accuracy/F1", "⚡ Latency", "💾 Memory", "🛡️ Robustness"])

    with tabs[0]:
        st.header("Accuracy & F1 Score Metrics")

        if len(model_data) > 0:
            col1, col2 = st.columns(2)

            with col1:
                # Accuracy over time
                fig_accuracy = px.line(model_data, x='date', y=['accuracy', 'f1_score', 'precision', 'recall'],
                                     title="Model Performance Over Time",
                                     labels={'value': 'Score', 'date': 'Date'})

                # Add threshold lines
                fig_accuracy.add_hline(y=PRODUCTION_THRESHOLDS['accuracy']['good'],
                                     line_dash="dash", line_color="green",
                                     annotation_text="Good Threshold")
                fig_accuracy.add_hline(y=PRODUCTION_THRESHOLDS['accuracy']['warning'],
                                     line_dash="dash", line_color="orange",
                                     annotation_text="Warning Threshold")

                st.plotly_chart(fig_accuracy, use_container_width=True)

            with col2:
                # Latest metrics comparison
                latest = model_data.iloc[-1]
                metrics_comparison = pd.DataFrame({
                    'Metric': ['Accuracy', 'F1 Score', 'Precision', 'Recall'],
                    'Value': [latest['accuracy'], latest['f1_score'], latest['precision'], latest['recall']]
                })

                fig_bar = px.bar(metrics_comparison, x='Metric', y='Value',
                               title="Current Performance Metrics",
                               color='Value', color_continuous_scale='RdYlGn')
                fig_bar.update_layout(showlegend=False)
                st.plotly_chart(fig_bar, use_container_width=True)

            # Performance table
            st.subheader("📋 Detailed Performance History")
            display_data = model_data[['date', 'accuracy', 'f1_score', 'precision', 'recall']].copy()
            display_data['accuracy'] = display_data['accuracy'].apply(lambda x: f"{x:.1%}")
            display_data['f1_score'] = display_data['f1_score'].apply(lambda x: f"{x:.1%}")
            display_data['precision'] = display_data['precision'].apply(lambda x: f"{x:.1%}")
            display_data['recall'] = display_data['recall'].apply(lambda x: f"{x:.1%}")
            st.dataframe(display_data, use_container_width=True)

    with tabs[1]:
        st.header("Latency Performance")

        if len(model_data) > 0:
            col1, col2 = st.columns(2)

            with col1:
                # Latency trend over time
                fig_latency = go.Figure()

                fig_latency.add_trace(go.Scatter(
                    x=model_data['date'],
                    y=model_data['latency_p50'],
                    mode='lines+markers',
                    name='P50 Latency',
                    line=dict(color='blue')
                ))

                fig_latency.add_trace(go.Scatter(
                    x=model_data['date'],
                    y=model_data['latency_p95'],
                    mode='lines+markers',
                    name='P95 Latency',
                    line=dict(color='orange')
                ))

                fig_latency.add_trace(go.Scatter(
                    x=model_data['date'],
                    y=model_data['latency_p99'],
                    mode='lines+markers',
                    name='P99 Latency',
                    line=dict(color='red')
                ))

                # Add threshold lines
                fig_latency.add_hline(y=PRODUCTION_THRESHOLDS['latency_p95']['good'],
                                    line_dash="dash", line_color="green",
                                    annotation_text="P95 Good Threshold")
                fig_latency.add_hline(y=PRODUCTION_THRESHOLDS['latency_p95']['warning'],
                                    line_dash="dash", line_color="orange",
                                    annotation_text="P95 Warning Threshold")

                fig_latency.update_layout(
                    title="Latency Trends Over Time",
                    xaxis_title="Date",
                    yaxis_title="Latency (ms)",
                    hovermode='x unified'
                )

                st.plotly_chart(fig_latency, use_container_width=True)

            with col2:
                # Latency distribution for latest day
                latest = model_data.iloc[-1]
                latency_data = pd.DataFrame({
                    'Percentile': ['P50', 'P95', 'P99'],
                    'Latency (ms)': [latest['latency_p50'], latest['latency_p95'], latest['latency_p99']]
                })

                fig_bar_latency = px.bar(latency_data, x='Percentile', y='Latency (ms)',
                                       title="Current Latency Distribution",
                                       color='Latency (ms)', color_continuous_scale='Reds')
                fig_bar_latency.update_layout(showlegend=False)
                st.plotly_chart(fig_bar_latency, use_container_width=True)

            # Latency metrics
            st.subheader("📊 Latency Metrics")
            col1, col2, col3 = st.columns(3)

            with col1:
                create_metric_card("P50 Latency", latest['latency_p50'], "latency_p95", "{:.0f}ms")

            with col2:
                create_metric_card("P95 Latency", latest['latency_p95'], "latency_p95", "{:.0f}ms")

            with col3:
                create_metric_card("P99 Latency", latest['latency_p99'], "latency_p99", "{:.0f}ms")

            # Detailed latency data
            if latency_df is not None:
                st.subheader("🔍 Detailed Latency Analysis")

                # Filter latency data for selected model
                model_latency = latency_df[latency_df['model'] == model_name].copy()

                if len(model_latency) > 0:
                    model_latency['timestamp'] = pd.to_datetime(model_latency['timestamp'])

                    # Hourly latency heatmap
                    model_latency['hour'] = model_latency['timestamp'].dt.hour
                    model_latency['day'] = model_latency['timestamp'].dt.strftime('%Y-%m-%d')

                    hourly_avg = model_latency.groupby(['day', 'hour'])['latency_p95'].mean().reset_index()

                    if len(hourly_avg) > 0:
                        pivot_data = hourly_avg.pivot(index='day', columns='hour', values='latency_p95')

                        fig_heatmap = px.imshow(
                            pivot_data,
                            labels=dict(x="Hour of Day", y="Date", color="P95 Latency (ms)"),
                            title="Latency Heatmap by Hour",
                            color_continuous_scale="RdYlBu_r"
                        )

                        st.plotly_chart(fig_heatmap, use_container_width=True)

    with tabs[2]:
        st.header("Memory Usage")

        if len(model_data) > 0:
            col1, col2 = st.columns(2)

            with col1:
                # Memory usage over time
                fig_memory = go.Figure()

                fig_memory.add_trace(go.Scatter(
                    x=model_data['date'],
                    y=model_data['memory_avg'],
                    mode='lines+markers',
                    name='Average Memory',
                    line=dict(color='blue'),
                    fill='tonexty'
                ))

                fig_memory.add_trace(go.Scatter(
                    x=model_data['date'],
                    y=model_data['memory_peak'],
                    mode='lines+markers',
                    name='Peak Memory',
                    line=dict(color='red')
                ))

                # Add threshold line
                fig_memory.add_hline(y=PRODUCTION_THRESHOLDS['memory_usage']['good'],
                                   line_dash="dash", line_color="green",
                                   annotation_text="Good Threshold")
                fig_memory.add_hline(y=PRODUCTION_THRESHOLDS['memory_usage']['warning'],
                                   line_dash="dash", line_color="orange",
                                   annotation_text="Warning Threshold")

                fig_memory.update_layout(
                    title="Memory Usage Over Time",
                    xaxis_title="Date",
                    yaxis_title="Memory (MB)",
                    hovermode='x unified'
                )

                st.plotly_chart(fig_memory, use_container_width=True)

            with col2:
                # Memory efficiency metrics
                latest = model_data.iloc[-1]
                efficiency_ratio = latest['memory_avg'] / latest['memory_peak']

                memory_metrics = pd.DataFrame({
                    'Metric': ['Average Memory', 'Peak Memory', 'Memory Efficiency'],
                    'Value': [latest['memory_avg'], latest['memory_peak'], efficiency_ratio],
                    'Unit': ['MB', 'MB', 'Ratio']
                })

                fig_memory_bar = px.bar(memory_metrics[:2], x='Metric', y='Value',
                                      title="Current Memory Usage",
                                      color='Value', color_continuous_scale='Blues')
                fig_memory_bar.update_layout(showlegend=False)
                st.plotly_chart(fig_memory_bar, use_container_width=True)

            # Memory metrics cards
            st.subheader("💾 Memory Metrics")
            col1, col2, col3 = st.columns(3)

            with col1:
                create_metric_card("Average Memory", latest['memory_avg'], "memory_usage", "{:.0f}MB")

            with col2:
                create_metric_card("Peak Memory", latest['memory_peak'], "memory_usage", "{:.0f}MB")

            with col3:
                efficiency = latest['memory_avg'] / latest['memory_peak'] * 100
                st.metric("Memory Efficiency", f"{efficiency:.1f}%")

            # Memory usage distribution
            st.subheader("📊 Memory Usage Distribution")

            memory_ranges = []
            for _, row in model_data.iterrows():
                memory_ranges.append({
                    'date': row['date'],
                    'min_memory': row['memory_avg'] * 0.8,  # Simulated minimum
                    'avg_memory': row['memory_avg'],
                    'max_memory': row['memory_peak']
                })

            memory_df = pd.DataFrame(memory_ranges)

            fig_memory_range = go.Figure()

            fig_memory_range.add_trace(go.Scatter(
                x=memory_df['date'],
                y=memory_df['max_memory'],
                mode='lines',
                name='Peak',
                line=dict(color='rgba(255,0,0,0)'),
                showlegend=False
            ))

            fig_memory_range.add_trace(go.Scatter(
                x=memory_df['date'],
                y=memory_df['min_memory'],
                mode='lines',
                name='Range',
                line=dict(color='rgba(255,0,0,0)'),
                fill='tonexty',
                fillcolor='rgba(0,100,80,0.2)',
                showlegend=True
            ))

            fig_memory_range.add_trace(go.Scatter(
                x=memory_df['date'],
                y=memory_df['avg_memory'],
                mode='lines+markers',
                name='Average',
                line=dict(color='blue')
            ))

            fig_memory_range.update_layout(
                title="Memory Usage Range Over Time",
                xaxis_title="Date",
                yaxis_title="Memory (MB)"
            )

            st.plotly_chart(fig_memory_range, use_container_width=True)

    with tabs[3]:
        st.header("Robustness & Reliability")

        if len(model_data) > 0:
            col1, col2 = st.columns(2)

            with col1:
                # Error rate trends
                fig_errors = go.Figure()

                fig_errors.add_trace(go.Scatter(
                    x=model_data['date'],
                    y=model_data['error_rate'] * 100,
                    mode='lines+markers',
                    name='Error Rate',
                    line=dict(color='red'),
                    fill='tozeroy',
                    fillcolor='rgba(255,0,0,0.1)'
                ))

                fig_errors.add_trace(go.Scatter(
                    x=model_data['date'],
                    y=model_data['timeout_rate'] * 100,
                    mode='lines+markers',
                    name='Timeout Rate',
                    line=dict(color='orange')
                ))

                # Add threshold lines
                fig_errors.add_hline(y=PRODUCTION_THRESHOLDS['error_rate']['good'] * 100,
                                   line_dash="dash", line_color="green",
                                   annotation_text="Good Threshold")
                fig_errors.add_hline(y=PRODUCTION_THRESHOLDS['error_rate']['warning'] * 100,
                                   line_dash="dash", line_color="orange",
                                   annotation_text="Warning Threshold")

                fig_errors.update_layout(
                    title="Error & Timeout Rates Over Time",
                    xaxis_title="Date",
                    yaxis_title="Rate (%)",
                    hovermode='x unified'
                )

                st.plotly_chart(fig_errors, use_container_width=True)

            with col2:
                # Throughput vs Reliability
                fig_reliability = px.scatter(
                    model_data,
                    x='throughput',
                    y='error_rate',
                    size='requests_total',
                    color='date',
                    title="Throughput vs Error Rate",
                    labels={'throughput': 'Throughput (req/s)', 'error_rate': 'Error Rate'},
                    hover_data=['date']
                )

                st.plotly_chart(fig_reliability, use_container_width=True)

            # Reliability metrics
            st.subheader("🛡️ Reliability Metrics")
            col1, col2, col3, col4 = st.columns(4)

            latest = model_data.iloc[-1]

            with col1:
                create_metric_card("Error Rate", latest['error_rate'], "error_rate", "{:.2%}")

            with col2:
                create_metric_card("Timeout Rate", latest['timeout_rate'], "error_rate", "{:.2%}")

            with col3:
                uptime = (1 - latest['error_rate'] - latest['timeout_rate']) * 100
                st.metric("Uptime", f"{uptime:.2f}%")

            with col4:
                st.metric("Throughput", f"{latest['throughput']:.0f} req/s")

            # Failure analysis
            st.subheader("🔍 Failure Analysis")

            # Calculate reliability metrics
            avg_error_rate = model_data['error_rate'].mean()
            avg_timeout_rate = model_data['timeout_rate'].mean()
            total_uptime = (1 - avg_error_rate - avg_timeout_rate) * 100

            reliability_summary = pd.DataFrame({
                'Metric': ['Average Error Rate', 'Average Timeout Rate', 'Overall Uptime', 'Peak Error Rate'],
                'Value': [
                    f"{avg_error_rate:.2%}",
                    f"{avg_timeout_rate:.2%}",
                    f"{total_uptime:.2f}%",
                    f"{model_data['error_rate'].max():.2%}"
                ],
                'Status': [
                    get_status_text('error_rate', avg_error_rate).split()[0],
                    get_status_text('error_rate', avg_timeout_rate).split()[0],
                    "✅" if total_uptime > 99.5 else "⚠️" if total_uptime > 99 else "🔴",
                    get_status_text('error_rate', model_data['error_rate'].max()).split()[0]
                ]
            })

            st.dataframe(reliability_summary, use_container_width=True, hide_index=True)

            # SLA compliance
            st.subheader("📋 SLA Compliance")

            sla_metrics = {
                'Accuracy SLA (>90%)': latest['accuracy'] > 0.90,
                'Latency SLA (P95 <250ms)': latest['latency_p95'] < 250,
                'Error Rate SLA (<0.5%)': latest['error_rate'] < 0.005,
                'Uptime SLA (>99.5%)': uptime > 99.5
            }

            sla_status = []
            for metric, compliant in sla_metrics.items():
                sla_status.append({
                    'SLA Metric': metric,
                    'Status': '✅ Compliant' if compliant else '❌ Non-Compliant',
                    'Compliant': compliant
                })

            sla_df = pd.DataFrame(sla_status)
            compliance_rate = sum(sla_metrics.values()) / len(sla_metrics) * 100

            col1, col2 = st.columns([2, 1])
            with col1:
                st.dataframe(sla_df[['SLA Metric', 'Status']], use_container_width=True, hide_index=True)

            with col2:
                st.metric("Overall SLA Compliance", f"{compliance_rate:.0f}%")

                if compliance_rate == 100:
                    st.success("🎉 All SLAs met!")
                elif compliance_rate >= 75:
                    st.warning("⚠️ Some SLAs not met")
                else:
                    st.error("🚨 Critical SLA failures")

else:
    st.error("Please run the data generator first: `python utils/data_generator.py`")

if __name__ == "__main__":
    pass