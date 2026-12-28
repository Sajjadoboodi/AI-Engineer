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

model = os.getenv("LLM_MODEL")

response = client.chat.completions.create(

    model = model,

    messages = [
        {"role" : "system", "content" : "You are a helpful assistant. Answer briefly"},

        {"role" : "user", "content" : question}

    ]     # `message` is a list of dictionaries
)

# print(response)

print(type(response))

print(response.model_dump_json(indent=4))

print(response.choices[0].message.content)

#--------------(Main Response Fields)----------------

print("-" * 40)

print(f"Response ID: {response.id}")            # This field is the generated response ID.

print(f"Response Object: {response.object}")    # This field specifies the API response type.

print(f"Response Create: {response.created}")   # Response generation time in seconds.

print(f"Model I called: {model}")               # It is the model that I requested.

print(f"Response Model: {response.model}")      # It is the model identifier reported by the service provider in the response.

# response.model & model ==> These two values ​​may be identical, or they might differ due to model aliases, versioning, or server-side routing.

#--------------(choices)--------------------
''' Why is it named "choices" and not "choice"?
    This is because, with certain models and service providers, 
    the API can generate multiple suggested responses for a single request.
'''
print("Choice list length is : ", len(response.choices))

print("Choices Data Type is : ", type(response.choices))

for choice in response.choices:

    print(f"Index: {choice.index}")

    print(f"Answer: {choice.message.content}")

    print(f"Finish Reason: {choice.finish_reason}")

    print("-" * 40)


usage = response.usage
if usage :
    print(f"Model : {response.model}, \ttokens in : {usage.prompt_tokens}, \ttokens out : {usage.completion_tokens}")

