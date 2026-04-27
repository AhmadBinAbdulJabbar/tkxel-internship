"""
main.py — Interactive CLI for the research agent with memory.
"""

import json
from dotenv import load_dotenv

load_dotenv()

from agent import run_agent


def main():
    print("\n" + "="*60)
    print("  🔬 Research Agent")
    print("="*60)
    print("  Type your question, 'quit' to exit, 'log' for last log,")
    print("  'reset' to clear conversation memory.\n")

    last_log = None
    conversation = None   # starts empty, grows each turn

    while True:
        try:
            user_input = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            break

        if not user_input:
            continue

        if user_input.lower() == "quit":
            print("Goodbye!")
            break

        if user_input.lower() == "log":
            if last_log:
                print("\n📜 Last execution log:")
                print(json.dumps(last_log, indent=2))
            else:
                print("\nNo previous tasks yet.")
            continue

        if user_input.lower() == "reset":
            conversation = None
            print("\n🔄 Conversation memory cleared.\n")
            continue

        # Pass conversation forward, receive it back updated
        answer, log, conversation = run_agent(
            user_input,
            conversation_history=conversation,
            verbose=True
        )
        last_log = log

        print(f"\n{'='*60}")
        print(f"📝 Answer: {answer}")
        print(f"{'='*60}\n")


if __name__ == "__main__":
    main()