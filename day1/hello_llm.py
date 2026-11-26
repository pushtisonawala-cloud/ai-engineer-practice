import os
from dotenv import load_dotenv
from pathlib import Path
from groq import Groq
load_dotenv()
my_api_key = os.getenv("GROQ_API_KEY")
if not my_api_key:
    raise ValueError("GROQ_API_KEY environment variable is not set.")

client=Groq(api_key=my_api_key)

model="openai/gpt-oss-20b"
role="user"
prompt="Write a short poem about the beauty of nature."
system_message={
    "role":"system",
    "content":"You are a helpful assistant that writes poems."
}
message={
    "role":role,
    "content":prompt
}
messages=[system_message, message]
response=client.chat.completions.create(model=model, messages=messages,temperature=0)
print(response)