import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq
import numpy as np
from sentence_transformers import SentenceTransformer
import sys
model = SentenceTransformer("all-MiniLM-L6-v2") #384
load_dotenv()
my_api_key=os.getenv("GROQ_API_KEY")

if not my_api_key:
    raise ValueError("API key kaha hai bhai")

client=Groq(api_key=my_api_key)
groqmodel="openai/gpt-oss-120b"

documents = [
    "Employees receive 24 days of paid leave per year.",
   
    "Employees work from the office on Tuesday, Wednesday and Thursday. "
    "Monday and Friday are optional work-from-home days.",
   
    "Employees receive Rs 3000 per month for gym reimbursement.",
   
    "Employees can claim Rs 2000 per month for home internet.",
   
    "Employees have a 90 day notice period."
]
doc_embedding=model.encode(documents)
def cosine_similarity(a, b):
    return np.dot(a, b) / (
        np.linalg.norm(a) * np.linalg.norm(b)
    )
def retrive(qembedding):
    scores=[]
    for i,document in enumerate(doc_embedding):
        score=cosine_similarity(qembedding,document)
        scores.append((score,documents[i]))
    scores.sort(reverse=True)
    return scores[0]
def ask_llm(query,context):
    prompt=f"Answer the question based on the context below.\n\nContext: {context}\n\nQuestion: {query}\nAnswer:"
    response=client.chat.completions.create(
        model=groqmodel,
        messages=[
            {"role":"system","content":"You are a helpful assistant."},
            {"role":"user","content":prompt}
        ],
        temperature=0.3,
        stream=True
    )
    answer=""
    for chunk in response:
        content=chunk.choices[0].delta.content
        if content:
            answer+=content
    return answer
query="What is the notice period for employees?"
query_embedding=model.encode(query)
score,context=retrive(query_embedding)
ans=ask_llm(query,context)
print(ans)