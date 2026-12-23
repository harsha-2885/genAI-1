
import os

import ollama

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Literal

router = APIRouter()

# Local Ollama configuration
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")
OLLAMA_HOST = "http://127.0.0.1:11434"


# Defines an individual conversation message.
class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=10000)


# Defines the conversation received from React.
class ChatRequest(BaseModel):
    messages: list[ChatMessage] = Field(min_length=1, max_length=30)


# Communicates with the local Ollama model.
@router.post("/")
async def chat_with_ai(request: ChatRequest):

    try:
        client = ollama.AsyncClient(host=OLLAMA_HOST)

        # Convert frontend messages into Ollama format.
        conversation = [
            {
                "role": message.role,
                "content": message.content
            }
            for message in request.messages
        ]

        # Add instructions for the AI assistant.
        conversation.insert(
            0,
            {
                "role": "system",
                "content": (
                    "You are a helpful AI assistant inside the PriceWise "
                    "application. Answer clearly and accurately. "
                    "Explain technical topics in simple language."
                )
            }
        )

        # Generate a response using the local model.
        response = await client.chat(
            model=OLLAMA_MODEL,
            messages=conversation
        )

        return {
            "reply": response.message.content
        }

    except Exception as error:
        print("Ollama error:", str(error))

        raise HTTPException(
            status_code=502,
            detail=(
                "Unable to generate a response from Ollama. "
                "Check whether Ollama is running and the model is installed."
            )
        )
