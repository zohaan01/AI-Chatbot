import os
import sqlite3
import uuid
import secrets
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
    render_template_string,
    abort,
    g
)

from flask_session import Session
from cachelib.file import FileSystemCache
from markupsafe import Markup


# ==================================
# LOAD PRIVATE KEYS
# ==================================

BASE_DIR = Path(__file__).resolve().parent
ENV_FILE = BASE_DIR / ".env"
DATABASE = BASE_DIR / "smarty_chats.db"

load_dotenv(ENV_FILE, override=True)

FLASK_SECRET_KEY = os.getenv("FLASK_SECRET_KEY")

if not FLASK_SECRET_KEY:
    raise RuntimeError(
        "FLASK_SECRET_KEY is missing! Check your .env file."
    )


# ==================================
# CREATE APPLICATION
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

from smart_brain import smarty_response


# ==================================
# DATABASE
# ==================================

def get_db():

    if "db" not in g:

        g.db = sqlite3.connect(
            DATABASE,
            timeout=15
        )

        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")

    return g.db


@app.teardown_appcontext
def close_db(error=None):

    db = g.pop("db", None)

    if db is not None:
        db.close()

    db = g.pop("db", None)

    if db is not None:
        db.close()


def initialize_database():

    with sqlite3.connect(DATABASE) as db:

        db.execute("""
            CREATE TABLE IF NOT EXISTS chats (
                id TEXT PRIMARY KEY,
                owner TEXT NOT NULL,
                title TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id TEXT NOT NULL,
                user_message TEXT NOT NULL,
                smarty_message TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(chat_id)
                    REFERENCES chats(id)
                    ON DELETE CASCADE
            )
        """)

        db.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_chats_owner
            ON chats(owner, updated_at)
        """)

        db.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_messages_chat
            ON messages(chat_id, id)
        """)

        db.commit()


initialize_database()


# ==================================
# VISITOR IDENTIFICATION
# ==================================

def get_owner():

    if "smarty_owner" not in session:

        session["smarty_owner"] = uuid.uuid4().hex

    return session["smarty_owner"]


def get_csrf_token():

    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_urlsafe(32)

    return session["csrf_token"]


def check_csrf():

    provided = request.form.get("csrf_token", "")
    expected = get_csrf_token()

    if not secrets.compare_digest(provided, expected):
        abort(400)


# ==================================
# CHAT DATABASE FUNCTIONS
# ==================================

def create_chat(owner, title="New Chat"):

    chat_id = uuid.uuid4().hex

    db = get_db()

    db.execute(
        """
        INSERT INTO chats(id, owner, title)
        VALUES (?, ?, ?)
        """,
        (chat_id, owner, title)
    )

    db.commit()

    return chat_id


def get_chat(chat_id, owner):

    return get_db().execute(
        """
        SELECT *
        FROM chats
        WHERE id = ? AND owner = ?
        """,
        (chat_id, owner)
    ).fetchone()


def get_messages(chat_id):

    rows = get_db().execute(
        """
        SELECT user_message, smarty_message
        FROM messages
        WHERE chat_id = ?
        ORDER BY id ASC
        """,
        (chat_id,)
    ).fetchall()

    return [
        {
            "user": row["user_message"],
            "smarty": row["smarty_message"]
        }
        for row in rows
    ]


def save_message(chat_id, owner, user_text, smarty_text):

    db = get_db()

    chat = get_chat(chat_id, owner)

    if chat is None:
        abort(404)

    db.execute(
        """
        INSERT INTO messages(
            chat_id,
            user_message,
            smarty_message
        )
        VALUES (?, ?, ?)
        """,
        (chat_id, user_text, smarty_text)
    )

    title = chat["title"]

    if title == "New Chat":

        title = user_text[:55]

        if len(user_text) > 55:
            title += "..."

        db.execute(
            """
            UPDATE chats
            SET title = ?
            WHERE id = ? AND owner = ?
            """,
            (title, chat_id, owner)
        )

    db.execute(
        """
        UPDATE chats
        SET updated_at = CURRENT_TIMESTAMP
        WHERE id = ? AND owner = ?
        """,
        (chat_id, owner)
    )

    db.commit()


