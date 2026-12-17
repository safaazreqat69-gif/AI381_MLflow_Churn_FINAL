from mlflow.tracking import MlflowClient

client = MlflowClient("http://localhost:5001")
model = client.get_registered_model("churn")

print("REGISTERED MODEL:", model.name)
print("ALIASES:", model.aliases)

for v in client.search_model_versions("name='churn'"):
    print("\nVERSION:", v.version)
    print("RUN ID:", v.run_id)
    print("STATUS:", v.status)
    print("SOURCE:", v.source)

champion = client.get_model_version_by_alias("churn", "champion")
print("\nACTIVE CHAMPION:", champion.version)
print("CHAMPION RUN:", champion.run_id)
