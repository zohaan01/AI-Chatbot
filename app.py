import os
from pathlib import Path

import markdown
import nh3

from dotenv import load_dotenv
from flask import (
    Flask,
    request,
    session,
    redirect,
    url_for,
    render_template_string
)

from flask_session import Session
from cachelib.file import FileSystemCache
from markupsafe import Markup


# ==================================
# LOAD PRIVATE KEYS
# ==================================

BASE_DIR = Path(__file__).resolve().parent
ENV_FILE = BASE_DIR / ".env"

load_dotenv(ENV_FILE, override=True)

FLASK_SECRET_KEY = os.getenv("FLASK_SECRET_KEY")

if not FLASK_SECRET_KEY or FLASK_SECRET_KEY == "REPLACE_ME":
    raise RuntimeError(
        "FLASK_SECRET_KEY is missing! Check your .env file."
    )


# ==================================
# CREATE FLASK APPLICATION
# ==================================

app = Flask(__name__)

app.config["SECRET_KEY"] = FLASK_SECRET_KEY
app.config["SESSION_TYPE"] = "cachelib"
app.config["SESSION_PERMANENT"] = True

app.config["SESSION_CACHELIB"] = FileSystemCache(
    cache_dir=str(BASE_DIR / "smarty_sessions"),
    threshold=500
)

Session(app)


# Import Smarty after environment setup
from smart_brain import smarty_response


# ==================================
# FORMAT SMARTY ANSWERS
# ==================================

@app.template_filter("smarty_markdown")
def smarty_markdown(text):

    html = markdown.markdown(
        text or "",
        extensions=["extra", "nl2br"]
    )

    clean_html = nh3.clean(
        html,
        tags={
            "h1", "h2", "h3", "h4",
            "p", "br", "strong", "em",
            "b", "i", "ul", "ol", "li",
            "blockquote", "code", "pre",
            "a", "hr", "table", "thead",
            "tbody", "tr", "th", "td"
        },
        attributes={
            "a": {"href", "title"}
        }
    )

    return Markup(clean_html)


# ==================================
# WEBSITE
# ==================================

