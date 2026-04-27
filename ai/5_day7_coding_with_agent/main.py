"""
main.py — Interactive CLI for the research agent with memory.
"""

import argparse
import asyncio
import json
from dotenv import load_dotenv

load_dotenv()

from agent import run_agent
from tools import close_http_session


def _parse_args():
    parser = argparse.ArgumentParser(description="Interactive research agent.")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show which tools would be called without executing them.",
    )
    return parser.parse_args()


async def async_main():
    args = _parse_args()
    dry_run = args.dry_run

    print("\n" + "="*60)
    print("  🔬 Research Agent" + ("  [DRY RUN]" if dry_run else ""))
    print("="*60)
    print("  Type your question, 'quit' to exit, 'log' for last log,")
    print("  'reset' to clear conversation memory.\n")
    if dry_run:
        print("  ** Dry-run mode: tools will be shown but not executed. **\n")

    last_log = None
    conversation = None   # starts empty, grows each turn

    loop = asyncio.get_event_loop()
    while True:
        try:
            user_input = await loop.run_in_executor(None, input, "You: ")
            user_input = user_input.strip()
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
        answer, log, conversation = await run_agent(
            user_input,
            conversation_history=conversation,
            verbose=True,
            dry_run=dry_run,
        )
        last_log = log

        print(f"\n{'='*60}")
        print(f"📝 Answer: {answer}")
        print(f"{'='*60}\n")

    await close_http_session()


def main():
    asyncio.run(async_main())


if __name__ == "__main__":
    main()
