from flask import Flask, request
from smart_brain import smarty_response

app = Flask(__name__)


@app.route("/")
def home():

    return """
    <html>

    <head>

        <title>Smarty AI</title>

        <style>

        body {
            font-family: Arial, sans-serif;
            max-width: 800px;
            margin: auto;
            padding: 20px;
            background-color: #f5f5f5;
        }

        h1 {
            color: blue;
        }

        input {
            width: 70%;
            padding: 10px;
        }

        button {
            padding: 10px;
        }

        </style>

    </head>

    <body>

        <h1>Smarty AI</h1>

        <p>Hello, my name is Smarty!</p>

        <p>I can:</p>

        <ul>
            <li>Answer questions</li>
            <li>Solve math</li>
            <li>Translate to French</li>
            <li>Search knowledge</li>
        </ul>

        <form action="/chat" method="post">

            <input
                name="message"
                placeholder="Ask Smarty something..."
                required
             >

            <button type="submit">
                Send
            </button>

        </form>

    </body>

    </html>
    """


@app.route("/chat", methods=["POST"])
def chat():

    user_message = request.form["message"]

    response = smarty_response(
        user_message
    )

    return f"""
    <html>

    <body>

        <h2>You:</h2>

        <p>{user_message}</p>

        <h2>Smarty:</h2>

        <p>{response}</p>

        <br>

        <a href="/">Ask another question</a>

    </body>

    </html>
    """


if __name__ == "__main__":
    app.run(debug=True)