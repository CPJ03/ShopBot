from fastapi import FastAPI
from pydantic import BaseModel
from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
app = FastAPI()
conversation_history = {}

# Request Model
class ChatRequest(BaseModel):
    message: str
    thread_id: str

# Chat Endpoint
@app.post("/chat")
async def chat(request: ChatRequest):
    history = conversation_history.get(request.thread_id, [])
    history.append({"role": "user", "content": request.message})

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": "You are ShopBot, an AI assistant that helps users with shopping and product-related queries."},
            *history
        ],
        user=request.thread_id
    )
    bot_response = response.choices[0].message.content
    history.append({"role": "assistant", "content": bot_response})
    conversation_history[request.thread_id] = history

    return {"response": bot_response}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)