import mlflow
from mlflow.tracking import MlflowClient

mlflow.set_tracking_uri("http://localhost:5001")
client = MlflowClient()
for alias in ("champion", "previous_champion"):
    try:
        v = client.get_model_version_by_alias("churn", alias)
        mlflow.sklearn.load_model(f"models:/churn/{v.version}")
        print(f"{alias}: Version {v.version} loaded successfully")
    except Exception as e:
        print(f"{alias}: not available or failed to load: {e}")
