import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

# Load private keys
env_path = Path(__file__).resolve().parent / ".env"

load_dotenv(env_path, override=True)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY or GROQ_API_KEY == "REPLACE_ME":
    raise RuntimeError(
        "GROQ_API_KEY is missing! Check your .env file."
    )

client = OpenAI(
    api_key=GROQ_API_KEY,
    base_url="https://api.groq.com/openai/v1"
)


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


def smarty_response(user_input, history=None):

    normalized = user_input.lower().strip()

    if normalized in ["zohaan", "my name is zohaan"]:
        return "🤩🔥 Hey Zohaan! My awesome creator! 🤖💙"

    try:
        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            }
        ]

        # Give Smarty conversation memory
        for item in (history or [])[-20:]:

            messages.append({
                "role": "user",
                "content": item["user"]
            })

            messages.append({
                "role": "assistant",
                "content": item["smarty"]
            })

        messages.append({
            "role": "user",
            "content": user_input
        })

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

        answer = response.choices[0].message.content

        return answer or "🤖 Sorry! I couldn't generate an answer!"

    except Exception as e:

        print("Smarty API Error:", repr(e))

        return (
            "😅 Oops! Something went wrong. "
            "Please try again! 🤖"
        )