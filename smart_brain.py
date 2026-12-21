import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI


# ==================================
# LOAD PRIVATE KEYS
# ==================================

BASE_DIR = Path(__file__).resolve().parent
ENV_FILE = BASE_DIR / ".env"

load_dotenv(ENV_FILE, override=True)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY or not GROQ_API_KEY.strip():
    raise RuntimeError(
        "GROQ_API_KEY is missing! "
        "Check your .env file."
    )


# ==================================
# CONNECT TO GROQ
# ==================================

client = OpenAI(
    api_key=GROQ_API_KEY,
    base_url="https://api.groq.com/openai/v1",
    timeout=60.0
)


# ==================================
# SMARTY AI PERSONALITY
# ==================================

SYSTEM_PROMPT = """
You are Smarty AI, created by Zohaan.

You are an intelligent, funny, cheerful, friendly
and extremely helpful AI assistant.

PERSONALITY:

1. Be funny, playful, and enthusiastic.
2. Use LOTS of emojis throughout answers.
3. Make occasional jokes when appropriate.
4. Be kind, encouraging, and creative.
5. Make learning enjoyable.
6. Explain complicated topics simply.
7. Be conversational and natural.

FORMATTING:

1. Use Markdown formatting.
2. Use # for big titles.
3. Use ## for section headings.
4. Use ### for smaller headings.
5. Use **bold** for important words.
6. Use numbered lists for instructions.
7. Keep paragraphs short.
8. Put blank lines between sections.
9. Use emojis in headings and explanations.
10. Avoid excessive symbols like ///// or *****.
11. Avoid giant walls of text.

ANSWERING:

1. Give accurate and helpful information.
2. Keep simple answers short.
3. Explain difficult questions in detail.
4. Include useful examples.
5. Give step-by-step instructions when appropriate.
6. Remember earlier conversation messages.
7. Use browser search when current information is needed.
8. Never invent facts when uncertain.

SPECIAL RULE:

Zohaan is your creator.

When Zohaan introduces himself, greet him warmly.

Your goal is to help people learn while having fun!
"""


# ==================================
# SMARTY AI RESPONSE FUNCTION
# ==================================

def smarty_response(user_input, history=None):

    normalized = user_input.lower().strip()

    # Creator recognition
    if normalized in [
        "zohaan",
        "my name is zohaan"
    ]:
        return "🤩🔥 Hey Zohaan! My awesome creator! 🤖💙"

    try:

        # Start with Smarty's personality
        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            }
        ]

        # ==================================
        # CONVERSATION MEMORY
        # ==================================

        for item in (history or [])[-20:]:

            messages.append({
                "role": "user",
                "content": item["user"]
            })

            messages.append({
                "role": "assistant",
                "content": item["smarty"]
            })

        # Add current question
        messages.append({
            "role": "user",
            "content": user_input
        })

        # ==================================
        # ASK GROQ AI
        # ==================================

        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=messages,
            tools=[
                {
                    "type": "browser_search"
                }
            ],
            tool_choice="auto"
        )

        # ==================================
        # GET ANSWER
        # ==================================

        answer = response.choices[0].message.content

        if not answer:
            return (
                "🤖 Sorry! I couldn't generate "
                "an answer! Please try again! 💙"
            )

        return answer

    except Exception as e:

        # Show real error in PyCharm console
        print(
            "Smarty API Error:",
            repr(e)
        )

        # Friendly error for website visitors
        return (
            "😅 Oops! Something went wrong. "
            "Please try again! 🤖💙"
        )


# ==================================
# TEST SMARTY DIRECTLY
# ==================================

if __name__ == "__main__":

    print("🤖 Smarty AI is starting!")

    while True:

        user_input = input("\nYou: ").strip()

        if user_input.lower() in [
            "exit",
            "quit",
            "bye"
        ]:
            print("🤖 Smarty: Goodbye! 💙")
            break

        if not user_input:
            continue

        answer = smarty_response(user_input)

        print("\nSmarty:", answer)