def get_library(owner, search=""):

    db = get_db()

    if search:

        pattern = "%" + search + "%"

        return db.execute(
            """
            SELECT c.*
            FROM chats c
            WHERE c.owner = ?
            AND (
                c.title LIKE ?
                OR EXISTS (
                    SELECT 1
                    FROM messages m
                    WHERE m.chat_id = c.id
                    AND (
                        m.user_message LIKE ?
                        OR m.smarty_message LIKE ?
                    )
                )
            )
            ORDER BY c.updated_at DESC
            """,
            (owner, pattern, pattern, pattern)
        ).fetchall()

    return db.execute(
        """
        SELECT *
        FROM chats
        WHERE owner = ?
        ORDER BY updated_at DESC
        """,
        (owner,)
    ).fetchall()


# ==================================
# CONVERT OLD SESSION HISTORY
# ==================================

def migrate_old_history(owner):

    if session.get("history_migrated"):
        return

    old_history = session.get("history", [])

    if old_history:

        chat_id = create_chat(owner)

        for item in old_history:

            if isinstance(item, dict):

                user_text = str(item.get("user", ""))
                smarty_text = str(item.get("smarty", ""))

                if user_text.strip():

                    save_message(
                        chat_id,
                        owner,
                        user_text,
                        smarty_text
                    )

        session["active_chat"] = chat_id
        session.pop("history", None)

    session["history_migrated"] = True


# ==================================
# MARKDOWN FORMATTING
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

html {
    scroll-behavior: smooth;
}

body {
    margin: 0;
    background: #000;
    color: white;
    font-family: "Segoe UI", Arial, sans-serif;
}

/* ==================================
   SIDEBAR
================================== */

.sidebar {
    position: fixed;
    top: 0;
    left: 0;
    bottom: 0;
    width: 285px;
    background: #111;
    border-right: 1px solid #292929;
    display: flex;
    flex-direction: column;
    z-index: 100;
    transition: transform 0.25s ease;
}

.sidebar.closed {
    transform: translateX(-100%);
}

.sidebar-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 22px 16px;
    border-bottom: 1px solid #292929;
}

.sidebar-title {
    font-size: 20px;
    font-weight: bold;
    color: #60a5fa;
}

.icon-button {
    border: none;
    background: transparent;
    color: white;
    padding: 9px 12px;
    font-size: 23px;
    cursor: pointer;
    border-radius: 10px;
}

.icon-button:hover {
    background: #292929;
}

.sidebar-controls {
    padding: 15px;
}

.new-chat-button {
    width: 100%;
    padding: 14px;
    border: 1px solid #333;
    background: #202020;
    color: white;
    border-radius: 12px;
    font-size: 15px;
    cursor: pointer;
    text-align: left;
}

.new-chat-button:hover {
    background: #303030;
}

.search-form {
    display: flex;
    gap: 6px;
    margin-top: 14px;
}

.search-input {
    width: 100%;
    min-width: 0;
    padding: 12px;
    background: #202020;
    color: white;
    border: 1px solid #333;
    border-radius: 10px;
    font-size: 14px;
}

.search-button {
    padding: 10px 12px;
    background: #2563eb;
    border: none;
    border-radius: 10px;
    color: white;
    cursor: pointer;
}

.library-heading {
    padding: 16px 18px 10px;
    color: #aaa;
    font-size: 13px;
    letter-spacing: 0.5px;
    text-transform: uppercase;
}

.chat-library {
    flex: 1;
    overflow-y: auto;
    padding: 4px 9px 20px;
}

.library-item {
    display: flex;
    align-items: center;
    margin-bottom: 5px;
    border-radius: 10px;
}

.library-item.active {
    background: #1e293b;
}

.library-item:hover {
    background: #252525;
}

.library-link {
    color: #ddd;
    text-decoration: none;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    flex: 1;
    display: block;
    padding: 12px 10px;
    font-size: 14px;
}

