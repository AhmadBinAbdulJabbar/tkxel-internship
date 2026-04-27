import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# ── Tools ────────────────────────────────────────────────────────
def search_web(query: str) -> str:
    """Smarter fake search — matches on any keyword from the DB keys."""
    fake_db = {
        "python creator":    "Python was created by Guido van Rossum in 1991",
        "python history":    "Python was first released on February 20, 1991",
        "python facts":      "Python is named after Monty Python's Flying Circus, not the snake",
        "gold price":        "Gold is currently $2,340 per ounce",
        "pakistan capital":  "Islamabad is the capital of Pakistan",
        "guido van rossum":  "Guido van Rossum is a Dutch programmer, born 1956, "
                             "known as Python's Benevolent Dictator For Life until 2018"
    }

    query_lower = query.lower()

    # Strict match first — all keywords present
    for key, val in fake_db.items():
        keywords = key.split()
        if all(word in query_lower for word in keywords):
            return val

    # Loose match — any keyword present
    for key, val in fake_db.items():
        keywords = key.split()
        if any(word in query_lower for word in keywords):
            return val

    return "No results found"


def calculator(expression: str) -> str:
    """Safely evaluate a math expression."""
    try:
        return str(eval(expression, {"__builtins__": {}}))
    except Exception as e:
        return f"Calculation error: {e}"


available_functions = {
    "search_web": search_web,
    "calculator": calculator
}

tools = [
    {
        "type": "function",
        "function": {
            "name": "search_web",
            "description": "Search the web for current factual information. "
                           "Always use this to verify dates, names, and facts "
                           "before calculating with them.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query"
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "Calculate math expressions. Only use with "
                           "verified numbers, never guessed ones.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "Math expression e.g. '2026 - 1991'"
                    }
                },
                "required": ["expression"]
            }
        }
    }
]


# ── ReAct Agent (reused for each step) ───────────────────────────
def react_agent(user_task: str, max_iterations: int = 5) -> str:
    """A ReAct agent that loops: reason → act → observe → repeat."""
    messages = [
        {
            "role": "system",
            "content": (
                "You are a research assistant. Use tools to gather information, "
                "then provide a clear final answer. "
                "Always verify facts with search_web before doing calculations."
            )
        },
        {"role": "user", "content": user_task}
    ]

    print(f"\n🎯 Task: {user_task}")

    for iteration in range(max_iterations):
        print(f"--- Iteration {iteration + 1} ---")

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            tools=tools,
            tool_choice="auto"
        )

        msg = response.choices[0].message

        if msg.tool_calls:
            messages.append(msg)

            for tool_call in msg.tool_calls:
                name = tool_call.function.name
                args = json.loads(tool_call.function.arguments)

                print(f"🔧 Action: {name}({args})")
                result = available_functions[name](**args)
                print(f"👀 Observation: {result}")

                messages.append({
                    "role":         "tool",
                    "tool_call_id": tool_call.id,
                    "content":      result
                })
            continue

        print(f"✅ Step result: {msg.content}\n")
        return msg.content

    print("⚠️  Hit max iterations — stopping\n")
    return "Step could not be completed"


# ── Planning Agent (FIXED) ───────────────────────────────────────
# def planning_agent(task: str) -> str:
#     """
#     A planning agent with all three fixes:
#     1. Plan contains NO facts — only what to do
#     2. Each step sees previous step results
#     3. Final answer goes through a reflection / fact-check pass
#     """

#     # ── FIX 1: Plan must not contain facts ───────────────────────
#     plan_prompt = f"""Break down this task into 2-4 clear, sequential steps.

# CRITICAL RULES:
# - Do NOT include any specific facts, numbers, dates, or names in the plan
# - Each step describes WHAT to find or calculate, not the answer itself
# - Later steps should reference results from earlier steps

# BAD step:  "Calculate the age by subtracting 1989 from 2026"
# GOOD step: "Calculate the age using the year found in step 1"

# BAD step:  "Search for Guido van Rossum's background"
# GOOD step: "Search for background info on the creator found in step 1"

# Task: {task}

# Respond with a JSON array of step descriptions.
# Return ONLY the JSON array, no markdown, no explanation."""

#     plan_response = client.chat.completions.create(
#         model="gpt-4o-mini",
#         messages=[{"role": "user", "content": plan_prompt}]
#     )

#     raw_plan = plan_response.choices[0].message.content.strip()

#     # Strip code fences if the model added them
#     if raw_plan.startswith("```"):
#         raw_plan = raw_plan.split("```")[1]
#         if raw_plan.startswith("json"):
#             raw_plan = raw_plan[4:]
#         raw_plan = raw_plan.strip()

#     plan = json.loads(raw_plan)

#     print("📋 Plan:")
#     for i, step in enumerate(plan, 1):
#         print(f"  {i}. {step}")

