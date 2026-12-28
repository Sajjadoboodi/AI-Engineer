from dotenv import load_dotenv
import os
from openai import OpenAI

#----------------------------------------------------
# Load Environment Variables
#----------------------------------------------------

load_dotenv()

#----------------------------------------------------
# Create Client
#----------------------------------------------------

client = OpenAI(

    base_url = os.getenv("LLM_BASE_URL"),
    api_key = os.getenv("LLM_API_KEY")

) 

model = os.getenv("LLM_MODEL")

#----------------------------------------------------
# Create Messages
#----------------------------------------------------

messages = [

    {
        "role": "system",
        "content": "You are a helpful assistant. Answer briefly."
    },

    {
        "role": "user",
        "content": "What is Python?"
    }

]

#----------------------------------------------------
# Send Request
#----------------------------------------------------

response = client.chat.completions.create(

    model=model,

    messages=messages

)

#----------------------------------------------------
# Extract Message
#----------------------------------------------------

if not response.choices:
    raise ValueError("No choices received.")

message = response.choices[0].message

#----------------------------------------------------
# Display Message
#----------------------------------------------------

print(message)

print("-" * 50)

#----------------------------------------------------
# Display only the answer content
#----------------------------------------------------

answer = response.choices[0].message.content

print(answer)

#----------------------------------------------------
# Examining the Message Data Type
#----------------------------------------------------

choice = response.choices[0]

print(f"Response Type : {type(response).__name__}")

print(f"Choices Type  : {type(response.choices).__name__}")

print(f"Choice Type   : {type(choice).__name__}")

print(f"Message Type  : {type(message).__name__}")

print(f"Content Type  : {type(message.content).__name__}")

print("-" * 50)


#----------------------------------------------------
# View Message as JSON
#----------------------------------------------------


print(message.model_dump_json(indent=4))

print("-" * 50)


#----------------------------------------------------
# View Message as JSON
#----------------------------------------------------


print(

    message.model_dump_json(

        indent=4,

        exclude_none=True

    )

)

print("-" * 50)