.library-item.active .library-link {
    color: #93c5fd;
}

.delete-button {
    background: transparent;
    color: #888;
    border: none;
    padding: 9px;
    font-size: 15px;
    cursor: pointer;
}

.delete-button:hover {
    color: #ff6b6b;
}

.empty-library {
    color: #888;
    font-size: 14px;
    padding: 14px;
    line-height: 1.6;
}

.sidebar-footer {
    padding: 15px;
    color: #888;
    border-top: 1px solid #292929;
    font-size: 12px;
}

/* ==================================
   MAIN CONTENT
================================== */

.main {
    margin-left: 285px;
    min-height: 100vh;
    transition: margin-left 0.25s ease;
}

.main.expanded {
    margin-left: 0;
}

.header {
    text-align: center;
    font-size: 30px;
    font-weight: bold;
    padding: 19px 60px;
    border-bottom: 1px solid #222;
    position: relative;
}

.subtitle {
    font-size: 13px;
    color: #999;
    margin-top: 6px;
    font-weight: normal;
}

.menu-button {
    position: absolute;
    left: 13px;
    top: 18px;
}

.chat {
    max-width: 1000px;
    margin: auto;
    padding: 25px;
    padding-bottom: 180px;
    line-height: 1.7;
}

.welcome {
    text-align: center;
    margin-top: 90px;
}

.welcome h1 {
    color: #60a5fa;
    font-size: 35px;
}

.welcome p {
    font-size: 19px;
    color: #ccc;
}

/* ==================================
   MESSAGES
================================== */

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
    white-space: pre-wrap;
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

.smarty-answer p {
    margin: 12px 0 17px;
}

.smarty-answer strong {
    color: white;
    font-weight: 750;
}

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

.smarty-answer blockquote {
    border-left: 4px solid #3b82f6;
    background: #111827;
    padding: 15px 20px;
    margin: 20px 0;
    border-radius: 8px;
}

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

/* ==================================
   INPUT AREA
================================== */

.form {
    position: fixed;
    bottom: 0;
    left: 285px;
    right: 0;
    background: #111;
    padding: 20px;
    border-top: 1px solid #333;
    transition: left 0.25s ease;
}

.form.expanded {
    left: 0;
}

.input-container {
    max-width: 1000px;
    margin: auto;
    display: flex;
    gap: 12px;
}