PAGE = """
<!DOCTYPE html>
<html lang="en">

<head>

<meta charset="UTF-8">

<meta name="viewport"
content="width=device-width, initial-scale=1.0">

<title>Zohaan's Smarty AI</title>

<style>

* {
    box-sizing: border-box;
}

body {
    background: #000000;
    color: white;
    font-family: "Segoe UI", Arial, sans-serif;
    margin: 0;
}

/* HEADER */

.header {
    text-align: center;
    font-size: 40px;
    font-weight: bold;
    padding: 25px 10px;
    border-bottom: 1px solid #222;
}

.subtitle {
    font-size: 15px;
    color: #999;
    margin-top: 8px;
}

/* CHAT */

.chat {
    max-width: 1000px;
    margin: auto;
    padding: 25px;
    padding-bottom: 160px;
    line-height: 1.7;
}

.welcome {
    text-align: center;
    margin-top: 80px;
}

.welcome h1 {
    color: #60a5fa;
    font-size: 35px;
}

.welcome p {
    font-size: 19px;
    color: #cccccc;
}

/* MESSAGES */

.message {
    margin-bottom: 35px;
    padding-bottom: 25px;
    border-bottom: 1px solid #292929;
}

.user-message {
    background: #1e293b;
    padding: 18px 20px;
    border-radius: 18px;
    margin-bottom: 25px;
    font-size: 17px;
    overflow-wrap: anywhere;
}

.user-label {
    color: #93c5fd;
    font-weight: bold;
    margin-bottom: 8px;
}

.smarty-label {
    color: #60a5fa;
    font-size: 21px;
    font-weight: bold;
    margin-bottom: 18px;
}

.smarty-answer {
    font-size: 18px;
    line-height: 1.8;
    overflow-wrap: anywhere;
}

/* BIG HEADINGS */

.smarty-answer h1 {
    font-size: 34px;
    color: #60a5fa;
    margin-top: 28px;
    margin-bottom: 15px;
    line-height: 1.3;
}

.smarty-answer h2 {
    font-size: 27px;
    color: #93c5fd;
    margin-top: 25px;
    margin-bottom: 14px;
    line-height: 1.4;
}

.smarty-answer h3 {
    font-size: 23px;
    color: #bfdbfe;
    margin-top: 22px;
    margin-bottom: 12px;
}

/* PARAGRAPHS */

.smarty-answer p {
    margin: 12px 0 17px;
}

.smarty-answer strong {
    color: white;
    font-weight: 750;
}

/* LISTS */

.smarty-answer ol,
.smarty-answer ul {
    padding-left: 30px;
    margin-bottom: 20px;
}

.smarty-answer li {
    margin-bottom: 12px;
    padding-left: 5px;
}

.smarty-answer li::marker {
    color: #60a5fa;
    font-weight: bold;
}

/* QUOTES */

.smarty-answer blockquote {
    border-left: 4px solid #3b82f6;
    background: #111827;
    padding: 15px 20px;
    margin: 20px 0;
    border-radius: 8px;
}

/* CODE */

.smarty-answer code {
    background: #1e293b;
    color: #93c5fd;
    padding: 3px 6px;
    border-radius: 5px;
    font-family: Consolas, monospace;
}

.smarty-answer pre {
    background: #111827;
    padding: 18px;
    border-radius: 12px;
    overflow-x: auto;
}

.smarty-answer pre code {
    background: transparent;
    padding: 0;
}

.smarty-answer a {
    color: #60a5fa;
}

.smarty-answer table {
    border-collapse: collapse;
    max-width: 100%;
    display: block;
    overflow-x: auto;
}

.smarty-answer td,
.smarty-answer th {
    border: 1px solid #444;
    padding: 8px;
}

/* INPUT AREA */

.form {
    position: fixed;
    bottom: 0;
    left: 0;
    right: 0;
    background: #111111;
    padding: 20px;
    border-top: 1px solid #333;
}

.input-container {
    max-width: 1000px;
    margin: auto;
    display: flex;
    gap: 12px;
}

input {
    flex: 1;
    min-width: 0;
    padding: 18px;
    border-radius: 25px;
    border: 1px solid #333;
    background: #222;
    color: white;
    font-size: 17px;
    outline: none;
}

input:focus {
    border-color: #3b82f6;
}

button {
    padding: 18px 26px;
    border: none;
    border-radius: 25px;
    background: #2563eb;
    color: white;
    font-size: 17px;
    font-weight: bold;
    cursor: pointer;
}

button:hover {
    background: #1d4ed8;
}

button:disabled {
    opacity: 0.6;
    cursor: wait;
}

/* MOBILE */

@media (max-width: 600px) {

    .header {
        font-size: 28px;
    }

    .chat {
        padding: 15px;
        padding-bottom: 140px;
    }

    .smarty-answer {
        font-size: 16px;
    }

    .smarty-answer h1 {
        font-size: 27px;
    }

    .smarty-answer h2 {
        font-size: 23px;
    }

    .smarty-answer h3 {
        font-size: 20px;
    }

    input {
        font-size: 15px;
        padding: 14px;
    }

    button {
        padding: 14px 18px;
        font-size: 15px;
    }
}

</style>

</head>

<body>

<div class="header">

    🤖 Zohaan's Smarty AI

    <div class="subtitle">
        Your Fun & Smart AI Assistant 🚀
    </div>

</div>


<div class="chat">

{% if not history %}

<div class="welcome">

    <h1>👋 Hello! I'm Smarty!</h1>

    <p>Your friendly AI companion! 🤖💙</p>

    <p>
        Ask me anything!
        Let's learn, laugh, and explore! 🚀
    </p>

</div>

{% endif %}


{% for item in history %}

<div class="message">

    <div class="user-message">

        <div class="user-label">
            👤 You
        </div>

        {{ item.user }}

    </div>

    <div class="smarty-answer">

        <div class="smarty-label">
            🤖 Smarty
        </div>

        {{ item.smarty | smarty_markdown }}

    </div>

</div>

{% endfor %}

</div>


<div class="form">

    <form
        action="/chat"
        method="post"
        class="input-container"
        id="chat-form"
    >

        <input
            type="text"
            name="message"
            placeholder="Message Smarty... 💬"
            autocomplete="off"
            maxlength="3000"
            required
        >

        <button
            type="submit"
            id="send-button"
        >
            Send 🚀
        </button>

    </form>

</div>


<script>

window.addEventListener("load", function() {

    window.scrollTo(
        0,
        document.body.scrollHeight
    );

});

const form = document.getElementById("chat-form");
const button = document.getElementById("send-button");

form.addEventListener("submit", function() {

    if (form.checkValidity()) {
        button.disabled = true;
        button.textContent = "Thinking... 🤔";
    }

});

</script>

</body>
</html>
"""


# ==================================
# HOMEPAGE
# ==================================

@app.route("/")
def home():

    history = session.get("history", [])

    return render_template_string(
        PAGE,
        history=history
    )


# ==================================
# CHAT
# ==================================

@app.route("/chat", methods=["POST"])
def chat():

    user_message = request.form.get(
        "message", ""
    ).strip()

    if not user_message:
        return redirect(url_for("home"))

    # Load previous messages
    history = session.get("history", [])

    # Generate Smarty's answer
    response = smarty_response(
        user_message,
        history
    )

    # Save conversation
    history.append({
        "user": user_message,
        "smarty": response
    })

    session["history"] = history

    return redirect(url_for("home"))


# ==================================
# RUN SMARTY
# ==================================

if __name__ == "__main__":

    app.run(debug=True)
