
import os
import json
import time
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

# -----------------------------------------
# 1. Load API key
# -----------------------------------------

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY not found in .env")

client = Groq(api_key=api_key)

MODEL_NAME = "openai/gpt-oss-20b"

# -----------------------------------------
# 2. File paths
# -----------------------------------------

INPUT_PATH = Path("data/processed/train.jsonl")

OUTPUT_PATH = Path(
    "data/processed/train_preprocessed_sample.jsonl"
)

SAMPLE_SIZE = 104

# -----------------------------------------
# 3. System prompt
# -----------------------------------------

SYSTEM_PROMPT = """
You are a product description preprocessing assistant.

Rewrite messy product descriptions into concise,
clear and informative summaries.

Follow these rules strictly:

1. Use only information present in the original description.
2. Never invent specifications or features.
3. Never make assumptions.
4. Remove repeated phrases and unnecessary marketing language.
5. Preserve important specifications and product features.
6. Preserve relevant model numbers and compatibility details.
7. Do not add promotional claims.
8. Return only the rewritten product summary.

Accuracy is more important than completeness.
"""

# -----------------------------------------
# 4. Read existing processed products
# -----------------------------------------

processed_items = {}

if OUTPUT_PATH.exists():
    with open(OUTPUT_PATH, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                item = json.loads(line)

                if item.get("summary", "").strip():
                    processed_items[item["id"]] = item

print("Already processed:", len(processed_items))

# -----------------------------------------
# 5. Read training products
# -----------------------------------------

items = []

with open(INPUT_PATH, "r", encoding="utf-8") as file:
    for line in file:
        if line.strip():
            items.append(json.loads(line))
            if len(items) == SAMPLE_SIZE:
                break

print("Products selected:", len(items))

# -----------------------------------------
# 6. Process each product
# -----------------------------------------

new_count = 0

for index, item in enumerate(items, start=1):

    item_id = str(item["id"])

    if item_id in processed_items:
        print(f"\nSkipping product {index}: Already processed")
        continue

    description = item.get("full", "").strip()

    if not description:
        print(f"\nSkipping product {index}: Empty description")
        continue

    print(f"\nProcessing product {index}/{len(items)}")
    print("Title:", item.get("title", "Unknown"))

    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                },
                {
                    "role": "user",
                    "content": description
                }
            ],
            temperature=0.2,
            max_completion_tokens=1200,
            reasoning_effort="low",
            include_reasoning=False
        )

        summary = response.choices[0].message.content

        if not summary or not summary.strip():
            print("Empty summary returned. Skipping.")
            continue

        item["summary"] = summary.strip()

        # Save immediately so progress is not lost
        with open(
            OUTPUT_PATH,
            "a",
            encoding="utf-8"
        ) as output_file:
            output_file.write(
                json.dumps(item, ensure_ascii=False) + "\n"
            )

        processed_items[item_id] = item
        new_count += 1

        print("Summary generated successfully.")
        print("Summary:", item["summary"])
        print(
            "Completion tokens:",
            response.usage.completion_tokens
        )

        # Small pause between requests
        time.sleep(2)

    except Exception as error:
        print("Error processing product:", error)
        print("Stopping so you can inspect the error.")
        break

# -----------------------------------------
# 7. Final report
# -----------------------------------------

print("\n" + "=" * 50)
print("SAMPLE PREPROCESSING COMPLETED")
print("=" * 50)

print("New products processed:", new_count)
print("Total products saved:", len(processed_items))
print("Output file:", OUTPUT_PATH)
