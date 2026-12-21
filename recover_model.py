from pathlib import Path

import mlflow

model_id = "m-dc9e640ce2d3468fad12c71e5d778188"

mlflow.set_tracking_uri("http://localhost:5001")

destination = Path("recovered_model_artifacts")
destination.mkdir(exist_ok=True)

path = mlflow.artifacts.download_artifacts(
    artifact_uri=f"models:/{model_id}",
    dst_path=str(destination.resolve())
)

print("DOWNLOAD SUCCESS")
print("Location:", path)

for item in Path(path).rglob("*"):
    if item.is_file():
        print(item.relative_to(path), item.stat().st_size, "bytes")
