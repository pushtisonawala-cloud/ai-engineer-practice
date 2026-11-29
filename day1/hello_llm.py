import os
from dotenv import load_dotenv
from pathlib import Path
from pydantic import BaseModel
import json
from groq import Groq
load_dotenv()
my_api_key = os.getenv("GROQ_API_KEY")

if not my_api_key:
    raise ValueError("GROQ_API_KEY environment variable is not set.")

client=Groq(api_key=my_api_key)
class Ticket(BaseModel):8    
    name:str
    email:str
    issue:str

schema=Ticket.model_json_schema()
response_format={
    "type": "json_object"
}
system_prompt = f"""
Extract the personal information from the following text.

Return the result in valid JSON format.
Follow this schema:

{json.dumps(schema, indent=4)}
"""
model="openai/gpt-oss-20b"
role="user"
prompt="I am pushti, my email is pushti@example.com and I have an issue with my account."
system_message={
    "role":"system",
    "content":system_prompt
}
message={
    "role":role,
    "content":prompt
}
messages=[system_message, message]
response=client.chat.completions.create(model=model, messages=messages,temperature=0,response_format=response_format)
print(response)