# Predictive KEDA Autoscaler (PoC)

A feed-forward Kubernetes autoscaling architecture that utilizes time-series forecasting (Prophet) and KEDA to provision pod capacity ahead of predictable traffic spikes, eliminating standard HPA reactive lag.

## Architecture
* **Forecast Service:** A Python/FastAPI service running Meta's Prophet model. It async-trains on historical Prometheus data and exposes predicted future load via the Prometheus exposition format.
* **KEDA:** Reads the predicted metric and preemptively scales the target deployment.
* **Target App:** A standard Kubernetes deployment (e.g., podinfo) acting as the scaling target.

## Note on Local Execution
Running this entire stack (Prophet, Prometheus, KEDA, and the Kubernetes Control Plane) locally via Kind/Minikube is highly resource-intensive. It requires a minimum of 8GB-12GB of RAM allocated to the Docker VM to prevent control-plane timeouts during the C++ compilation and machine learning inference steps.