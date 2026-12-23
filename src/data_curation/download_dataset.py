
import os
import shutil

from dotenv import load_dotenv
from huggingface_hub import hf_hub_download

# Load the Hugging Face token from the project's .env file
load_dotenv()

hf_token = os.getenv("HF_TOKEN")

if not hf_token or hf_token == "hf_your_actual_token_here":
    raise ValueError("Please check your HF_TOKEN in the .env file.")

# Hugging Face dataset details
dataset_name = "McAuley-Lab/Amazon-Reviews-2023"
file_name = "raw/meta_categories/meta_Appliances.jsonl"

print("Downloading Amazon Appliances metadata...")

# Download the dataset file
downloaded_file = hf_hub_download(
    repo_id=dataset_name,
    filename=file_name,
    repo_type="dataset",
    token=hf_token
)

# Save a project copy in data/raw
os.makedirs("data/raw", exist_ok=True)

destination = "data/raw/appliances_metadata.jsonl"
shutil.copy2(downloaded_file, destination)

print("Download completed successfully!")
print(f"Dataset saved at: {destination}")
print(f"File size: {os.path.getsize(destination) / (1024 * 1024):.2f} MB")
