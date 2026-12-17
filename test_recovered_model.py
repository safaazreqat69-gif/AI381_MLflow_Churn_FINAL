import mlflow.pyfunc

model_path = "recovered_model_artifacts"

print("Loading recovered model...")
model = mlflow.pyfunc.load_model(model_path)

print("\nSUCCESS: Local model loaded!")
print("Model type:", type(model).__name__)
print("Model signature:")
print(model.metadata.signature)

print("\nModel input schema:")
print(model.metadata.get_input_schema())