#     # ── FIX 2: Pass previous step results forward ────────────────
#     step_results = []
#     for i, step in enumerate(plan, 1):
#         print(f"\n⚙️  Executing step {i}")

#         # Build context from previous steps
#         context = ""
#         if step_results:
#             context = "\n\nResults from previous steps (use these — do NOT guess):\n"
#             for j, prev in enumerate(step_results, 1):
#                 context += f"Step {j} result: {prev['result']}\n"

#         enriched_step = f"{step}{context}"

#         result = react_agent(enriched_step, max_iterations=4)
#         step_results.append({"step": step, "result": result})

#     # ── Synthesis ────────────────────────────────────────────────
#     synthesis_prompt = f"""Original task: {task}

# Step-by-step execution results:
# {json.dumps(step_results, indent=2)}

# Synthesize a clear final answer to the original task using ONLY 
# the facts from the step results above. Do not add unverified facts."""

#     synthesis = client.chat.completions.create(
#         model="gpt-4o-mini",
#         messages=[{"role": "user", "content": synthesis_prompt}]
#     )
#     draft_answer = synthesis.choices[0].message.content

#     # ── FIX 3: Reflection / fact-check pass ──────────────────────
#     print("\n🔍 Running fact-check on draft answer...")

#     critique_prompt = f"""Check this answer for factual errors, inconsistencies, 
# or unverified claims.

# Task: {task}

# Draft answer:
# {draft_answer}

# Evidence gathered during research:
# {json.dumps([{'step': r['step'], 'result': r['result']} for r in step_results], indent=2)}

# If the draft answer is fully supported by the evidence, respond with:
# VERIFIED: [repeat the draft answer exactly]

# If there are errors, respond with:
# CORRECTED: [the corrected answer]"""

#     critique = client.chat.completions.create(
#         model="gpt-4o-mini",
#         messages=[{"role": "user", "content": critique_prompt}]
#     ).choices[0].message.content

#     # Strip the prefix
#     if critique.startswith("VERIFIED:"):
#         final = critique.replace("VERIFIED:", "", 1).strip()
#         print("✅ Fact-check passed")
#     elif critique.startswith("CORRECTED:"):
#         final = critique.replace("CORRECTED:", "", 1).strip()
#         print("⚠️  Fact-check found issues — using corrected version")
#     else:
#         final = critique

#     print(f"\n🎯 Final answer:\n{final}\n")
#     return final


def planning_agent(task: str) -> str:
    """
    Planning agent with fact-free plans, context propagation,
    original-task preservation, and a reflection pass.
    """

    # ── Plan ─────────────────────────────────────────────────────
    plan_prompt = f"""Break down this task into 2-4 clear, sequential steps.

CRITICAL RULES:
- Do NOT include any specific facts, numbers, dates, or names in the plan
- Each step describes WHAT to find or calculate, not the answer itself
- Later steps should reference results from earlier steps
- Each step must stand alone — do not use vague references like 
  "the year identified" without saying which step it came from

BAD step:  "Calculate the age by subtracting 1989 from 2026"
GOOD step: "Calculate the age using the year found in step 1 and the 
           target year from the original task"

Task: {task}

Respond with a JSON array of step descriptions.
Return ONLY the JSON array, no markdown, no explanation."""

    plan_response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": plan_prompt}]
    )

    raw_plan = plan_response.choices[0].message.content.strip()

    if raw_plan.startswith("```"):
        raw_plan = raw_plan.split("```")[1]
        if raw_plan.startswith("json"):
            raw_plan = raw_plan[4:]
        raw_plan = raw_plan.strip()

    plan = json.loads(raw_plan)

    print("📋 Plan:")
    for i, step in enumerate(plan, 1):
        print(f"  {i}. {step}")

    # ── Execute each step with FULL context ──────────────────────
    step_results = []
    for i, step in enumerate(plan, 1):
        print(f"\n⚙️  Executing step {i}")

        # ALWAYS show the original task — never lose it
        context = f"\n\nORIGINAL TASK (always refer back to this): {task}\n"

        if step_results:
            context += "\nResults from previous steps (use these — do NOT guess):\n"
            for j, prev in enumerate(step_results, 1):
                context += f"Step {j} result: {prev['result']}\n"

        enriched_step = f"Current step: {step}{context}"

        result = react_agent(enriched_step, max_iterations=4)
        step_results.append({"step": step, "result": result})

    # ── Synthesis ────────────────────────────────────────────────
    synthesis_prompt = f"""Original task: {task}

Step-by-step execution results:
{json.dumps(step_results, indent=2)}

Synthesize a clear final answer to the ORIGINAL TASK using only 
the facts from the step results above. 
Make sure your answer addresses every part of the original task 
exactly as stated — including any specific years, dates, or constraints."""

    synthesis = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": synthesis_prompt}]
    )
    draft_answer = synthesis.choices[0].message.content

    # ── Fact-check ───────────────────────────────────────────────
    print("\n🔍 Running fact-check on draft answer...")

    critique_prompt = f"""Verify this answer is correct and complete.

Original task: {task}

Draft answer:
{draft_answer}

Evidence gathered during research:
{json.dumps([{'step': r['step'], 'result': r['result']} for r in step_results], indent=2)}

Check for:
1. Factual errors — do the facts match the evidence?
2. Missing parts — does the answer address every part of the ORIGINAL TASK?
3. Wrong assumptions — did the agent use the correct year, date, or constraint 
   from the original task?

If perfect, respond with:
VERIFIED: [repeat the draft exactly]

If there are issues, respond with:
CORRECTED: [clean, concise corrected answer that fixes all issues]"""

    critique = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": critique_prompt}]
    ).choices[0].message.content

    if critique.startswith("VERIFIED:"):
        final = critique.replace("VERIFIED:", "", 1).strip()
        print("✅ Fact-check passed")
    elif critique.startswith("CORRECTED:"):
        final = critique.replace("CORRECTED:", "", 1).strip()
        print("⚠️  Fact-check found issues — using corrected version")
    else:
        final = critique

    print(f"\n🎯 Final answer:\n{final}\n")
    return final

