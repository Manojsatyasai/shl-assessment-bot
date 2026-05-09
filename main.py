from fastapi import FastAPI
from pydantic import BaseModel
from typing import List
import json

app = FastAPI()

with open("shl_catalog.json", "r") as f:
    catalog = json.load(f)

class Message(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: List[Message]

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/chat")
def chat(request: ChatRequest):
    user_message = request.messages[-1].content.lower()
    if "compare" in user_message or "difference" in user_message:
        return {
            "reply": "These assessments differ based on what they measure. Technical tests evaluate coding skills, cognitive tests measure reasoning ability, and personality tests assess behavioral traits.",
            "recommendations": [],
            "end_of_conversation": False
        }
    if len(user_message.split()) < 2:
        return {
            "reply": "Can you specify role, skills, or experience?",
            "recommendations": [],
            "end_of_conversation": False
        }

    recommendations = []
    for item in catalog:
        score = 0
        for word in user_message.split():
            if word in item["name"].lower() or word in item["description"].lower():
                score += 1

        if score > 0:
            recommendations.append((score, item))
    recommendations.sort(reverse=True, key=lambda x: x[0])
    final = [
        {
            "name": item["name"],
            "url": item["url"],
            "test_type": item["test_type"]
        }
        for score, item in recommendations[:5]
    ]
    if not final:
        return {
            "reply": "No exact match found. Can you refine your query?",
            "recommendations": [],
            "end_of_conversation": False
        }
    return {
        "reply": "Based on your requirements, here are the most relevant SHL assessments.",
        "recommendations": final,
        "end_of_conversation": False
    }