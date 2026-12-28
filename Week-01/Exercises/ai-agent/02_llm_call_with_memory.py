from dotenv import load_dotenv
from openai import OpenAI
import os
import sys
#----------------------------------------------------

load_dotenv()

client = OpenAI(

    base_url = os.getenv("LLM_BASE_URL"),
    api_key = os.getenv("LLM_API_KEY")
) 

#----------------------------------------------------

question = " ".join(sys.argv[1:]) or "In one sentence, what is an API?"

model = os.getenv("LLM_MODEL")

messages = [

    {"role": "system", "content": "You are a helpful assistant. Answer briefly."}

]

question = " ".join(sys.argv[1:]).strip()

print("To end the conversation, enter 'exit'")

try:

    while True:

        if not question:
            question = input("User: ").strip()

        if question in {"exit", "quit"}:
            break

        if not question:
            continue

        messages.append({"role": "user", "content": question})

        response = client.chat.completions.create(
            model=model,
            messages=messages,
        )

        answer = response.choices[0].message.content or ""

        messages.append({"role": "assistant", "content": answer})

        print(f"assist: {answer}")

        usage = response.usage
        
        if usage:
            print(
                f"(model: {response.model}, "
                f"tokens in: {usage.prompt_tokens}, out: {usage.completion_tokens})"
            )

        question = ""

except (KeyboardInterrupt, EOFError):

    print()