# Memory — How Agents Remember
# Short-Term Memory (Conversation History)
class ConversationMemory:
    def __init__(self, max_messages: int = 20):
        self.messages     = []
        self.max_messages = max_messages

    def add(self, role: str, content: str):
        self.messages.append({"role": role, "content": content})
        # Trim if too long — keep system message + recent messages
        if len(self.messages) > self.max_messages:
            system_msgs = [m for m in self.messages if m["role"] == "system"]
            recent      = self.messages[-(self.max_messages - len(system_msgs)):]
            self.messages = system_msgs + recent

    def get(self) -> list:
        return self.messages


# Long-Term Memory (Across Sessions)
import json

class LongTermMemory:
    def __init__(self, filepath: str = "memory.json"):
        self.filepath = filepath
        try:
            with open(filepath) as f:
                self.facts = json.load(f)
        except FileNotFoundError:
            self.facts = {}

    def remember(self, key: str, value: str):
        self.facts[key] = value
        self._save()

    def recall(self, key: str) -> str:
        return self.facts.get(key, "No memory of that")

    def _save(self):
        with open(self.filepath, "w") as f:
            json.dump(self.facts, f, indent=2)

# Usage
memory = LongTermMemory()
# memory.remember("user_name", "Ahmad")
# memory.remember("user_city", "Rawalpindi")

# Next session — still there
print(memory.recall("user_name"))  # Ahmad
print(memory.recall("user_city"))  # Rawalpindi


# Human-in-the-Loop

def execute_with_approval(tool_name: str, args: dict) -> str:
    """Ask human before executing sensitive tools"""
    
    sensitive_tools = ["send_email", "make_payment", "delete_data"]
    
    if tool_name in sensitive_tools:
        print(f"\n⚠️  Agent wants to call: {tool_name}({args})")
        approval = input("Approve? (yes/no): ").strip().lower()
        
        if approval != "yes":
            return "User denied this action"
    
    # Execute the tool
    return available_functions[tool_name](**args)

# Simple summarization example:
def summarize_old_messages(messages: list, keep_recent: int = 6) -> list:
    """Keep system message + summary of old + last N messages"""
    
    if len(messages) <= keep_recent + 1:
        return messages
    
    # Split: system + old + recent
    system_msg = messages[0] if messages[0]["role"] == "system" else None
    old        = messages[1:-keep_recent] if system_msg else messages[:-keep_recent]
    recent     = messages[-keep_recent:]
    
    # Summarize the old middle part
    old_text = "\n".join(f"{m['role']}: {m['content']}" for m in old)
    
    summary_response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{
            "role": "user",
            "content": f"Summarize this conversation concisely:\n\n{old_text}"
        }]
    )
    summary = summary_response.choices[0].message.content
    
    # Rebuild message list
    new_messages = []
    if system_msg:
        new_messages.append(system_msg)
    new_messages.append({
        "role":    "system",
        "content": f"Earlier conversation summary: {summary}"
    })
    new_messages.extend(recent)
    
    return new_messages




# ── Run ──────────────────────────────────────────────────────────
if __name__ == "__main__":
    planning_agent(
        "Research who created Python, calculate how old the language is in 2026, "
        "and tell me one interesting fact about it."
    )





# When to Use Each Pattern

# Is it a single question with a clear answer?
#     → Just use function calling (Day 4), not a full agent

# Does it need multiple steps but the path is clear?
#     → ReAct agent

# Does quality matter more than speed?
#     → Reflection (generate → critique → improve)

# Is it complex with many substeps?
#     → Planning agent (plan first, execute sequentially)

# Does the action have real-world consequences?
#     → Add human-in-the-loop approval

# Will it run for a long time / many turns?
#     → Add memory management + summarization