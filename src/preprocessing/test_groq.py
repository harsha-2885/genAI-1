
import os
from dotenv import load_dotenv
from groq import Groq

# Load API key from the project's .env file
load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY not found in .env")

# Connect to Groq
client = Groq(api_key=api_key)

# Send one test request
response = client.chat.completions.create(
    model="openai/gpt-oss-20b",
    messages=[
        {
            "role": "system",
            "content": (
                "You rewrite product descriptions into concise, "
                "clear descriptions containing useful product information."
            )
        },
        {
            "role": "user",
            "content": (
                "Rewrite this product description in 2-3 sentences: "
                "This high-performance stainless steel electric kettle "
                "features a 1.7-liter capacity, automatic shut-off, "
                "boil-dry protection, a removable filter, and a 1500-watt "
                "heating element for fast boiling."
            )
        }
    ],
    temperature=0.3,
    max_completion_tokens=300
)

print("\nGroq API connection successful!")
print("\nRewritten description:")
print(response.choices[0].message.content)