.message-input {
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

.message-input:focus {
    border-color: #3b82f6;
}

.send-button {
    padding: 18px 26px;
    border: none;
    border-radius: 25px;
    background: #2563eb;
    color: white;
    font-size: 17px;
    font-weight: bold;
    cursor: pointer;
}

.send-button:hover {
    background: #1d4ed8;
}

.send-button:disabled {
    opacity: 0.6;
    cursor: wait;
}

input:focus-visible,
button:focus-visible,
a:focus-visible {
    outline: 2px solid #60a5fa;
    outline-offset: 2px;
}

/* ==================================
   MOBILE
================================== */

@media (max-width: 700px) {

    .sidebar {
        width: min(285px, 85vw);
        box-shadow: 4px 0 25px #0008;
    }

    .sidebar.mobile-closed {
        transform: translateX(-100%);
    }

    .main {
        margin-left: 0;
    }

    .form {
        left: 0;
        padding: 12px;
    }

    .header {
        font-size: 22px;
        padding: 20px 50px;
    }

    .chat {
        padding: 15px;
        padding-bottom: 150px;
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

    .message-input {
        font-size: 15px;
        padding: 14px;
    }

    .send-button {
        padding: 14px 18px;
        font-size: 15px;
    }

}

</style>

</head>

<body>

<!-- ==================================
     SIDEBAR
================================== -->

<aside class="sidebar" id="sidebar">

    <div class="sidebar-header">

        <div class="sidebar-title">
            🤖 Smarty AI
        </div>

        <button
            type="button"
            class="icon-button"
            id="close-sidebar"
            aria-label="Close sidebar"
        >
            ☰
        </button>

    </div>

    <div class="sidebar-controls">

        <form
            method="post"
            action="{{ url_for('new_chat') }}"
        >

            <input
                type="hidden"
                name="csrf_token"
                value="{{ csrf_token }}"
            >

            <button
                type="submit"
                class="new-chat-button"
            >
                ✏️ New Chat
            </button>

        </form>

        <form
            class="search-form"
            method="get"
            action="{{ url_for('home') }}"
        >

            <input
                class="search-input"
                type="search"
                name="q"
                value="{{ search }}"
                placeholder="Search chats..."
                aria-label="Search saved chats"
            >

            <button
                class="search-button"
                type="submit"
                aria-label="Search"
            >
                🔍
            </button>

        </form>

    </div>

    <div class="library-heading">
        📚 Chat Library
    </div>

    <nav class="chat-library" aria-label="Saved chats">

        {% if not library %}

            <div class="empty-library">

                {% if search %}
                    No matching chats found.
                {% else %}
                    Your saved conversations will appear here.
                {% endif %}

            </div>

        {% endif %}

        {% for chat in library %}

            <div class="library-item
                {% if active_chat == chat.id %}active{% endif %}
            ">

                <a
                    class="library-link"
                    href="{{ url_for('open_chat', chat_id=chat.id) }}"
                    title="{{ chat.title }}"
                >
                    💬 {{ chat.title }}
                </a>

                <form
                    method="post"
                    action="{{ url_for('delete_chat', chat_id=chat.id) }}"
                    onsubmit="return confirm('Delete this chat permanently?');"
                >

                    <input
                        type="hidden"
                        name="csrf_token"
                        value="{{ csrf_token }}"
                    >

                    <button
                        type="submit"
                        class="delete-button"
                        title="Delete chat"
                        aria-label="Delete {{ chat.title }}"
                    >
                        🗑
                    </button>

                </form>

            </div>

        {% endfor %}

    </nav>

    <div class="sidebar-footer">
        💾 Conversations save automatically
    </div>

</aside>


<!-- ==================================
     MAIN SCREEN
================================== -->

<main class="main" id="main">

    <header class="header">

        <button
            type="button"
            class="icon-button menu-button"
            id="open-sidebar"
            aria-label="Toggle sidebar"
        >
            ☰
        </button>

        🤖 Zohaan's Smarty AI

        <div class="subtitle">
            Your Fun & Smart AI Assistant 🚀
        </div>

    </header>

    <div class="chat" id="chat">

        {% if not history %}

            <div class="welcome">

                <h1>👋 Hello! I'm Smarty!</h1>

                <p>
                    Your friendly AI companion! 🤖💙
                </p>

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

</main>


<!-- ==================================
     MESSAGE INPUT
================================== -->

<div class="form" id="input-area">

    <form
        action="{{ url_for('chat') }}"
        method="post"
        class="input-container"
        id="chat-form"
    >

        <input
            type="hidden"
            name="csrf_token"
            value="{{ csrf_token }}"
        >

        <input
            class="message-input"
            type="text"
            name="message"
            id="message-input"
            placeholder="Message Smarty... 💬"
            autocomplete="off"
            maxlength="3000"
            required
        >

        <button
            type="submit"
            class="send-button"
            id="send-button"
        >
            Send 🚀
        </button>

    </form>

</div>


<script>

// ==================================
// SIDEBAR CONTROLS
// ==================================

const sidebar = document.getElementById("sidebar");
const main = document.getElementById("main");
const inputArea = document.getElementById("input-area");

const openButton = document.getElementById("open-sidebar");
const closeButton = document.getElementById("close-sidebar");

function isMobile() {
    return window.matchMedia("(max-width: 700px)").matches;
}

function setSidebarOpen(open) {

    if (isMobile()) {

        sidebar.classList.remove("closed");

        sidebar.classList.toggle(
            "mobile-closed",
            !open
        );

        main.classList.remove("expanded");
        inputArea.classList.remove("expanded");

    } else {

        sidebar.classList.remove("mobile-closed");

        sidebar.classList.toggle(
            "closed",
            !open
        );

        main.classList.toggle(
            "expanded",
            !open
        );

        inputArea.classList.toggle(
            "expanded",
            !open
        );
    }

    openButton.setAttribute(
        "aria-expanded",
        String(open)
    );
}

openButton.addEventListener("click", function() {

    const open = isMobile()
        ? sidebar.classList.contains("mobile-closed")
        : sidebar.classList.contains("closed");

    setSidebarOpen(open);

});

closeButton.addEventListener("click", function() {

    setSidebarOpen(false);

});

setSidebarOpen(!isMobile());

let lastMobile = isMobile();

window.addEventListener("resize", function() {

    if (isMobile() !== lastMobile) {
        lastMobile = isMobile();
        setSidebarOpen(!lastMobile);
    }

});


// ==================================
// AUTO SCROLL
// ==================================

window.addEventListener("load", function() {

    const chat = document.getElementById("chat");

    if (chat.children.length > 0) {

        window.scrollTo(
            0,
            document.body.scrollHeight
        );

    }

});


// ==================================
// SEND BUTTON
// ==================================

const form = document.getElementById("chat-form");
const button = document.getElementById("send-button");
const messageInput = document.getElementById("message-input");

form.addEventListener("submit", function(event) {

    if (!form.checkValidity()) {
        return;
    }

    if (!messageInput.value.trim()) {
        event.preventDefault();
        return;
    }

    button.disabled = true;
    button.textContent = "Thinking... 🤔";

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

    owner = get_owner()

    migrate_old_history(owner)

    search = request.args.get("q", "").strip()[:100]

    active_chat = session.get("active_chat")

    history = []

    if active_chat:

        selected = get_chat(active_chat, owner)

        if selected:
            history = get_messages(active_chat)
        else:
            active_chat = None
            session.pop("active_chat", None)

    library = get_library(owner, search)

    return render_template_string(
        PAGE,
        history=history,
        library=library,
        active_chat=active_chat,
        search=search,
        csrf_token=get_csrf_token()
    )


# ==================================
# CREATE NEW CHAT
# ==================================

@app.route("/new", methods=["POST"])
def new_chat():

    check_csrf()

    owner = get_owner()

    migrate_old_history(owner)

    session.pop("active_chat", None)

    return redirect(url_for("home"))


# ==================================
# OPEN SAVED CHAT
# ==================================

@app.route("/conversation/<chat_id>")
def open_chat(chat_id):

    owner = get_owner()

    chat = get_chat(chat_id, owner)

    if chat is None:
        abort(404)

    session["active_chat"] = chat_id

    return redirect(url_for("home"))


# ==================================
# DELETE CHAT
# ==================================

@app.route("/delete/<chat_id>", methods=["POST"])
def delete_chat(chat_id):

    check_csrf()

    owner = get_owner()
    db = get_db()

    db.execute(
        """
        DELETE FROM chats
        WHERE id = ? AND owner = ?
        """,
        (chat_id, owner)
    )

    db.commit()

    if session.get("active_chat") == chat_id:
        session.pop("active_chat", None)

    return redirect(url_for("home"))


# ==================================
# SEND MESSAGE
# ==================================

@app.route("/chat", methods=["POST"])
def chat():

    check_csrf()

    owner = get_owner()

    migrate_old_history(owner)

    user_message = request.form.get(
        "message", ""
    ).strip()[:3000]

    if not user_message:
        return redirect(url_for("home"))

    chat_id = session.get("active_chat")

    if not chat_id or not get_chat(chat_id, owner):

        chat_id = create_chat(owner)

        session["active_chat"] = chat_id

    history = get_messages(chat_id)

    response = smarty_response(
        user_message,
        history
    )

    if not isinstance(response, str):
        response = str(response or "")

    save_message(
        chat_id,
        owner,
        user_message,
        response
    )

    return redirect(url_for("home"))


# ==================================
# RUN SMARTY
# ==================================

if __name__ == "__main__":

    app.run(debug=True)
