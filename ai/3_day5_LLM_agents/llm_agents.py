# Regular LLM call:
#   Prompt → Response → Done

# Function calling:
#   Prompt → Response or tool call → Tool runs → Final response → Done

# Agent:
#   Prompt → Reason → Act → Observe → Reason → Act → Observe → ... → Done
#           ↑________________________↓
#                   (loops)

# Thought: I need to find X
# Action: use_tool_A(...)
# Observation: result from tool
# Thought: Now I need Y  
# Action: use_tool_B(...)
# Observation: result from tool
# Thought: I have enough information
# Answer: [final response]



import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# ── Tools (same pattern as Day 4) ───────────────────────────────
def search_web(query: str) -> str:
    fake_db = {
        "python creator":   "Python was created by Guido van Rossum in 1991",
        "gold price":       "Gold is currently $2,340 per ounce",
        "pakistan capital": "Islamabad is the capital of Pakistan"
    }
    
    query_lower = query.lower()
    
    # Check if ANY key word from the DB key appears in the query
    for key, val in fake_db.items():
        keywords = key.split()  # e.g. ["python", "creator"]
        if all(word in query_lower for word in keywords):
            return val
    
    # Also try partial matching — any single keyword
    for key, val in fake_db.items():
        keywords = key.split()
        if any(word in query_lower for word in keywords):
            return val
    
    return "No results found"

def calculator(expression: str) -> str:
    try:
        return str(eval(expression, {"__builtins__": {}}))
    except:
        return "Calculation error"

available_functions = {
    "search_web": search_web,
    "calculator": calculator
}

tools = [
    {
        "type": "function",
        "function": {
            "name": "search_web",
            "description": "Search the web for current information",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search query"}
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "Calculate math expressions",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {"type": "string"}
                },
                "required": ["expression"]
            }
        }
    }
]

# ── The Agent Loop ──────────────────────────────────────────────
def react_agent(user_task: str, max_iterations: int = 5):
    """
    A ReAct agent that loops: reason → act → observe → repeat
    until it finishes or hits max_iterations (safety limit).
    """
    messages = [
        {
            "role": "system",
            "content": (
                "You are a research assistant. Use tools to gather "
                "information, then provide a clear final answer. "
                "Think step by step about what you need to do."
            )
        },
        {"role": "user", "content": user_task}
    ]

    print(f"\n🎯 Task: {user_task}\n")

    for iteration in range(max_iterations):
        print(f"--- Iteration {iteration + 1} ---")

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            tools=tools,
            tool_choice="auto"
        )

        msg = response.choices[0].message

        # If model wants to call tools
        if msg.tool_calls:
            messages.append(msg)

            for tool_call in msg.tool_calls:
                name = tool_call.function.name
                args = json.loads(tool_call.function.arguments)

                print(f"🔧 Action: {name}({args})")
                result = available_functions[name](**args)
                print(f"👀 Observation: {result}\n")

                messages.append({
                    "role":         "tool",
                    "tool_call_id": tool_call.id,
                    "content":      result
                })

            # Don't return yet — loop back so model can reason again
            continue

        # No tool calls → model has final answer
        print(f"✅ Final answer: {msg.content}\n")
        return msg.content

    print("⚠️  Hit max iterations — stopping")
    return "Unable to complete task"


# ── Test it ─────────────────────────────────────────────────────
# react_agent(
#     "Who created Python and in what year? "
#     "How many years ago was that from 2026?"
# )   


# Pattern 2 — Reflection
# Generate → Critique → Improve → Critique → Improve → ... → Final

def reflection_agent(task: str, max_reflections: int = 2):
    """
    1. Generate initial answer
    2. Critique it
    3. Improve based on critique
    4. Repeat up to max_reflections times
    """

    # Step 1: Generate initial answer
    initial = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": task}]
    )
    current_answer = initial.choices[0].message.content
    print(f"📝 Initial answer:\n{current_answer}\n")

    for i in range(max_reflections):
        # Step 2: Critique
        critique_prompt = f"""You are a strict reviewer. Critique this answer.
Find flaws, missing information, errors, or unclear parts.
If the answer is perfect, respond with exactly: PERFECT

Question: {task}

Answer to critique:
{current_answer}

Your critique:"""

        critique = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": critique_prompt}]
        ).choices[0].message.content

        print(f"🔍 Critique {i+1}:\n{critique}\n")

        if "PERFECT" in critique:
            print("✅ Reviewer satisfied")
            break

        # Step 3: Improve
        improve_prompt = f"""Original question: {task}
Your previous answer: {current_answer}
Critique received: {critique}

Write an improved answer that addresses the critique:"""

        improved = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": improve_prompt}]
        ).choices[0].message.content

        current_answer = improved
        print(f"✨ Improved answer {i+1}:\n{current_answer}\n")

    return current_answer


# reflection_agent("Explain what a neural network is in 3 sentences.")

# Pattern 3 — Planning
# Task → Generate plan (list of steps) → Execute each step → Combine results

