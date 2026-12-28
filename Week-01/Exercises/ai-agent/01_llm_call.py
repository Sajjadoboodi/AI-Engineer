from dotenv import load_dotenv
from openai import OpenAI
import os

#----------------------------------------------------

load_dotenv()

client = OpenAI(

    base_url = os.getenv("LLM_BASE_URL"),
    api_key = os.getenv("LLM_API_KEY")
) 

#----------------------------------------------------

question = "In one sentence, what is an API?"

response = client.chat.completions.create(

    model = os.getenv("LLM_MODEL"),

    messages = [
        {"role" : "system", "content" : "You are a helpful assistant. Answer briefly"},

        {"role" : "user", "content" : question}

    ]     # `message` is a list of dictionaries
)

print(response.choices[0].message.content)

usage = response.usage
if usage :
    print(f"Model : {response.model}, \ttokens in : {usage.prompt_tokens}, \ttokens out : {usage.completion_tokens}")


#-----------------------------------------------------

question = "My name is Sajjad."

response = client.chat.completions.create(

    model = os.getenv("LLM_MODEL"),

    messages = [
        {"role" : "system", "content" : "You are a helpful assistant. Answer briefly"},

        {"role" : "user", "content" : question}

    ]     # `message` is a list of dictionaries
)

print(response.choices[0].message.content)

usage = response.usage
if usage :
    print(f"Model : {response.model}, \ttokens in : {usage.prompt_tokens}, \ttokens out : {usage.completion_tokens}")



question = "What is my name?"

response = client.chat.completions.create(

    model = os.getenv("LLM_MODEL"),

    messages = [
        {"role" : "system", "content" : "You are a helpful assistant. Answer briefly"},

        {"role" : "user", "content" : question}

    ]     # `message` is a list of dictionaries
)

print(response.choices[0].message.content)

usage = response.usage
if usage :
    print(f"Model : {response.model}, \ttokens in : {usage.prompt_tokens}, \ttokens out : {usage.completion_tokens}")
