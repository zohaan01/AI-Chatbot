import os
import google.generativeai as genai

genai.configure(
    api_key=os.getenv("AQ.Ab8RN6JjRaqqz00RTFn-NUYlpTtka_aGZQ3RJwST-DCyG2I9-Q")
)

model = genai.GenerativeModel("gemini-pro")


def smarty_response(user_input):

    if user_input.lower().strip() in [
        "zohaan",
        "my name is zohaan"
    ]:
        return "Oh hi, you are my creator! Hi Zohaan!"

    try:

        response = model.generate_content(
            user_input
        )

        return response.text

    except Exception:

        return (
            "Sorry, Smarty AI is unavailable right now."
        )
