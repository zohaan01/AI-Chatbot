from openai import OpenAI

client = OpenAI(
    api_key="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",
    base_url="https://api.groq.com/openai/v1"
)

def smarty_response(user_input):

    if user_input.lower().strip() in [
        "zohaan",
        "my name is zohaan"
    ]:
        return "Oh hi, you are my creator! Hi Zohaan!"

    try:

        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {
                    "role": "user",
                    "content": user_input
                }
            ]
        )

        return response.choices[0].message.content

    except Exception as e:

        return str(e)
