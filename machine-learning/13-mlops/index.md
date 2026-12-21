# 13 — MLOps

**MLOps is running machine-learning models in production reliably: "DevOps for ML".**

The shared infrastructure (Docker, Kubernetes, CI/CD, Terraform, Prometheus) is taught in [[devops/index|DevOps]]; this section covers what is *ML-specific*.

## What you'll be able to do

By the end of this section you will be able to:

- explain the ML lifecycle, and what ML adds to DevOps: data and models as versioned artifacts;
- track experiments with MLflow, DVC or W&B, and use model registries, feature stores and data pipelines;
- serve, version and A/B-roll out a model, and set up retraining;
- detect drift, monitor a model, and deploy to edge devices.

## Lessons

1. [[machine-learning/13-mlops/01-mlops-fundamentals|01 — MLOps Fundamentals]] — the ML lifecycle, MLOps principles, and what ML adds beyond ordinary DevOps (data + models as versioned artifacts, not just code)
2. [[machine-learning/13-mlops/02-experiment-tracking-and-pipelines|02 — Experiment Tracking & Pipelines]] — MLflow/DVC/W&B, model registries, feature stores, and data/training pipelines (Airflow, Kafka, Spark)
3. [[machine-learning/13-mlops/03-serving-and-monitoring|03 — Serving & Operations]] — getting predictions out of a model: serving, versioning, A/B rollout, retraining pipelines, training-serving skew
4. [[machine-learning/13-mlops/04-monitoring-and-edge|04 — Monitoring & Edge]] — drift detection, model monitoring, and deploying to constrained/edge devices (TFLite, PyTorch Mobile, Jetson)

## Related
- [[devops/index|DevOps]] — the shared infrastructure MLOps runs on
- [[devops/07-observability/index|Observability (DevOps)]] — monitoring, adapted for model drift
- [[devops/05-ci-cd/index|CI/CD (DevOps)]] — pipelines, extended to data + models
- [[languages/01-java/06-applied-systems/03-batch-processing-and-performance|Data pipelines (Java)]] — the same data-engineering concerns elsewhere

## About this section

- **Level:** advanced.
- **Sources:** the roadmap.sh [MLOps roadmap](https://roadmap.sh/mlops).
- **Not covered yet:** Mama Put project steps.
