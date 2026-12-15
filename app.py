from flask import Flask, request, session
from smart_brain import smarty_response

app = Flask(__name__)
app.secret_key = "zohaan_smarty_secret"


@app.route("/")
def home():

    session["history"] = []

    return """
    <html>
    <head>

    <title>Zohaan's Smarty AI</title>

    <style>

    body{
        background:#000000;
        color:white;
        font-family:Segoe UI,sans-serif;
        margin:0;
    }

    .header{
        text-align:center;
        font-size:50px;
        font-weight:bold;
        padding:30px;
    }

    .chat{
        max-width:1000px;
        margin:auto;
        padding:20px;
        padding-bottom:120px;
        font-size:20px;
        line-height:1.8;
    }

    .form{
        position:fixed;
        bottom:0;
        left:0;
        right:0;
        background:#111111;
        padding:20px;
        text-align:center;
        border-top:1px solid #333;
    }

    input{
        width:80%;
        padding:18px;
        border-radius:25px;
        border:none;
        background:#222;
        color:white;
        font-size:18px;
    }

    button{
        padding:18px 25px;
        border:none;
        border-radius:25px;
        background:#2563eb;
        color:white;
        font-size:18px;
        cursor:pointer;
    }

    </style>

    </head>

    <body>

    <div class="header">
        Zohaan's Smarty AI
    </div>

    <div class="chat">
        Hello! I'm Smarty. Ask me anything.
    </div>

    <div class="form">

        <form action="/chat" method="post">

            <input
                name="message"
                placeholder="Message Smarty..."
                required>

            <button type="submit">
                Send
            </button>

        </form>

    </div>

    </body>
    </html>
    """


@app.route("/chat", methods=["POST"])
def chat():

    user_message = request.form["message"]

    response = smarty_response(user_message)

    history = session.get("history", [])

    history.append(
        {
            "user": user_message,
            "smarty": response
        }
    )

    session["history"] = history

    messages = ""

    for item in history:

        messages += f"""
        <p><b>You:</b> {item['user']}</p>

        <p><b>Smarty:</b> {item['smarty']}</p>

        <br>
        """

    return f"""
    <html>
    <head>

    <title>Zohaan's Smarty AI</title>

    <style>

    body{{
        background:#000000;
        color:white;
        font-family:Segoe UI,sans-serif;
        margin:0;
    }}

    .header{{
        text-align:center;
        font-size:50px;
        font-weight:bold;
        padding:30px;
    }}

    .chat{{
        max-width:1000px;
        margin:auto;
        padding:20px;
        padding-bottom:120px;
        font-size:20px;
        line-height:1.8;
    }}

    .form{{
        position:fixed;
        bottom:0;
        left:0;
        right:0;
        background:#111111;
        padding:20px;
        text-align:center;
        border-top:1px solid #333;
    }}

    input{{
        width:80%;
        padding:18px;
        border-radius:25px;
        border:none;
        background:#222;
        color:white;
        font-size:18px;
    }}

    button{{
        padding:18px 25px;
        border:none;
        border-radius:25px;
        background:#2563eb;
        color:white;
        font-size:18px;
        cursor:pointer;
    }}

    </style>

    </head>

    <body>

    <div class="header">
        Zohaan's Smarty AI
    </div>

    <div class="chat">
        {messages}
    </div>

    <div class="form">

        <form action="/chat" method="post">

            <input
                name="message"
                placeholder="Message Smarty..."
                required>

            <button type="submit">
                Send
            </button>

        </form>

    </div>

    <script>

    window.onload = function() {{

        window.scrollTo(
            0,
            document.body.scrollHeight
        );

    }};

    </script>

    </body>
    </html>
    """


if __name__ == "__main__":
    app.run(debug=True)
