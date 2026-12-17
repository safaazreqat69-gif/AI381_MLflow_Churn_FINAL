import mlflow
from mlflow.tracking import MlflowClient

mlflow.set_tracking_uri("http://localhost:5001")
client = MlflowClient()
previous = client.get_model_version_by_alias("churn", "previous_champion")
client.set_registered_model_alias("churn", "champion", str(previous.version))
print("Rollback complete. Champion now points to version", previous.version)
