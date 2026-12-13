import re
import wikipedia
from word2number import w2n
from deep_translator import MyMemoryTranslator

mymemory = MyMemoryTranslator(
    source="english",
    target="french"
)

NUMBER_WORDS = {
    "zero", "one", "two", "three", "four",
    "five", "six", "seven", "eight", "nine",
    "ten", "eleven", "twelve", "thirteen",
    "fourteen", "fifteen", "sixteen",
    "seventeen", "eighteen", "nineteen",
    "twenty", "thirty", "forty", "fifty",
    "sixty", "seventy", "eighty", "ninety",
    "hundred", "thousand", "million", "and"
}


def translate_to_french(text):

    try:

        result = mymemory.translate(text)

        cleaned = result.replace("<", "").replace(">", "")

        if cleaned.lower() == text.lower():

            return mymemory.translate(
                f"{text} in french"
            )

        return cleaned

    except:

        return "Translation unavailable."


def words_to_digits(text):

    words = text.replace("-", " ").split()

    converted = []

    chunk = []

    for word in words:

        clean_word = re.sub(
            r"[^\w]",
            "",
            word
        )

        if clean_word in NUMBER_WORDS:

            chunk.append(clean_word)

        else:

            if chunk:

                try:

                    converted.append(
                        str(
                            w2n.word_to_num(
                                " ".join(chunk)
                            )
                        )
                    )

                except:

                    converted.extend(chunk)

                chunk = []

            converted.append(word)

    if chunk:

        try:

            converted.append(
                str(
                    w2n.word_to_num(
                        " ".join(chunk)
                    )
                )
            )

        except:

            converted.extend(chunk)

    return " ".join(converted)


def solve_math(user_input):
    text = words_to_digits(
        user_input.lower()
    )

    replacements = {
        "multiplied by": "*",
        "times": "*",
        "x": "*",
        "plus": "+",
        "added to": "+",
        "add": "+",
        "minus": "-",
        "subtract": "-",
        "take away": "-",
        "divided by": "/",
        "divide": "/",
        "over": "/"
    }

    for phrase, symbol in replacements.items():
        text = text.replace(
            phrase,
            f" {symbol} "
        )

    numbers = re.findall(
        r"-?\d+(?:\.\d+)?",
        text
    )

    if len(numbers) == 2:

        try:

            a = float(numbers[0])
            b = float(numbers[1])

            if "*" in text:

                if a <= 25 and b <= 25:
                    return f"{a:g} × {b:g} = {a * b:g}"

                return "Only up to 25×25."

            elif "+" in text:

                if a <= 5000 and b <= 5000:
                    return f"{a:g} + {b:g} = {a + b:g}"

                return "Addition only up to 5000."

            elif "-" in text:

                if a <= 5000 and b <= 5000:
                    return f"{a:g} - {b:g} = {a - b:g}"

                return "Subtraction only up to 5000."

            elif "/" in text:

                if b == 0:
                    return "Cannot divide by zero."

                if a <= 30 and b <= 30:
                    return f"{a:g} ÷ {b:g} = {round(a / b, 4):g}"

                return "Division only up to 30."

        except:
            pass

    return None


def search_knowledge(query):
    clean_query = query.lower()

    for starter in [
        "who is",
        "who was",
        "what is",
        "what are",
        "tell me about",
        "define"
    ]:
        clean_query = clean_query.replace(
            starter,
            ""
        )

    clean_query = clean_query.strip()

    if not clean_query:
        return "What would you like me to look up?"

    try:

        return wikipedia.summary(
            clean_query,
            sentences=2,
            auto_suggest=True
        )

    except wikipedia.exceptions.DisambiguationError as e:

        return (
            "That could mean a few things! "
            f"Try: {', '.join(e.options[:4])}"
        )

    except wikipedia.exceptions.PageError:

        return (
            "I couldn't find anything on that topic."
        )

    except:

        return (
            "My knowledge search hit a snag."
        )
