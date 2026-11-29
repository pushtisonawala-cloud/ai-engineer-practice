
import os
import re
from pathlib import Path

from groq import Groq
from dotenv import load_dotenv


# 1. Project configuration
PROJECT_DIR = Path(__file__).resolve().parent
MODEL = "openai/gpt-oss-120b"

client = None


# 2. Connect to Groq
def get_client():

    global client

    if client is None:

        load_dotenv(PROJECT_DIR / ".env")

        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise RuntimeError(
                "GROQ_API_KEY is missing. Add it to your .env file."
            )

        client = Groq(api_key=api_key)

    return client


# 3. Tool 1: Get product price
def get_product_price(product):

    product = product.lower().strip()

    if product == "iphone 17":
        return 1000

    elif product == "iphone 16":
        return 800

    elif product == "iphone 15":
        return 600

    else:
        return 0


# 4. Tool 2: Calculator
def calculator(expression):

    try:
        return eval(expression)

    except Exception:
        return "calc error!"


# 5. Instructions for the AI
system_prompt = """
You are a shopping assistant.

You have these tools:

get_product_price(product)
calculator(expression)

IMPORTANT:
Call tools exactly like these examples:

Action: get_product_price("iPhone 17")
Action: calculator("5000 - 1000")

Never write:
get_product_price(product="iPhone 17")

Never write:
calculator(expression="5000 - 1000")

Follow these rules:

1. Decide what you need to do next.
2. Call ONLY ONE tool at a time.
3. After writing an Action, STOP immediately.
4. Never guess or invent a tool result.
5. Wait until you receive an Observation.
6. Then decide your next action.
7. When the task is complete, give the Final Answer.

Format:

Thought: what you need to do
Action: tool_name(argument)

When finished:

Final Answer: your answer
"""


# 6. Main ReAct agent
def run_agent(question):

    # Create conversation history
    messages = [
        {
            "role": "system",
            "content": system_prompt
        },
        {
            "role": "user",
            "content": question
        }
    ]

    # Maximum 5 iterations
    for step in range(5):

        print("\n------------------")
        print(f"STEP {step + 1}")
        print("------------------")

        # Send conversation to Groq
        response = get_client().chat.completions.create(
            model=MODEL,
            messages=messages,
            max_tokens=200,
            temperature=0.2
        )

        # Extract AI response
        answer = response.choices[0].message.content or ""

        print(answer)

        # Check if AI has finished
        if "Final Answer:" in answer:
            return answer

        # Find Action in AI response
        match = re.search(
            r"Action:\s*(\w+)\((.*?)\)",
            answer
        )

        # Check whether an Action was found
        if not match:
            print("No valid Action found.")
            break

        # Extract tool name
        tool_name = match.group(1)

        # Extract tool argument
        argument = match.group(2).strip().strip('"')

        # Execute the requested tool
        if tool_name == "get_product_price":

            observation = get_product_price(argument)

        elif tool_name == "calculator":

            observation = calculator(argument)

        else:

            observation = f"Unknown tool: {tool_name}"

        # Display tool result
        print(f"Observation: {observation}\n")

        # Add AI response to conversation history
        messages.append({
            "role": "assistant",
            "content": answer
        })

        # Send tool result back to AI
        messages.append({
            "role": "user",
            "content": "Observation: " + str(observation)
        })

    return "Agent stopped without a final answer."


# 7. User question
prompt = """
I have 5000 rupees.

What is the price of an iPhone 17?
How much money will I have left?
"""

# 8. Run agent
result = run_agent(prompt)

print("\nFINAL RESULT:")
print(result)
