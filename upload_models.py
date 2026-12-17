from huggingface_hub import HfApi

repo = "varsha84/credit-risk-loan-default-models"
api = HfApi()

api.create_repo(repo, repo_type="model", exist_ok=True)

api.upload_folder(
    folder_path="backend",
    repo_id=repo,
    repo_type="model",
    allow_patterns=["xgb_model.json", "prep.json", "models/*"],
)
print("Done")