import logging
from fastapi import FastAPI
from prometheus_api_client import PrometheusConnect
from prophet import Prophet
import pandas as pd
from datetime import datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler

PROMETHEUS_URL = "http://prometheus-kube-prometheus-prometheus.monitoring.svc.cluster.local:9090"
METRIC_QUERY = 'sum(rate(http_requests_total[5m]))'
FORECAST_WINDOW_MINUTES = 10

app = FastAPI()
prom = PrometheusConnect(url=PROMETHEUS_URL, disable_ssl=True)
model_cache = {"model": None, "last_trained": None}
logging.basicConfig(level=logging.INFO)

def train_model():
    logging.info("Starting model training...")
    try:
        data = prom.get_metric_range_data(
            metric_name=METRIC_QUERY,
            start_time=(datetime.now() - timedelta(days=14)),
            end_time=datetime.now()
        )
        if not data or not data[0].get('values'):
            logging.warning("No data. Skipping training.")
            return

        df = pd.DataFrame(data[0]['values'], columns=['ds', 'y'])
        df['ds'] = pd.to_datetime(df['ds'], unit='s')
        df['y'] = pd.to_numeric(df['y'])

        m = Prophet(daily_seasonality=True, weekly_seasonality=True)
        m.fit(df)
        
        model_cache["model"] = m
        model_cache["last_trained"] = datetime.now()
        logging.info("Training complete.")
    except Exception as e:
        logging.error(f"Training failed: {e}")

scheduler = BackgroundScheduler()
scheduler.add_job(train_model, 'interval', minutes=60)
scheduler.start()
train_model()

@app.get("/metrics")
def get_metrics():
    if not model_cache["model"]:
        return "# HELP app_predicted_load_t_plus_10 Predicted load\n# TYPE app_predicted_load_t_plus_10 gauge\napp_predicted_load_t_plus_10 5\n"

    try:
        future_df = model_cache["model"].make_future_dataframe(periods=FORECAST_WINDOW_MINUTES, freq='min')
        forecast = model_cache["model"].predict(future_df)
        predicted_val = max(0, forecast.iloc[-1]['yhat'])
        return f"# HELP app_predicted_load_t_plus_10 Predicted load\n# TYPE app_predicted_load_t_plus_10 gauge\napp_predicted_load_t_plus_10 {predicted_val}\n"
    except Exception as e:
        logging.error(f"Inference failed: {e}")
        return "# HELP app_predicted_load_t_plus_10 Predicted load\n# TYPE app_predicted_load_t_plus_10 gauge\napp_predicted_load_t_plus_10 0\n"