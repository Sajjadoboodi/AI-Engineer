from dotenv import load_dotenv
import os
from openai import OpenAI
import json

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
        "content": "You are a review and support agent."
    },

    {
        "role": "user",
        "content": "What is the price of product number 102?"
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
# Display only the answer content
#----------------------------------------------------

answer = response.choices[0].message.content

print(answer)

print("-" * 50)

'''
The output result is : 
I'm sorry, but I don't have information about the price of product number 102. 
Please refer to your catalog or contact the supplier for the most accurate details.
'''

price_tool = {
    "type" : "function",
    "function" : {
        "name" : "get_product_price",
        "description" : "Look up a product price by its integer ID.",
        "parameters" : {
            "type" : "object",
            "properties" : {"product_id": {"type": "integer"}},
            "required": ["product_id"],
            "additionalProperties": False
        }
    }
}


#----------------------------------------------------
# Sending a request to the API with tools defined
#----------------------------------------------------


response = client.chat.completions.create(

    model=model,

    messages=messages,

    tools=[price_tool],

    tool_choice={

        "type": "function",

        "function": {

            "name": "get_product_price"

        }

    }

)


if not response.choices:

    raise ValueError("No choices received.")


choice = response.choices[0]

#----------------------------------------------------
# Extract Choice and Message
#----------------------------------------------------

choice = response.choices[0]

message = choice.message


#----------------------------------------------------
# Display Message
#----------------------------------------------------

print(message.model_dump_json(indent=4))

print("-" * 50)


#----------------------------------------------------
# Extract Tool Calls
#----------------------------------------------------

tool_calls = message.tool_calls or []


print(f"Tool Count : {len(tool_calls)}")


if not tool_calls:

    print("No tool calls received.")


for tool_call in tool_calls:

    if tool_call.type != "function":

        continue


    #------------------------------------------------
    # Extract Function
    #------------------------------------------------

    function = tool_call.function

    arguments = function.arguments


    #------------------------------------------------
    # Display Tool Information
    #------------------------------------------------

    print("-" * 50)

    print(f"Tool ID        : {tool_call.id}")

    print(f"Tool Type      : {tool_call.type}")

    print(f"Function Name  : {function.name}")

    print(f"Arguments      : {arguments}")

    print(f"Arguments Type : {type(arguments)}")

    print(f"Arguments Repr : {arguments!r}")

    print(f"Arguments Len  : {len(arguments)}")


    #------------------------------------------------
    # Convert Arguments to Dictionary
    #------------------------------------------------

    try:

        data = json.loads(arguments)

    except (json.JSONDecodeError, TypeError):

        print("Invalid JSON arguments.")

        continue


    print("-" * 50)

    print(f"Parsed Data    : {data}")

    print(f"Data Type      : {type(data)}")


    #------------------------------------------------
    # Validate Arguments
    #------------------------------------------------

    if not isinstance(data, dict):

        print("Invalid arguments type.")

        continue


    product_id = data.get("product_id")


    if type(product_id) is not int:

        print("Missing or invalid product_id.")

        continue


    print(f"Product ID     : {product_id}")

    print(f"Product ID Type: {type(product_id)}")


#----------------------------------------------------
# Product Database
#----------------------------------------------------

products = {

    101: {

        "name": "Keyboard",

        "price": 850000

    },

    102: {

        "name": "Mouse",

        "price": 350000

    },

    103: {

        "name": "Monitor",

        "price": 12500000

    },

    104: {

        "name": "Headphone",

        "price": 1500000

    }

}

print("-" * 50)

print(products[102])

print("-" * 50)

#----------------------------------------------------
# Define Python Function
#----------------------------------------------------

def get_product_price(product_id):

    product = products.get(product_id)


    if product is None:

        return {

            "success": False,

            "product_id": product_id,

            "error": "Product not found."

        }


    return {

        "success": True,

        "product_id": product_id,

        "product_name": product["name"],

        "price": product["price"],

        "currency": "Toman",

        "demo": True

    }


if function.name == "get_product_price":

    if type(product_id) is int and product_id > 0:

        result = get_product_price(product_id)

        print(result)


print("-" * 50)


#----------------------------------------------------
# Add Assistant Tool Request to Messages
#----------------------------------------------------

messages.append(

    message.model_dump(

        include={"role", "content", "tool_calls"},

        exclude_none=True

    )

)


#----------------------------------------------------
# Adding a tool request to Messages
#----------------------------------------------------

messages.append({

    "role": "tool",

    "tool_call_id": tool_call.id,

    "content": json.dumps(

        result,

        ensure_ascii=False

    )

})

print(

    json.dumps(

        messages,

        indent=4,

        ensure_ascii=False

    )

)


#----------------------------------------------------
# Send Tool Result to LLM
#----------------------------------------------------

final_response = client.chat.completions.create(

    model=model,

    messages=messages

)

#----------------------------------------------------
# Extract Final Answer
#----------------------------------------------------

if not final_response.choices:

    raise ValueError("No final choices received.")


final_choice = final_response.choices[0]

final_message = final_choice.message

answer = final_message.content


if (

    final_choice.finish_reason == "stop"

    and isinstance(answer, str)

    and answer.strip()

):

    print(f"Assistant: {answer}")

else:

    print("No complete text answer received.")