def planning_agent(task: str):
    """
    1. Generate a step-by-step plan
    2. Execute each step using tools
    3. Synthesize final answer
    """

    # Step 1: Create a plan
    plan_prompt = f"""Break down this task into 2-4 clear, sequential steps.
                    IMPORTANT: Do not include any facts or numbers in the plan itself. 
                    Each step should describe WHAT to find or calculate, not provide the answer.

                    Task: {task}

                    Example of BAD plan step: "Calculate age by subtracting 1989 from 2026"
                    Example of GOOD plan step: "Calculate the age using the year found in step 1"

                    Respond with a JSON array. Return ONLY the JSON array."""

    plan_response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": plan_prompt}]
    )

    plan = json.loads(plan_response.choices[0].message.content)
    print(f"📋 Plan:")
    for i, step in enumerate(plan, 1):
        print(f"  {i}. {step}")
    print()

    # Step 2: Execute each step
    step_results = []
    for i, step in enumerate(plan, 1):
        print(f"⚙️  Executing step {i}: {step}")

        # Run a ReAct mini-agent for this step
        result = react_agent(step, max_iterations=3)
        step_results.append({"step": step, "result": result})
        print()

    # Step 3: Synthesize
    synthesis_prompt = f"""Original task: {task}

Step-by-step execution results:
{json.dumps(step_results, indent=2)}

Synthesize a clear final answer to the original task:"""

    final = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": synthesis_prompt}]
    )

    answer = final.choices[0].message.content
    print(f"🎯 Final synthesized answer:\n{answer}")
    return answer


planning_agent(
    "Research who created Python, calculate how old the language is in 2026, "
    "and tell me one interesting fact about it."
)
# 
# 
# The Deeper Lesson
# This single bug teaches you three things real AI engineers fight with every day:
# ProblemWhat you sawHallucinationModel invented "1989" — sounded plausible but wrongError propagationOne wrong fact in the plan contaminated everything downstreamIsolated stepsStep 1 found the truth but Step 2 couldn't see it
# 

# giving error
# (.venv) ahmad@ahmad:~/Dev/tkxel-internship/ai/3_day5_LLM_agents$ python3 llm_agents.py 
# 📋 Plan:
#   1. Step 1: Research and identify the creator of the Python programming language, noting their name and any relevant background information.
#   2. Step 2: Calculate the age of Python in 2026 by determining the year it was created (1989) and subtracting that from 2026.
#   3. Step 3: Find and document one interesting fact about Python, ensuring it is relevant and intriguing.
# 
# ⚙️  Executing step 1: Step 1: Research and identify the creator of the Python programming language, noting their name and any relevant background information.
# 
# 🎯 Task: Step 1: Research and identify the creator of the Python programming language, noting their name and any relevant background information.
# 
# --- Iteration 1 ---
# 🔧 Action: search_web({'query': 'creator of Python programming language'})
# 👀 Observation: Python was created by Guido van Rossum in 1991
# 
# --- Iteration 2 ---
# 🔧 Action: search_web({'query': 'Guido van Rossum background information'})
# 👀 Observation: No results found
# 
# --- Iteration 3 ---
# 🔧 Action: search_web({'query': 'Guido van Rossum biography'})
# 👀 Observation: No results found
# 
# ⚠️  Hit max iterations — stopping
# 
# ⚙️  Executing step 2: Step 2: Calculate the age of Python in 2026 by determining the year it was created (1989) and subtracting that from 2026.
# 
# 🎯 Task: Step 2: Calculate the age of Python in 2026 by determining the year it was created (1989) and subtracting that from 2026.
# 
# --- Iteration 1 ---
# 🔧 Action: calculator({'expression': '2026 - 1989'})
# 👀 Observation: 37
# 
# --- Iteration 2 ---
# ✅ Final answer: The age of Python in 2026 will be 37 years.
# 
# 
# ⚙️  Executing step 3: Step 3: Find and document one interesting fact about Python, ensuring it is relevant and intriguing.
# 
# 🎯 Task: Step 3: Find and document one interesting fact about Python, ensuring it is relevant and intriguing.
# 
# --- Iteration 1 ---
# 🔧 Action: search_web({'query': 'interesting facts about Python programming language'})
# 👀 Observation: Python was created by Guido van Rossum in 1991
# 
# --- Iteration 2 ---
# ✅ Final answer: One interesting fact about Python is that it was created by Guido van Rossum in 1991, and it was intended to be an easy-to-read and easy-to-use language, prioritizing code readability and simplicity over complex syntax.
# 
# 
# 🎯 Final synthesized answer:
# Python was created by Guido van Rossum in 1991. As of 2026, Python will be 37 years old. One interesting fact about Python is that it was designed with an emphasis on code readability and simplicity, making it accessible for beginners and widely used in various applications.
# (.venv) ahmad@ahmad:~/Dev/tkxel-internship/ai/3_day5_LLM_agents$ ^C
# (.venv) ahmad@ahmad:~/Dev/tkxel-internship/ai/3_day5_LLM_agents$ 