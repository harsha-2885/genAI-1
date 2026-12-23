
import os
import json
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

# --------------------------------------------------
# 1. Load environment variables
# --------------------------------------------------

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError(
        "GROQ_API_KEY not found. Check your .env file."
    )

# --------------------------------------------------
# 2. Connect to Groq
# --------------------------------------------------

client = Groq(api_key=api_key)

MODEL_NAME = "openai/gpt-oss-20b"

# --------------------------------------------------
# 3. Define file paths
# --------------------------------------------------

INPUT_PATH = Path("data/processed/train.jsonl")

OUTPUT_PATH = Path(
    "data/processed/preprocessing_sample.json"
)

# --------------------------------------------------
# 4. Read one product from training dataset
# --------------------------------------------------

if not INPUT_PATH.exists():
    raise FileNotFoundError(
        f"Dataset not found: {INPUT_PATH}"
    )

with open(INPUT_PATH, "r", encoding="utf-8") as file:
    first_line = file.readline()

if not first_line.strip():
    raise ValueError("Training dataset is empty.")

item = json.loads(first_line)

original_description = item.get("full", "")

if not original_description.strip():
    raise ValueError("Product description is empty.")

# --------------------------------------------------
# 5. Define preprocessing instructions
# --------------------------------------------------

system_prompt = """
You are a product description preprocessing assistant.

Your task is to rewrite messy Amazon product descriptions
into concise, clear, informative summaries.

Follow these rules strictly:

1. Use ONLY information present in the original description.
2. Never invent specifications, capacity, dimensions,
   materials, compatibility, or features.
3. Never make assumptions or add missing information.
4. Remove repeated phrases and unnecessary marketing language.
5. Preserve important product specifications and features.
6. Preserve relevant product model numbers and compatibility.
7. Do not add promotional claims or recommendations.
8. Do not introduce facts from your general knowledge.
9. Return only the rewritten product summary.

Accuracy is more important than completeness.
If a detail is not present, leave it out.
"""

# --------------------------------------------------
# 6. Send description to the LLM
# --------------------------------------------------

print("Sending product description to Groq...")

response = client.chat.completions.create(
    model=MODEL_NAME,

    messages=[
        {
            "role": "system",
            "content": system_prompt
        },
        {
            "role": "user",
            "content": original_description
        }
    ],

    temperature=0.2,
    max_completion_tokens=1200,
    reasoning_effort="low",
    include_reasoning=False
)

# --------------------------------------------------
# 7. Extract generated summary
# --------------------------------------------------

choice = response.choices[0]

summary = choice.message.content

print("\nFinish reason:", choice.finish_reason)
print(
    "Completion tokens:",
    response.usage.completion_tokens
)

if not summary or not summary.strip():
    raise ValueError(
        "The LLM returned an empty summary."
    )

summary = summary.strip()

# --------------------------------------------------
# 8. Add summary to product record
# --------------------------------------------------

item["summary"] = summary

# --------------------------------------------------
# 9. Save preprocessed product
# --------------------------------------------------

OUTPUT_PATH.parent.mkdir(
    parents=True,
    exist_ok=True
)

with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
    json.dump(
        item,
        file,
        ensure_ascii=False,
        indent=2
    )

# --------------------------------------------------
# 10. Display results
# --------------------------------------------------

print("\n" + "=" * 60)
print("PREPROCESSING SUCCESSFUL")
print("=" * 60)

print("\nPRODUCT TITLE:")
print(item.get("title", "Unknown"))

print("\nORIGINAL DESCRIPTION:")
print(original_description)

print("\nLLM-GENERATED SUMMARY:")
print(summary)

print("\nSUMMARY LENGTH:", len(summary), "characters")
print("ORIGINAL LENGTH:", len(original_description), "characters")

print("\nSAVED FILE:", OUTPUT_PATH)

print("\n" + "=" * 60)
