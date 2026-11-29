
import os

from groq import Groq
from dotenv import load_dotenv

from prompts import create_system_prompt

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


def chat_with_ai(profile_context, messages):

    system_prompt = create_system_prompt(
        profile_context
    )

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",

        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            *messages
        ],

        temperature=0.3,

        stream=True
    )

    for chunk in response:

        content = chunk.choices[0].delta.content

        if content:
            yield content


