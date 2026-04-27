import os
import json
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# ── Step 1: Define your real functions ──────────────────────────
def get_weather(city: str, unit: str = "celsius") -> str:
    # In production: call OpenWeatherMap API or similar
    fake_data = {
        "rawalpindi": "28°C, partly cloudy",
        "bahawalpur": "40°C, sunny",
        "london":     "12°C, raining",
        "dubai":      "38°C, sunny"
    }
    result = fake_data.get(city.lower(), "Weather data not available")
    return f"Weather in {city}: {result}"

def get_time(timezone: str) -> str:
    # In production: use pytz library
    fake_times = {
        "PKT":  "3:45 PM",
        "GMT":  "10:45 AM",
        "EST":  "5:45 AM"
    }
    return f"Current time in {timezone}: {fake_times.get(timezone, 'Unknown timezone')}"

# ── Step 2: Define tool schemas ──────────────────────────────────
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get current weather for a city. "
                          "Use when user asks about weather or temperature.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "City name"
                    },
                    "unit": {
                        "type": "string",
                        "enum": ["celsius", "fahrenheit"],
                        "description": "Temperature unit"
                    }
                },
                "required": ["city"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_time",
            "description": "Get current time in a timezone. "
                          "Use when user asks what time it is.",
            "parameters": {
                "type": "object",
                "properties": {
                    "timezone": {
                        "type": "string",
                        "description": "Timezone code e.g. PKT, GMT, EST"
                    }
                },
                "required": ["timezone"]
            }
        }
    }
]

# ── Step 3: Map function names to actual functions ───────────────
available_functions = {
    "get_weather": get_weather,
    "get_time":    get_time
}

# ── Step 4: The agent loop ───────────────────────────────────────
def run_agent(user_message: str):
    print(f"\nUser: {user_message}")
    
    messages = [{"role": "user", "content": user_message}]

    # First call — LLM decides if it needs a tool
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        tools=tools,
        tool_choice="auto"  # auto = model decides when to use tools
    )

    response_message = response.choices[0].message

    # Did the model want to call a tool?
    if response_message.tool_calls:
        print(f"\n[Model wants to call: "
              f"{response_message.tool_calls[0].function.name}]")

        # Add model's response to message history
        messages.append(response_message)

        # Execute each tool call the model requested
        for tool_call in response_message.tool_calls:
            function_name = tool_call.function.name
            function_args = json.loads(tool_call.function.arguments)

            print(f"[Running {function_name} with args: {function_args}]")

            # Call the actual Python function
            function = available_functions[function_name]
            result   = function(**function_args)

            print(f"[Tool returned: {result}]")

            # Add tool result to messages
            messages.append({
                "role":         "tool",
                "tool_call_id": tool_call.id,
                "content":      result
            })

        # Second call — model sees the tool result and gives final answer
        final_response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages
        )

        answer = final_response.choices[0].message.content
    else:
        # Model answered directly without needing a tool
        answer = response_message.content

    print(f"\nAI: {answer}")
    return answer


# ── Test it ──────────────────────────────────────────────────────
# run_agent("What's the weather like in Bahawalpur?")
# run_agent("What time is it in Pakistan?")
# run_agent("What is the capital of France?")  # no tool needed

def run_agent_parallel(user_message: str):
    print(f"\nUser: {user_message}")

    messages = [{"role": "user", "content": user_message}]

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        tools=tools,
        tool_choice="auto"
    )

    response_message = response.choices[0].message

    if response_message.tool_calls:
        # Model may have requested MULTIPLE tools
        print(f"\n[Model requested {len(response_message.tool_calls)} tool(s)]")

        messages.append(response_message)

        # Run ALL requested tools
        for tool_call in response_message.tool_calls:
            function_name = tool_call.function.name
            function_args = json.loads(tool_call.function.arguments)

            print(f"[Calling: {function_name}({function_args})]")

            function = available_functions[function_name]
            result   = function(**function_args)

            messages.append({
                "role":         "tool",
                "tool_call_id": tool_call.id,
                "content":      result
            })

        # Model now has ALL results and gives one combined answer
        final_response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages
        )
        print(f"\nAI: {final_response.choices[0].message.content}")


# This triggers BOTH tools in one shot
# run_agent_parallel(
#     "What's the weather in London and what time is it in GMT?"
# )

def safe_tool_call(function_name: str, function_args: dict) -> str:
    """
    Runs a tool and always returns a string — 
    either the result or an error message the model can understand.
    """
    try:
        if function_name not in available_functions:
            return f"Error: Tool '{function_name}' does not exist"

        function = available_functions[function_name]
        result   = function(**function_args)

        if not result:
            return "Tool returned no data"

        return result

    except TypeError as e:
        # Wrong arguments passed
        return f"Error: Wrong arguments provided — {str(e)}"

    except Exception as e:
        # Any other failure
        return f"Error: Tool failed — {str(e)}"


def run_agent_safe(user_message: str):
    messages = [{"role": "user", "content": user_message}]

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        tools=tools,
        tool_choice="auto"
    )

    response_message = response.choices[0].message

    if response_message.tool_calls:
        messages.append(response_message)

        for tool_call in response_message.tool_calls:
            function_name = tool_call.function.name
            function_args = json.loads(tool_call.function.arguments)

            # Use safe wrapper instead of calling directly
            result = safe_tool_call(function_name, function_args)

            messages.append({
                "role":         "tool",
                "tool_call_id": tool_call.id,
                "content":      result   # even errors go back to the model
            })

        # Model sees the error and tells the user gracefully
        final_response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages
        )
        print(f"AI: {final_response.choices[0].message.content}")


# Test with a city that has no data
# run_agent_safe("What's the weather in Multan?")
# Model will see "Weather data not available" and tell the user politely



# 5. A Real Useful Tool — Calculator
import math

def calculator(expression: str) -> str:
    """Safely evaluate a math expression"""
    try:
        # Only allow safe math operations
        allowed = {
            "__builtins__": {},
            "sqrt": math.sqrt,
            "pow":  math.pow,
            "abs":  abs,
            "round": round
        }
        result = eval(expression, allowed)
        return str(round(result, 6))
    except Exception as e:
        return f"Math error: {str(e)}"

# Add to your tools list
calculator_tool = {
    "type": "function",
    "function": {
        "name": "calculator",
        "description": "Evaluate mathematical expressions. "
                      "Use for ANY calculation — never do math in your head.",
        "parameters": {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "Math expression e.g. '2847 * 9134' or 'sqrt(144)'"
                }
            },
            "required": ["expression"]
        }
    }
}

available_functions["calculator"] = calculator
tools.append(calculator_tool)

# Now test it
run_agent("What is 2847 multiplied by 9134?")
# Model calls calculator → gets exact answer → reports correctly