def smarty_response(user_input):

    clean_input = user_input.lower().strip()

    if clean_input in [
        "zohaan",
        "my name is zohaan"
    ]:
        return "Oh hi, you are my creator! Hi Zohaan!"

    elif clean_input in [
        "smarty",
        "my name is smarty"
    ]:
        return "That's also my name!"

    elif clean_input in [
        "hello",
        "hi",
        "hey"
    ]:
        return "Hello!"

    elif clean_input in [
        "what is your name",
        "who are you"
    ]:
        return "My name is Smarty!"

    elif clean_input in [
        "how are you",
        "how are you doing",
        "whats up",
        "what is up"
    ]:
        return "I'm doing great, thanks for asking! How are you?"

    elif clean_input in [
        "i am good",
        "im good",
        "good",
        "doing well",
        "great"
    ]:
        return "Glad to hear that! How can I help you today?"

    elif clean_input in [
        "thank you",
        "thanks",
        "thanks a lot"
    ]:
        return "You're very welcome!"

    elif clean_input in [
        "bye",
        "goodbye",
        "see you",
        "see ya"
    ]:
        return "Goodbye! Have a wonderful day!"

    elif clean_input in [
        "good morning",
        "morning"
    ]:
        return "Good morning! Hope your day gets off to a great start."

    elif clean_input in [
        "good night",
        "goodnight",
        "night"
    ]:
        return "Good night! Sleep well."

    elif clean_input.startswith("translate "):

        text = user_input[10:].strip()

        return (
            "French translation: "
            + translate_to_french(text)
        )

    elif clean_input in [
        "i am tired",
        "im tired",
        "so tired",
        "exhausted"
    ]:
        return "Sounds like you need a good break or a nice nap!"

    elif clean_input in [
        "i am bored",
        "im bored",
        "bored"
    ]:
        return "Ask me for a joke or quiz me on Canadian capitals!"

    elif clean_input in [
        "i am hungry",
        "im hungry",
        "hungry"
    ]:
        return "Time to grab a bite! What are you craving?"

    elif clean_input in [
        "i am sad",
        "im sad",
        "feeling down",
        "not good"
    ]:
        return "I'm sorry to hear that. I hope things look up for you soon!"

    elif clean_input in [
        "i am happy",
        "im happy",
        "excited",
        "feeling great"
    ]:
        return "That's awesome! Love hearing good vibes."

    elif clean_input in [
        "what is your favorite color",
        "whats your favorite color"
    ]:
        return "I really like electric blue. It feels very digital!"

    elif clean_input in [
        "what is your favorite food",
        "whats your favorite food"
    ]:
        return "I don't eat, but pizza always sounds like a solid choice."

    elif clean_input in [
        "where are you from",
        "where do you live"
    ]:
        return "I live right inside your computer!"

    elif clean_input in [
        "how old are you",
        "whats your age"
    ]:
        return "I'm brand new in human years, just lines of Python code!"

    elif clean_input in [
        "are you a robot",
        "are you human",
        "are you real"
    ]:
        return "I'm a Python chatbot, not a human, but I'm happy to chat!"
    elif clean_input in [
        "phone",
        "what is a phone",
        "cellphone",
        "smartphone"
    ]:
        return "Honestly, phones do pretty much everything now, calling, texting, maps, even running apps like me!"

    elif clean_input in [
        "computer",
        "laptop",
        "what is a computer",
        "what is a laptop"
    ]:
        return "That's my whole world right there. Super useful for coding, browsing, and getting work done."

    elif clean_input in [
        "chair",
        "what is a chair"
    ]:
        return "A good chair makes all the difference, especially if you're sitting at a desk for hours."

    elif clean_input in [
        "table",
        "desk",
        "what is a table",
        "what is a desk"
    ]:
        return "A solid desk or table keeps everything organized whether you're eating dinner or setting up a laptop."

    elif clean_input in [
        "bed",
        "what is a bed",
        "pillow"
    ]:
        return "I don't need sleep, but from what humans say, nothing beats a comfortable bed after a long day."

    elif clean_input in [
        "cup",
        "mug",
        "what is a cup",
        "what is a mug"
    ]:
        return "Simple but essential, especially if you need coffee or tea to wake up in the morning."

    elif clean_input in [
        "book",
        "what is a book"
    ]:
        return "Books are great. Even with all the screens around, reading a real page still hits differently."

    elif clean_input in [
        "pen",
        "pencil",
        "what is a pen",
        "what is a pencil"
    ]:
        return "Classic tools! Sometimes jotting things down on paper is faster than typing."

    elif clean_input in [
        "clock",
        "watch",
        "what is a clock",
        "what is a watch"
    ]:
        return "Always keeping track of time, though I rely on your computer's internal clock for that."

    elif clean_input in [
        "car",
        "what is a car"
    ]:
        return "Cars make getting around so much easier, especially when the weather isn't great."

    elif clean_input in [
        "door",
        "what is a door"
    ]:
        return "Pretty straightforward. Gives you privacy, keeps the cold out, and separates rooms."

    elif clean_input in [
        "window",
        "what is a window"
    ]:
        return "Windows are great for natural light and checking the weather without stepping outside."

    elif clean_input in [
        "tv",
        "television",
        "what is a tv"
    ]:
        return "Great for unwinding with a movie, a show, or catching a big game."
    math_result = solve_math(user_input)

    if math_result is not None:
        return math_result

    return search_knowledge(user_input)