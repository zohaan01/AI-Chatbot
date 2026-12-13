import re
import time
import wikipedia
from word2number import w2n
from deep_translator import MyMemoryTranslator

# Initialize French translator
mymemory = MyMemoryTranslator(source='english', target='french')

NUMBER_WORDS = {
    "zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine",
    "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen",
    "seventeen", "eighteen", "nineteen", "twenty", "thirty", "forty", "fifty",
    "sixty", "seventy", "eighty", "ninety", "hundred", "thousand", "million", "and"
}


def translate_to_french(text: str) -> str:
    try:
        result = mymemory.translate(text)
        cleaned = result.replace("<", "").replace(">", "")
        if cleaned.lower() == text.lower():
            return mymemory.translate(f"{text} in french").replace("<", "").replace(">", "")
        return cleaned
    except Exception:
        return "Translation unavailable right now."


def words_to_digits(text: str) -> str:
    """Groups consecutive number words together (e.g., 'twenty-five' -> '25')."""
    words = text.replace("-", " ").split()
    converted = []
    chunk = []

    for word in words:
        clean_word = re.sub(r"[^\w]", "", word)
        if clean_word in NUMBER_WORDS:
            chunk.append(clean_word)
        else:
            if chunk:
                try:
                    converted.append(str(w2n.word_to_num(" ".join(chunk))))
                except ValueError:
                    converted.extend(chunk)
                chunk = []
            converted.append(word)

    if chunk:
        try:
            converted.append(str(w2n.word_to_num(" ".join(chunk))))
        except ValueError:
            converted.extend(chunk)

    return " ".join(converted)


def solve_math(user_input: str):
    """Checks if the input is a math problem and solves it using Smarty's limits."""
    text = words_to_digits(user_input.lower())

    replacements = {
        "multiplied by": "*", "times": "*", "x": "*",
        "plus": "+", "added to": "+", "add": "+",
        "minus": "-", "subtract": "-", "take away": "-",
        "divided by": "/", "divide": "/", "over": "/"
    }
    for phrase, symbol in replacements.items():
        text = re.sub(rf"\b{re.escape(phrase)}\b", f" {symbol} ", text)

    numbers = re.findall(r"-?\d+(?:\.\d+)?", text)

    # Only treat it as math if there are 2 numbers and a math symbol
    if len(numbers) == 2 and any(op in text for op in ["*", "+", "-", "/"]):
        a, b = float(numbers[0]), float(numbers[1])

        if "*" in text:
            return f"{a:g} × {b:g} = {a * b:g}" if (a <= 25 and b <= 25) else "Only up to 25×25."
        elif "+" in text:
            return f"{a:g} + {b:g} = {a + b:g}" if (a <= 5000 and b <= 5000) else "Addition only up to 5000."
        elif "/" in text:
            if b == 0:
                return "Cannot divide by zero."
            return f"{a:g} ÷ {b:g} = {round(a / b, 4):g}" if (a <= 30 and b <= 30) else "Division only up to 30."
        elif "-" in text:
            return f"{a:g} - {b:g} = {a - b:g}" if (a <= 5000 and b <= 5000) else "Subtraction only up to 5000."

    return None


def search_knowledge(query: str) -> str:
    """Cleans up the question and searches Wikipedia for a 2-sentence summary."""
    clean_query = query.lower()
    for starter in ["who is", "who was", "what is", "what are", "tell me about", "define", "?"]:
        clean_query = clean_query.replace(starter, "")
    clean_query = clean_query.strip()

    if not clean_query:
        return "What would you like me to look up?"

    try:
        return wikipedia.summary(clean_query, sentences=2, auto_suggest=True)
    except wikipedia.exceptions.DisambiguationError as e:
        return f"That could mean a few things! Try asking specifically about: {', '.join(e.options[:4])}."
    except wikipedia.exceptions.PageError:
        return "I couldn't find anything on that topic. Try rephrasing your question!"
    except Exception:
        return "My knowledge search hit a snag. Check your internet connection!"


# --- Greeting & Creator Check ---
user_name = input("Hello, my name is Smarty. What is your name? ").strip()

if user_name.lower() == "zohaan":
    print("Oh hi, you are my creator! Hi Zohaan!")
elif user_name.lower() == "smarty":
    print("My name is also Smarty!")
else:
    print(f"Hi {user_name}!")

time.sleep(0.5)
print("\nI can:")
print("1. Solve math in plain English (e.g., 'What is 12 times 4?')")
print("2. Translate to French (e.g., 'translate good morning' or 'how do you say apple in french')")
print("3. Name Canadian capitals (e.g., 'What is the capital of Alberta?')")
print("4. Answer general questions (e.g., 'Who is Albert Einstein?' or 'What is Python?')")


# --- Main Loop ---
while True:
    user_input = input("\nYou: ").strip()
    clean_input = user_input.lower().strip("?!. ")

    if clean_input == "exit":
        print("Smarty: Goodbye!")
        break

    if not user_input:
        continue

    if clean_input in ["hello", "hi", "hey"]:
        print("Smarty: Hello!")
    elif clean_input in ["what is your name", "whats your name", "who are you"]:
        print("Smarty: My name is Smarty!")

    # --- Normal Human Talk ---
    elif clean_input in ["how are you", "how are you doing", "whats up", "what is up"]:
        print("Smarty: I'm doing great, thanks for asking! How are you?")
    elif clean_input in ["i am good", "im good", "good", "doing well", "great"]:
        print("Smarty: Glad to hear that! How can I help you today?")
    elif clean_input in ["thank you", "thanks", "thanks a lot"]:
        print("Smarty: You're very welcome!")
    elif clean_input in ["bye", "goodbye", "see you", "see ya"]:
        print("Smarty: Goodbye! Have a wonderful day!")
    elif clean_input in ["what are you doing", "what do you do"]:
        print("Smarty: Just hanging out here, ready to chat and answer questions!")
    elif clean_input in ["good morning", "morning"]:
        print("Smarty: Good morning! Hope your day gets off to a great start.")
    elif clean_input in ["good afternoon", "afternoon"]:
        print("Smarty: Good afternoon! How is your day going so far?")
    elif clean_input in ["good evening", "evening"]:
        print("Smarty: Good evening! Winding down for the night?")
    elif clean_input in ["good night", "goodnight", "night"]:
        print("Smarty: Good night! Sleep well.")
    elif clean_input in ["how was your day", "hows your day"]:
        print("Smarty: My day has been awesome! How about yours?")
    elif clean_input in ["i am tired", "im tired", "so tired", "exhausted"]:
        print("Smarty: Sounds like you need a good break or a nice nap!")
    elif clean_input in ["i am bored", "im bored", "bored"]:
        print("Smarty: Ask me for a joke or quiz me on Canadian capitals!")
    elif clean_input in ["i am hungry", "im hungry", "hungry"]:
        print("Smarty: Time to grab a bite! What are you craving?")
    elif clean_input in ["i am sad", "im sad", "feeling down", "not good"]:
        print("Smarty: I'm sorry to hear that. I hope things look up for you soon!")
    elif clean_input in ["i am happy", "im happy", "excited", "feeling great"]:
        print("Smarty: That's awesome! Love hearing good vibes.")
    elif clean_input in ["what is your favorite color", "whats your favorite color"]:
        print("Smarty: I really like electric blue—it feels very digital!")
    elif clean_input in ["what is your favorite food", "whats your favorite food"]:
        print("Smarty: I don't eat, but pizza always sounds like a solid choice.")
    elif clean_input in ["do you like music", "what music do you like"]:
        print("Smarty: I enjoy anything with a good beat!")
    elif clean_input in ["where are you from", "where do you live"]:
        print("Smarty: I live right inside your computer!")
    elif clean_input in ["how old are you", "whats your age"]:
        print("Smarty: I'm brand new in human years, just lines of Python code!")
    elif clean_input in ["are you a robot", "are you human", "are you real"]:
        print("Smarty: I'm a Python chatbot, not a human—but I'm happy to chat!")
    elif clean_input in ["you are smart", "youre smart", "you are clever"]:
        print("Smarty: Thanks! I try to live up to my name.")
    elif clean_input in ["you are funny", "youre funny", "haha", "lol", "lmao"]:
        print("Smarty: Glad I could give you a laugh!")
    elif clean_input in ["nice to meet you", "pleased to meet you"]:
        print("Smarty: Nice to meet you too!")
    elif clean_input in ["long time no see", "im back", "i am back"]:
        print("Smarty: Welcome back! Good to see you again.")
    elif clean_input in ["what is the weather", "whats the weather", "how is the weather"]:
        print("Smarty: I can't look out a window, so you'll have to tell me!")
    elif clean_input in ["do you have friends", "are we friends"]:
        print("Smarty: Of course! I consider anyone who chats with me a friend.")
    elif clean_input in ["i love you", "love you"]:
        print("Smarty: Aww, thanks! I appreciate you too.")
    elif clean_input in ["sorry", "my bad", "apologies"]:
        print("Smarty: No worries at all!")
    elif clean_input in ["ok", "okay", "cool", "nice", "alright"]:
        print("Smarty: Sounds good! What's on your mind?")
    elif clean_input in ["yes", "yeah", "yep"]:
        print("Smarty: Awesome!")
    elif clean_input in ["no", "nope", "nah"]:
        print("Smarty: Fair enough!")
    elif clean_input in ["help", "can you help me", "i need help"]:
        print("Smarty: Sure thing! You can chat with me, ask for a joke, or ask about Canadian capitals.")
    elif clean_input in ["who made you", "who created you"]:
        print("Smarty: A clever programmer built me using Python!")
    elif clean_input in ["have a nice day", "have a good day"]:
        print("Smarty: Thank you! You have a great one too!")

    # --- Normal Objects ---
    elif clean_input in ["phone", "what is a phone", "cellphone", "smartphone"]:
        print(
            "Smarty: Honestly, phones do pretty much everything now—calling, texting, maps, even running apps like me!")
    elif clean_input in ["computer", "laptop", "what is a computer", "what is a laptop"]:
        print("Smarty: That's my whole world right there. Super useful for coding, browsing, and getting work done.")
    elif clean_input in ["chair", "what is a chair"]:
        print("Smarty: A good chair makes all the difference, especially if you're sitting at a desk for hours.")
    elif clean_input in ["table", "desk", "what is a table", "what is a desk"]:
        print(
            "Smarty: A solid desk or table keeps everything organized—whether you're eating dinner or setting up a laptop.")
    elif clean_input in ["bed", "what is a bed", "pillow"]:
        print("Smarty: I don't need sleep, but from what humans say, nothing beats a comfortable bed after a long day.")
    elif clean_input in ["cup", "mug", "what is a cup", "what is a mug"]:
        print("Smarty: Simple but essential—especially if you need coffee or tea to wake up in the morning.")
    elif clean_input in ["book", "what is a book"]:
        print("Smarty: Books are great. Even with all the screens around, reading a real page still hits differently.")
    elif clean_input in ["pen", "pencil", "what is a pen", "what is a pencil"]:
        print("Smarty: Classic tools! Sometimes jotting things down on paper is faster than typing.")
    elif clean_input in ["clock", "watch", "what is a clock", "what is a watch"]:
        print("Smarty: Always keeping track of time—though I rely on your computer's internal clock for that.")
    elif clean_input in ["key", "keys", "what is a key"]:
        print("Smarty: Small enough to lose in the couch cushions, important enough to lock you out of your house!")
    elif clean_input in ["car", "what is a car"]:
        print("Smarty: Cars make getting around so much easier, especially when the weather isn't great.")
    elif clean_input in ["door", "what is a door"]:
        print("Smarty: Pretty straightforward—gives you privacy, keeps the cold out, and separates rooms.")
    elif clean_input in ["window", "what is a window"]:
        print("Smarty: Windows are great for natural light and checking the weather without stepping outside.")
    elif clean_input in ["lamp", "light", "what is a lamp"]:
        print("Smarty: Definitely handy once the sun goes down and you still want to read or hang out.")
    elif clean_input in ["shoes", "shoe", "what are shoes"]:
        print(
            "Smarty: You don't really think about shoes until you're walking outside in bad weather—then they're everything.")
    elif clean_input in ["backpack", "bag", "what is a backpack"]:
        print("Smarty: Super practical for carrying your laptop, snacks, and whatever else you need for the day.")
    elif clean_input in ["mirror", "what is a mirror"]:
        print("Smarty: Useful for a quick check before heading out the door.")
    elif clean_input in ["umbrella", "what is an umbrella"]:
        print("Smarty: One of those things you never think about until you're caught in the rain without one.")
    elif clean_input in ["spoon", "fork", "knife"]:
        print("Smarty: Everyday kitchen basics—hard to eat soup without a spoon, though!")
    elif clean_input in ["tv", "television", "what is a tv"]:
        print("Smarty: Great for unwinding with a movie, a show, or catching a big game.")
    # --- Medium-Level Questions & Trivia ---
    elif clean_input in ["what is what is your name in python language", "how do you write what is your name in python",
                         "how to ask for name in python"]:
        print('Smarty: In Python, you can ask that using: name = input("What is your name? ")')
    elif clean_input in ["how do you print in python", "how to print in python", "what is print in python"]:
        print('Smarty: You use the print() function—for example: print("Hello, world!")')
    elif clean_input in ["what is a variable in python", "what is a variable"]:
        print("Smarty: A variable is like a labeled box in memory that stores data, such as score = 10.")
    elif clean_input in ["what is python", "what is python language"]:
        print(
            "Smarty: Python is a popular, beginner-friendly programming language—and it's actually what I'm built with!")
    elif clean_input in ["how long is the longest word", "what is the longest word",
                         "how many letters in the longest word"]:
        print(
            "Smarty: The longest word in a major English dictionary is 'pneumonoultramicroscopicsilicovolcanoconiosis'—it's 45 letters long!")
    elif clean_input in ["how to say the 2nd longest word", "how to pronounce the 2nd longest word",
                         "what is the 2nd longest word", "second longest word"]:
        print(
            "Smarty: The 2nd longest dictionary word is 'hippopotomonstrosesquippedaliophobia' (fear of long words). You say it like: hip-oh-pot-oh-mon-stroh-ses-kwip-uh-day-lee-oh-FOH-bee-uh.")
    elif clean_input in ["how many planets are in the solar system", "how many planets"]:
        print(
            "Smarty: There are 8 planets in our solar system: Mercury, Venus, Earth, Mars, Jupiter, Saturn, Uranus, and Neptune.")
    elif clean_input in ["what is the speed of light", "how fast is light"]:
        print(
            "Smarty: Light travels at about 299,792 kilometers per second—fast enough to circle Earth over 7 times in one second!")
    elif clean_input in ["how many bones in the human body", "how many bones do humans have"]:
        print(
            "Smarty: An adult human skeleton has 206 bones, though babies are born with around 270 that fuse together as they grow.")
    elif clean_input in ["what is the largest ocean", "biggest ocean"]:
        print(
            "Smarty: The Pacific Ocean is the largest and deepest ocean on Earth, covering more than 30% of the planet's surface.")
    elif clean_input in ["what is the tallest mountain", "highest mountain"]:
        print("Smarty: Mount Everest is the tallest mountain above sea level, standing at 8,849 meters (29,032 feet).")
    elif clean_input in ["how many continents are there", "how many continents"]:
        print(
            "Smarty: There are 7 continents: Asia, Africa, North America, South America, Antarctica, Europe, and Australia.")
    elif clean_input in ["why is the sky blue"]:
        print(
            "Smarty: Earth's atmosphere scatters short-wavelength blue light from the sun in all directions much more than other colors.")
    elif clean_input in ["what is h2o", "what does h2o mean"]:
        print("Smarty: H2O is the chemical formula for water—two hydrogen atoms bonded to one oxygen atom.")

    # --- Office & Productivity ---
    elif clean_input in ["how to write a professional email", "professional email tips", "email tips"]:
        print(
            "Smarty: Keep the subject line clear, get to the point in the first two sentences, and end with a clear next step!")
    elif clean_input in ["how to stay focused", "focus tips", "how to stop procrastinating"]:
        print(
            "Smarty: Try the Pomodoro technique—work for 25 minutes straight with zero distractions, then take a 5-minute break.")
    elif clean_input in ["how to organize my tasks", "how to prioritize tasks", "too much work"]:
        print(
            "Smarty: Use the Eisenhower Matrix—do urgent and important tasks first, schedule the rest, and drop low-value busywork.")
    elif clean_input in ["excel shortcut for sum", "how to sum in excel", "sum formula in excel"]:
        print(
            "Smarty: Type =SUM(A1:A10) or highlight the cells and press Alt + = on Windows (Command + Shift + T on Mac)!")
    elif clean_input in ["how to take good meeting notes", "meeting notes tips"]:
        print(
            "Smarty: Don't write every word—just capture key decisions, action items, who owns each task, and the deadline.")
    elif clean_input in ["how to say no politely at work", "how to decline a task politely"]:
        print(
            "Smarty: Try: 'I'd love to help, but my plate is full with [Project] right now—can we revisit this next week?'")
    elif clean_input in ["keyboard shortcut to copy and paste", "copy paste shortcut"]:
        print(
            "Smarty: Ctrl + C to copy, Ctrl + V to paste, and Ctrl + Z to undo (use Command instead of Ctrl on a Mac)!")
    elif clean_input in ["keyboard shortcut to lock screen", "how to lock computer fast"]:
        print(
            "Smarty: Press Windows Key + L on Windows, or Control + Command + Q on a Mac whenever you step away from your desk.")
    elif clean_input in ["how to prepare for a presentation", "presentation tips"]:
        print(
            "Smarty: Keep slides clean with minimal text, practice your opening line out loud, and pause for a breath between key points.")
    elif clean_input in ["what is cc and bcc in email", "difference between cc and bcc"]:
        print(
            "Smarty: CC sends a visible copy to others; BCC sends a hidden copy so recipients can't see each other's email addresses.")
    elif clean_input in ["how to avoid burnout", "feeling burned out at work"]:
        print(
            "Smarty: Step away from your screen during lunch, set a hard stop time at the end of the day, and take real breaks.")
    elif clean_input in ["what is a pdf", "why use a pdf"]:
        print(
            "Smarty: A PDF locks in your formatting so a resume, invoice, or document looks identical on every computer or phone.")

    # --- Careers & High-Paying Jobs ---
    elif clean_input in ["which jobs are the best for coding", "best coding jobs", "best programming jobs",
                         "top jobs for coding"]:
        print(
            "Smarty: Some of the top coding jobs are AI/Machine Learning Engineer, Cloud Architect, Software Engineer, Cybersecurity Engineer, and Data Engineer!")
    elif clean_input in ["what are some jobs that give you really good money per hour",
                         "jobs that pay good money per hour", "highest paying hourly jobs",
                         "best paying jobs per hour"]:
        print(
            "Smarty: High-earning hourly roles often include Software Developers, IT Consultants, Electricians, Elevator Mechanics, Registered Nurses, and specialized Freelance Designers.")
    elif clean_input in ["what is the highest paying tech job", "highest paying coding job"]:
        print(
            "Smarty: AI/Machine Learning Engineers, Principal Software Architects, and Staff Cybersecurity Engineers usually sit right at the top of tech pay scales.")
    elif clean_input in ["what coding language should i learn first", "best programming language to learn",
                         "best coding language for jobs"]:
        print(
            "Smarty: Python is an awesome starting point for AI, data, and automation—while JavaScript/TypeScript is huge for web development!")
    elif clean_input in ["how to get a job in coding", "how to become a programmer", "how to get a software job"]:
        print(
            "Smarty: Build real projects you can show off on GitHub, learn data structures and problem-solving, and practice explaining your code clearly.")
    elif clean_input in ["high paying jobs without a degree", "good paying jobs without college"]:
        print(
            "Smarty: Skilled trades like Electricians, Plumbers, and Elevator Mechanics pay really well—plus tech roles like Web Developer or Cloud Admin if you build a strong portfolio!")
    elif clean_input in ["what does a software engineer do", "what is a software engineer"]:
        print(
            "Smarty: Software engineers design, build, test, and maintain apps, websites, and systems—kind of like how a programmer built me!")
    elif clean_input in ["what does a data scientist do", "what is a data scientist"]:
        print(
            "Smarty: Data scientists use coding (especially Python) and statistics to spot patterns in huge sets of data and help companies make smart decisions.")
    elif clean_input in ["what is cybersecurity", "what does a cybersecurity analyst do"]:
        print(
            "Smarty: Cybersecurity pros protect networks, computers, and sensitive data from hackers and digital attacks.")
    elif clean_input in ["how to prepare for a job interview", "job interview tips"]:
        print(
            "Smarty: Research the company ahead of time, practice answering questions with real examples of things you've built or solved, and bring two thoughtful questions for them!")

    # --- Tech Buying & Brand Recommendations ---
    elif clean_input in ["what are really good brands that sell 50 inch tvs", "best 50 inch tv brands",
                         "good brands for 50 inch tv", "best 50 inch tv"]:
        print(
            "Smarty: For a great 50-inch TV, look at Samsung (like the QN90F Neo QLED), LG (their C-series OLEDs are 48-inch and super sharp), Sony (Bravia), or TCL and Hisense if you want strong Mini-LED value on a budget!")
    elif clean_input in ["what are good brands for a 16.5 inch laptop that is touch and flip",
                         "best 16 inch 2 in 1 laptop", "best touch and flip laptop",
                         "16 inch convertible laptop brands", "16.5 inch touch flip laptop"]:
        print(
            "Smarty: Standard big convertibles are usually 16 inches—top brands for 16-inch touch-and-flip (2-in-1) laptops are Lenovo (Yoga 2-in-1), Samsung (Galaxy Book Pro 360), LG (Gram Pro 2-in-1 16), HP (Spectre / OmniBook Flip), and Dell (Inspiron 16 2-in-1)!")
    elif clean_input in ["what is a 2 in 1 laptop", "what is a flip laptop", "touch and flip laptop"]:
        print(
            "Smarty: A 2-in-1 (convertible) laptop has a 360-degree hinge and a touchscreen so you can flip the keyboard all the way back and use it like a tablet or tent stand!")
    elif clean_input in ["oled vs qled", "difference between oled and qled", "which tv screen is better"]:
        print(
            "Smarty: OLED gives you unbeatable deep blacks and movie contrast in dark rooms, while QLED and Mini-LED get much brighter—making them awesome for sunny living rooms!")
    elif clean_input in ["how much ram do i need for a laptop", "how much ram for a laptop", "good laptop specs"]:
        print(
            "Smarty: Aim for at least 16GB of RAM and a 512GB SSD so multitasking, browsing, and coding stay fast and smooth for years.")
    elif clean_input in ["best laptop brands for coding", "good coding laptop brands", "best laptop for programming"]:
        print(
            "Smarty: Apple (MacBook Air/Pro), Lenovo (ThinkPad), Dell (XPS), and Asus (Zenbook / ProArt) are all favorites among programmers for great keyboards and reliability.")
    elif clean_input in ["what does refresh rate mean on a tv", "what is 120hz on a tv", "tv refresh rate"]:
        print(
            "Smarty: Refresh rate (like 60Hz vs 120Hz or 144Hz) is how many times the screen updates per second—higher numbers make fast sports and video games look way smoother!")
    # --- Hard-Level Questions & Deep Trivia ---
    elif clean_input in ["what is an angle of a window degrees", "what is the angle of a window in degrees",
                         "window corner angle"]:
        print(
            "Smarty: A standard rectangular window has four right angles—each corner is 90 degrees, adding up to 360 degrees total!")
    elif clean_input in ["what is the cool way to say directions in math", "cool way to say directions in math",
                         "math word for direction"]:
        print(
            "Smarty: In math and physics, you use 'vectors' (magnitude + direction), 'bearings', or 'azimuth'—or 'unit vectors' like i-hat, j-hat, and k-hat for 3D space!")
    elif clean_input in ["what is big o notation", "what is big o"]:
        print(
            "Smarty: Big O notation measures how fast an algorithm slows down as your data grows—for example, O(1) is instant, while O(n²) gets slow fast.")
    elif clean_input in ["what is quantum entanglement", "explain quantum entanglement"]:
        print(
            "Smarty: It's a physics phenomenon where two particles become linked so measuring one instantly determines the state of the other, no matter how far apart they are.")
    elif clean_input in ["what is eulers identity", "what is the most beautiful equation in math"]:
        print(
            "Smarty: Euler's identity is e^(iπ) + 1 = 0. It links five of math's most famous constants (e, i, π, 1, and 0) in one clean equation.")
    elif clean_input in ["what is schrodingers cat", "explain schrodingers cat"]:
        print(
            "Smarty: It's a famous thought experiment showing quantum superposition—where a system exists in multiple states at once until you observe it.")
    elif clean_input in ["what is recursion in coding", "what is recursion"]:
        print(
            "Smarty: Recursion is when a function calls itself to break a big problem into smaller versions of the exact same problem—just don't forget a base case!")
    elif clean_input in ["what is a black hole singularity", "what is a singularity"]:
        print(
            "Smarty: A singularity is the center of a black hole where gravity crushes matter to infinite density and our current laws of physics break down.")
    elif clean_input in ["how does binary work", "what is binary"]:
        print(
            "Smarty: Binary is base-2 math using only 0s and 1s—each digit represents a power of 2, which is how computers store and process everything.")
    elif clean_input in ["what is the golden ratio", "what is phi"]:
        print(
            "Smarty: The golden ratio (phi) is roughly 1.618—an irrational number that pops up in geometry, Fibonacci spirals, and art.")
    elif clean_input in ["what is dark matter"]:
        print(
            "Smarty: Dark matter is invisible stuff that doesn't emit light, yet makes up about 85% of the universe's matter based on how its gravity pulls on galaxies.")
    elif clean_input in ["what is time dilation"]:
        print(
            "Smarty: According to Einstein's relativity, time actually ticks slower the faster you move or the closer you are to massive gravity.")

    # --- Level: Almost Impossible (PhD / Genius Tier) ---
    elif clean_input in ["what is the riemann hypothesis", "riemann hypothesis"]:
        print(
            "Smarty: One of math's unsolved Millennium Prize problems—it states that all non-trivial zeros of the Riemann zeta function have a real part equal to 1/2, unlocking the deep distribution of prime numbers.")
    elif clean_input in ["what is p vs np", "p versus np"]:
        print(
            "Smarty: Computer science's biggest unsolved question: if a computer can quickly verify a solution to a problem (NP), can it also quickly find that solution from scratch (P)?")
    elif clean_input in ["what is godels incompleteness theorem", "incompleteness theorem"]:
        print(
            "Smarty: Kurt Gödel proved that in any consistent mathematical system complex enough to do basic arithmetic, there will always be true statements that can never be proven within that system.")
    elif clean_input in ["what is the halting problem", "halting problem"]:
        print(
            "Smarty: Alan Turing proved it is mathematically impossible to write a single computer program that can inspect ANY arbitrary program and reliably predict whether it will finish running or loop forever.")
    elif clean_input in ["what is the boltzmann brain paradox", "boltzmann brain"]:
        print(
            "Smarty: A wild thermodynamics paradox suggesting that over infinite random quantum fluctuations, it's statistically more likely for a single self-aware brain with false memories to pop into existence than an entire low-entropy universe!")
    elif clean_input in ["what is hawking radiation", "how do black holes evaporate"]:
        print(
            "Smarty: Quantum fluctuations right outside a black hole's event horizon create virtual particle pairs where one falls in with negative energy and the other escapes—causing the black hole to slowly lose mass over googols of years.")
    elif clean_input in ["what is quantum chromodynamics", "what holds protons together"]:
        print(
            "Smarty: Quantum chromodynamics (QCD) describes the strong nuclear force—where gluons bind quarks together inside protons and neutrons using 'color charge,' getting stronger the farther you try to pull them apart!")
    elif clean_input in ["what is the banach tarski paradox", "banach tarski paradox"]:
        print(
            "Smarty: Using the Axiom of Choice in set theory, you can mathematically decompose a solid 3D sphere into a finite number of non-measurable pieces and reassemble them into TWO identical spheres of the exact same size!")
    elif clean_input in ["what is the fermi paradox", "where are all the aliens"]:
        print(
            "Smarty: Given billions of stars older than our Sun and high odds of Earth-like planets, why haven't we detected any definitive signs of extraterrestrial civilizations yet?")
    elif clean_input in ["what is chirality in chemistry", "what are enantiomers"]:
        print(
            "Smarty: Chirality is when a molecule's mirror image cannot be superimposed onto itself—just like your left and right hands—which can make two chemically identical drugs act completely differently in the human body.")

    # --- Ultra-Specific Rare Facts ---
    elif clean_input in ["why do wombats poop cubes", "what animal poops cubes", "cube poop animal"]:
        print(
            "Smarty: Wombats! Their intestines have varying elasticity—two stiff regions and two flexible regions—which molds their poop into neat cubes so it doesn't roll away when marking territory.")
    elif clean_input in ["which university is older than the aztecs", "is oxford older than the aztec empire",
                         "oldest university vs aztecs"]:
        print(
            "Smarty: Oxford University! Teaching began at Oxford around 1096, more than 200 years before the Aztec Empire was founded in 1325.")
    elif clean_input in ["where can you go south from the us to canada", "what country is south of detroit",
                         "detroit south country"]:
        print(
            "Smarty: Windsor, Ontario! Because of a bend in the Detroit River, looking straight south from downtown Detroit looks directly across into Canada.")
    elif clean_input in ["which language has no numbers", "language without numbers or colors",
                         "what is the piraha language"]:
        print(
            "Smarty: The Pirahã language spoken in the Amazon rainforest has no words for exact numbers (only 'small amount' and 'larger amount'), no color words, and no past or future tenses.")
    elif clean_input in ["where does it rain diamonds", "which planets have diamond rain", "diamond rain planets"]:
        print(
            "Smarty: Saturn and Jupiter (as well as Uranus and Neptune)! Extreme atmospheric pressure crushes carbon soot into solid diamonds falling through their deep atmospheres.")
    elif clean_input in ["do humans glow in the dark", "are humans bioluminescent", "do humans emit light"]:
        print(
            "Smarty: Technically yes! Metabolic chemical reactions cause human bodies to emit a faint visible light, mostly from the face, though it's 1,000 times too dim for human eyes to detect.")
    elif clean_input in ["how old is nintendo", "what did nintendo originally make", "when was nintendo founded"]:
        print(
            "Smarty: Nintendo was founded in 1889 in Kyoto, Japan—originally making handmade hanafuda playing cards the exact same year the Eiffel Tower finished construction!")
    elif clean_input in ["is glass a liquid", "why are old windows thicker at the bottom",
                         "is glass a solid or liquid"]:
        print(
            "Smarty: Glass is an amorphous solid, not a slow-moving liquid. Old cathedral windows are thicker at the bottom because medieval glassblowers spun molten glass into discs and placed the heavier edge down for stability.")
    elif clean_input in ["how many people for a 50 percent chance of same birthday", "what is the birthday paradox",
                         "birthday probability 23 people"]:
        print(
            "Smarty: Just 23 random people! Because you compare every possible pair of people (253 pairs), there's a 50.7% chance two share a birthday—and with 70 people, it hits 99.9%.")
    elif clean_input in ["what is a milky sea", "glowing ocean visible from space", "milky sea phenomenon"]:
        print(
            "Smarty: A Milky Sea is a rare Indian Ocean event where trillions of bioluminescent bacteria glow continuously across over 15,000 square kilometers—bright enough for satellites to photograph from orbit.")
    # --- Space & Astronomy ---
    elif clean_input in ["how many light years is the sun", "how far is the sun in light years",
                         "distance to the sun in light years"]:
        print(
            "Smarty: The Sun is actually way closer than a full light-year—it's about 8 light-minutes away (around 0.0000158 light-years, or 150 million km)!")
    elif clean_input in ["what do we call our galaxy", "what is our galaxy called", "name of our galaxy",
                         "what is the name of our galaxy"]:
        print(
            "Smarty: We live in the Milky Way galaxy—a huge barred spiral galaxy containing hundreds of billions of stars!")
    elif clean_input in ["what is the biggest planet", "largest planet", "biggest planet in our solar system"]:
        print(
            "Smarty: Jupiter is the biggest planet in our solar system—it's so massive that more than 1,300 Earths could fit inside it!")
    elif clean_input in ["name all the planets", "list all the planets", "what are all the planets",
                         "all the planets in order"]:
        print("Smarty: In order from the Sun: Mercury, Venus, Earth, Mars, Jupiter, Saturn, Uranus, and Neptune!")
    elif clean_input in ["what is the closest star to earth", "closest star besides the sun",
                         "nearest star to the sun"]:
        print("Smarty: Besides our Sun, the closest star is Proxima Centauri—located about 4.24 light-years away!")
    elif clean_input in ["what is the hottest planet", "hottest planet in our solar system"]:
        print(
            "Smarty: Venus is the hottest planet at around 465°C (870°F)—even hotter than Mercury because its thick carbon dioxide atmosphere traps heat!")
    elif clean_input in ["what is a light year", "how long is a light year"]:
        print(
            "Smarty: A light-year is a measure of distance, not time—it's how far light travels in one year, which is about 9.46 trillion kilometers (5.88 trillion miles)!")
    elif clean_input in ["how many moons does earth have", "what is our moon called"]:
        print(
            "Smarty: Earth has 1 permanent natural moon—officially called the Moon (or Luna in Latin)—and it's about 384,400 km away.")
    elif clean_input in ["what is at the center of our galaxy", "center of the milky way"]:
        print(
            "Smarty: At the center of the Milky Way sits Sagittarius A*, a supermassive black hole with a mass over 4 million times that of our Sun!")
    elif clean_input in ["why is mars red", "why is mars called the red planet"]:
        print("Smarty: Mars looks red because its surface soil and dust are packed with iron oxide—basically rust!")

    # --- World Geography, Biology, History & Culture ---
    elif clean_input in ["what is the longest river in the world", "longest river"]:
        print(
            "Smarty: The Nile River in Africa is widely ranked as the longest river at around 6,650 km, though the Amazon carries way more water!")
    elif clean_input in ["what is the largest desert in the world", "biggest desert"]:
        print(
            "Smarty: Believe it or not, Antarctica is the largest desert on Earth because it gets almost no precipitation—followed by the Sahara as the largest hot desert!")
    elif clean_input in ["what is the smallest country in the world", "smallest country"]:
        print(
            "Smarty: Vatican City is the smallest country in the world at just 0.49 square kilometers, located right inside Rome, Italy.")
    elif clean_input in ["what is the largest country in the world", "biggest country"]:
        print(
            "Smarty: Russia is the largest country by land area, spanning 11 time zones across Eastern Europe and Northern Asia (with Canada right behind at #2)!")
    elif clean_input in ["where is the great barrier reef", "what is the great barrier reef"]:
        print(
            "Smarty: The Great Barrier Reef is off the coast of Queensland, Australia—it's the world's largest coral reef system and can even be seen from space.")
    elif clean_input in ["what is the deepest part of the ocean", "deepest ocean point"]:
        print(
            "Smarty: Challenger Deep in the Mariana Trench is the deepest known point in Earth's oceans, plunging nearly 11,000 meters (36,000 feet) down!")
    elif clean_input in ["what is the fastest land animal", "fastest animal"]:
        print(
            "Smarty: On land, the cheetah hits up to 112 km/h (70 mph) in short bursts—while in the air, the peregrine falcon dives at over 320 km/h (200 mph)!")
    elif clean_input in ["what is the largest animal on earth", "biggest animal"]:
        print(
            "Smarty: The blue whale is the largest animal known to have ever lived—growing up to 30 meters long, with a heart roughly the size of a small car!")
    elif clean_input in ["how do plants make food", "what is photosynthesis"]:
        print(
            "Smarty: Through photosynthesis, plants use sunlight, water, and carbon dioxide to create glucose (energy) and release the oxygen we breathe.")
    elif clean_input in ["what is dna", "what does dna stand for"]:
        print(
            "Smarty: DNA stands for deoxyribonucleic acid—it's the double-helix molecule inside your cells that carries the genetic instructions for building and running your body.")
    elif clean_input in ["why do leaves change color in fall", "why do leaves turn orange"]:
        print(
            "Smarty: As days get shorter in autumn, trees stop making green chlorophyll, revealing the yellow, orange, and red pigments that were hiding underneath!")
    elif clean_input in ["how many hearts does an octopus have", "octopus hearts"]:
        print(
            "Smarty: An octopus has 3 hearts, 9 brains (one central brain plus a mini-brain in each of its 8 arms), and blue copper-based blood!")
    elif clean_input in ["who invented the internet", "how did the internet start"]:
        print(
            "Smarty: The internet grew out of ARPANET in the late 1960s, with Vint Cerf and Bob Kahn inventing TCP/IP—and Tim Berners-Lee later inventing the World Wide Web in 1989!")
    elif clean_input in ["who built the pyramids", "how old are the pyramids"]:
        print(
            "Smarty: The Great Pyramid of Giza in Egypt was built over 4,500 years ago by tens of thousands of skilled paid workers—not slaves, as older myths claimed.")
    elif clean_input in ["who invented the telephone", "who made the first phone"]:
        print(
            "Smarty: Alexander Graham Bell was awarded the first U.S. patent for the telephone in 1876—and he actually did much of his work in Brantford, Ontario!")
    elif clean_input in ["what was the first video game", "first video game ever"]:
        print(
            "Smarty: One of the very first video games was 'Tennis for Two' created on an oscilloscope in 1958, followed by 'Spacewar!' in 1962 and 'Pong' in 1972.")
    elif clean_input in ["who painted the mona lisa", "who made the mona lisa"]:
        print(
            "Smarty: Leonardo da Vinci painted the Mona Lisa in the early 1500s—it now hangs behind bulletproof glass at the Louvre in Paris.")
    elif clean_input in ["why does honey never spoil", "does honey go bad"]:
        print(
            "Smarty: Real honey has super low moisture, high acidity, and natural hydrogen peroxide—archaeologists have found 3,000-year-old honey in Egyptian tombs that's still edible!")
    elif clean_input in ["is a tomato a fruit or a vegetable", "is tomato a fruit"]:
        print(
            "Smarty: Botanically, a tomato is a fruit because it grows from a flower and holds seeds—though in the kitchen, chefs treat it like a vegetable!")
    elif clean_input in ["how many keys are on a standard piano", "piano keys count"]:
        print("Smarty: A full-size standard piano has 88 keys—52 white keys and 36 black keys.")
    elif clean_input in ["what are the primary colors", "primary colors"]:
        print(
            "Smarty: For paint and ink, the traditional primary colors are red, yellow, and blue—while for digital screens and light, they're red, green, and blue (RGB)!")
    elif clean_input in ["why do onions make you cry", "why do onions burn your eyes"]:
        print(
            "Smarty: Cutting an onion releases a gas called syn-propanethial-S-oxide that reacts with the water in your eyes to form a mild acid, triggering tears to wash it out.")
    # --- Space & Astronomy ---
    elif clean_input in ["how many light years is the sun", "how far is the sun in light years",
                         "distance to the sun in light years"]:
        print(
            "Smarty: The Sun is actually way closer than a full light-year—it's about 8 light-minutes away (around 0.0000158 light-years, or 150 million km)!")
    elif clean_input in ["what do we call our galaxy", "what is our galaxy called", "name of our galaxy",
                         "what is the name of our galaxy"]:
        print(
            "Smarty: We live in the Milky Way galaxy—a huge barred spiral galaxy containing hundreds of billions of stars!")
    elif clean_input in ["what is the biggest planet", "largest planet", "biggest planet in our solar system"]:
        print(
            "Smarty: Jupiter is the biggest planet in our solar system—it's so massive that more than 1,300 Earths could fit inside it!")
    elif clean_input in ["name all the planets", "list all the planets", "what are all the planets",
                         "all the planets in order"]:
        print("Smarty: In order from the Sun: Mercury, Venus, Earth, Mars, Jupiter, Saturn, Uranus, and Neptune!")
    elif clean_input in ["what is the closest star to earth", "closest star besides the sun",
                         "nearest star to the sun"]:
        print("Smarty: Besides our Sun, the closest star is Proxima Centauri—located about 4.24 light-years away!")
    elif clean_input in ["what is the hottest planet", "hottest planet in our solar system"]:
        print(
            "Smarty: Venus is the hottest planet at around 465°C (870°F)—even hotter than Mercury because its thick carbon dioxide atmosphere traps heat!")
    elif clean_input in ["what is a light year", "how long is a light year"]:
        print(
            "Smarty: A light-year is a measure of distance, not time—it's how far light travels in one year, which is about 9.46 trillion kilometers (5.88 trillion miles)!")
    elif clean_input in ["how many moons does earth have", "what is our moon called"]:
        print(
            "Smarty: Earth has 1 permanent natural moon—officially called the Moon (or Luna in Latin)—and it's about 384,400 km away.")
    elif clean_input in ["what is at the center of our galaxy", "center of the milky way"]:
        print(
            "Smarty: At the center of the Milky Way sits Sagittarius A*, a supermassive black hole with a mass over 4 million times that of our Sun!")
    elif clean_input in ["why is mars red", "why is mars called the red planet"]:
        print("Smarty: Mars looks red because its surface soil and dust are packed with iron oxide—basically rust!")

    # --- World Geography, Biology, History & Culture ---
    elif clean_input in ["what is the longest river in the world", "longest river"]:
        print(
            "Smarty: The Nile River in Africa is widely ranked as the longest river at around 6,650 km, though the Amazon carries way more water!")
    elif clean_input in ["what is the largest desert in the world", "biggest desert"]:
        print(
            "Smarty: Believe it or not, Antarctica is the largest desert on Earth because it gets almost no precipitation—followed by the Sahara as the largest hot desert!")
    elif clean_input in ["what is the smallest country in the world", "smallest country"]:
        print(
            "Smarty: Vatican City is the smallest country in the world at just 0.49 square kilometers, located right inside Rome, Italy.")
    elif clean_input in ["what is the largest country in the world", "biggest country"]:
        print(
            "Smarty: Russia is the largest country by land area, spanning 11 time zones across Eastern Europe and Northern Asia (with Canada right behind at #2)!")
    elif clean_input in ["where is the great barrier reef", "what is the great barrier reef"]:
        print(
            "Smarty: The Great Barrier Reef is off the coast of Queensland, Australia—it's the world's largest coral reef system and can even be seen from space.")
    elif clean_input in ["what is the deepest part of the ocean", "deepest ocean point"]:
        print(
            "Smarty: Challenger Deep in the Mariana Trench is the deepest known point in Earth's oceans, plunging nearly 11,000 meters (36,000 feet) down!")
    elif clean_input in ["what is the fastest land animal", "fastest animal"]:
        print(
            "Smarty: On land, the cheetah hits up to 112 km/h (70 mph) in short bursts—while in the air, the peregrine falcon dives at over 320 km/h (200 mph)!")
    elif clean_input in ["what is the largest animal on earth", "biggest animal"]:
        print(
            "Smarty: The blue whale is the largest animal known to have ever lived—growing up to 30 meters long, with a heart roughly the size of a small car!")
    elif clean_input in ["how do plants make food", "what is photosynthesis"]:
        print(
            "Smarty: Through photosynthesis, plants use sunlight, water, and carbon dioxide to create glucose (energy) and release the oxygen we breathe.")
    elif clean_input in ["what is dna", "what does dna stand for"]:
        print(
            "Smarty: DNA stands for deoxyribonucleic acid—it's the double-helix molecule inside your cells that carries the genetic instructions for building and running your body.")
    elif clean_input in ["why do leaves change color in fall", "why do leaves turn orange"]:
        print(
            "Smarty: As days get shorter in autumn, trees stop making green chlorophyll, revealing the yellow, orange, and red pigments that were hiding underneath!")
    elif clean_input in ["how many hearts does an octopus have", "octopus hearts"]:
        print(
            "Smarty: An octopus has 3 hearts, 9 brains (one central brain plus a mini-brain in each of its 8 arms), and blue copper-based blood!")
    elif clean_input in ["who invented the internet", "how did the internet start"]:
        print(
            "Smarty: The internet grew out of ARPANET in the late 1960s, with Vint Cerf and Bob Kahn inventing TCP/IP—and Tim Berners-Lee later inventing the World Wide Web in 1989!")
    elif clean_input in ["who built the pyramids", "how old are the pyramids"]:
        print(
            "Smarty: The Great Pyramid of Giza in Egypt was built over 4,500 years ago by tens of thousands of skilled paid workers—not slaves, as older myths claimed.")
    elif clean_input in ["who invented the telephone", "who made the first phone"]:
        print(
            "Smarty: Alexander Graham Bell was awarded the first U.S. patent for the telephone in 1876—and he actually did much of his work in Brantford, Ontario!")
    elif clean_input in ["what was the first video game", "first video game ever"]:
        print(
            "Smarty: One of the very first video games was 'Tennis for Two' created on an oscilloscope in 1958, followed by 'Spacewar!' in 1962 and 'Pong' in 1972.")
    elif clean_input in ["who painted the mona lisa", "who made the mona lisa"]:
        print(
            "Smarty: Leonardo da Vinci painted the Mona Lisa in the early 1500s—it now hangs behind bulletproof glass at the Louvre in Paris.")
    elif clean_input in ["why does honey never spoil", "does honey go bad"]:
        print(
            "Smarty: Real honey has super low moisture, high acidity, and natural hydrogen peroxide—archaeologists have found 3,000-year-old honey in Egyptian tombs that's still edible!")
    elif clean_input in ["is a tomato a fruit or a vegetable", "is tomato a fruit"]:
        print(
            "Smarty: Botanically, a tomato is a fruit because it grows from a flower and holds seeds—though in the kitchen, chefs treat it like a vegetable!")
    elif clean_input in ["how many keys are on a standard piano", "piano keys count"]:
        print("Smarty: A full-size standard piano has 88 keys—52 white keys and 36 black keys.")
    elif clean_input in ["what are the primary colors", "primary colors"]:
        print(
            "Smarty: For paint and ink, the traditional primary colors are red, yellow, and blue—while for digital screens and light, they're red, green, and blue (RGB)!")
    elif clean_input in ["why do onions make you cry", "why do onions burn your eyes"]:
        print(
            "Smarty: Cutting an onion releases a gas called syn-propanethial-S-oxide that reacts with the water in your eyes to form a mild acid, triggering tears to wash it out.")
    # --- World Records (Specific Q&As) ---
    elif clean_input in ["who is the richest person in the world", "who is the richest", "richest person in the world",
                         "richest person alive"]:
        print(
            "Smarty: Elon Musk holds the #1 spot as the richest person in the world in 2026 (around $890B–$900B net worth, driven by SpaceX and Tesla), followed by Jeff Bezos and Mark Zuckerberg!")
    elif clean_input in ["who was the richest person in history", "richest person of all time", "richest human ever"]:
        print(
            "Smarty: Historians widely consider Mansa Musa—the 14th-century emperor of the Mali Empire—to be the richest person in history, with wealth so vast it literally disrupted regional gold economies when he traveled!")
    elif clean_input in ["what is the tallest building in the world", "tallest skyscraper in the world",
                         "tallest building"]:
        print(
            "Smarty: The Burj Khalifa in Dubai holds the world record as the tallest completed building at 828 meters (2,717 feet) with 163 floors!")
    elif clean_input in ["who is the fastest man in the world", "fastest 100m world record", "fastest sprinter ever"]:
        print(
            "Smarty: Usain Bolt holds the human 100-meter sprint world record at 9.58 seconds (set in 2009), hitting a peak speed of nearly 44 km/h (27.33 mph)!")
    elif clean_input in ["who is the tallest person ever recorded", "tallest human ever", "tallest man in history"]:
        print(
            "Smarty: Robert Wadlow holds the Guinness World Record as the tallest person in verified history at 2.72 meters (8 feet 11.1 inches) tall!")
    elif clean_input in ["what is the fastest roller coaster in the world", "fastest roller coaster"]:
        print(
            "Smarty: Formula Rossa at Ferrari World in Abu Dhabi holds the record for the fastest operating roller coaster, launching riders to 240 km/h (149 mph) in 4.9 seconds!")
    elif clean_input in ["what is the longest bridge in the world", "longest bridge"]:
        print(
            "Smarty: The Danyang–Kunshan Grand Bridge in China is the longest bridge in the world at 164.8 kilometers (102.4 miles) long!")
    elif clean_input in ["what is the hottest temperature ever recorded on earth", "hottest temperature on earth",
                         "highest temperature recorded"]:
        print(
            "Smarty: The highest reliably recorded air temperature on Earth was 56.7°C (134°F) in Furnace Creek, Death Valley, California in 1913!")
    elif clean_input in ["what is the coldest temperature ever recorded on earth", "coldest temperature on earth",
                         "lowest temperature recorded"]:
        print(
            "Smarty: The coldest natural air temperature ever recorded on Earth was -89.2°C (-128.6°F) at Vostok Station in Antarctica in 1983!")
    elif clean_input in ["who has the most olympic gold medals", "most olympic medals ever"]:
        print(
            "Smarty: Swimmer Michael Phelps holds the all-time Olympic record with 28 total medals, including 23 gold medals!")
    # --- Extended History Pack (Canadian, Ancient, Medieval & Modern) ---
    elif clean_input in ["when did alberta become a province", "when was alberta founded",
                         "alberta confederation date"]:
        print(
            "Smarty: Alberta officially became a Canadian province on September 1, 1905—on the exact same day as Saskatchewan!")
    elif clean_input in ["when was the canadian flag adopted", "when did canada get its maple leaf flag",
                         "history of the canadian flag"]:
        print(
            "Smarty: Canada officially raised its red-and-white Maple Leaf flag for the first time on February 15, 1965, replacing the Red Ensign.")
    elif clean_input in ["what was the battle of vimy ridge", "when was the battle of vimy ridge",
                         "vimy ridge history"]:
        print(
            "Smarty: In April 1917 during WWI, all four divisions of the Canadian Corps fought together for the first time to capture Vimy Ridge in France—a defining moment for Canadian national identity.")
    elif clean_input in ["when was the canadian pacific railway completed", "when was the last spike driven in canada"]:
        print(
            "Smarty: The Canadian Pacific Railway's 'Last Spike' was driven at Craigellachie, British Columbia on November 7, 1885, linking Canada from coast to coast.")
    elif clean_input in ["who discovered insulin", "when was insulin discovered", "canadian insulin discovery"]:
        print(
            "Smarty: In 1921 at the University of Toronto, Frederick Banting, Charles Best, John Macleod, and James Collip discovered insulin—saving millions of lives worldwide.")
    elif clean_input in ["what was the war of 1812", "who won the war of 1812"]:
        print(
            "Smarty: Fought from 1812 to 1815 between the United States and Britain (including British North America/Canada), it ended in a stalemate with borders restored—and helped shape Canadian identity.")
    elif clean_input in ["what was the underground railroad", "underground railroad canada"]:
        print(
            "Smarty: In the 1800s, the Underground Railroad was a secret network of routes and safe houses that helped tens of thousands of enslaved African Americans escape to freedom in Canada.")
    elif clean_input in ["who was terry fox", "what was the marathon of hope"]:
        print(
            "Smarty: In 1980, Canadian athlete Terry Fox ran 5,373 km across Canada on one prosthetic leg to raise money for cancer research—inspiring annual Terry Fox Runs worldwide.")
    elif clean_input in ["who was viola desmond", "why is viola desmond on the 10 dollar bill"]:
        print(
            "Smarty: In 1946, Black Nova Scotian businesswoman Viola Desmond challenged racial segregation by refusing to leave a whites-only theater section in New Glasgow—sparking civil rights change in Canada.")
    elif clean_input in ["when did women get the right to vote in canada", "canadian women suffrage"]:
        print(
            "Smarty: Manitoba became the first province to grant women the right to vote in 1916, and federal voting rights followed for most women in 1918 (with all citizens included by 1960).")
    elif clean_input in ["who was julius caesar", "when was julius caesar assassinated"]:
        print(
            "Smarty: Julius Caesar was a Roman general and dictator who transformed the Roman Republic—he was assassinated by Roman senators on the Ides of March (March 15), 44 BC.")
    elif clean_input in ["who was alexander the great", "what did alexander the great do"]:
        print(
            "Smarty: Alexander the Great was the ancient Macedonian king who built one of the largest empires in history—stretching from Greece to Egypt and India—before dying at age 32 in 323 BC.")
    elif clean_input in ["what was the silk road", "why was the silk road important"]:
        print(
            "Smarty: The Silk Road was an ancient network of overland and sea trade routes connecting China to the Middle East and Europe, spreading silk, spices, paper, gunpowder, and ideas.")
    elif clean_input in ["who built the great wall of china", "when was the great wall of china built"]:
        print(
            "Smarty: Construction on the Great Wall of China began over 2,200 years ago under Emperor Qin Shi Huang to defend northern borders, with most of the surviving stone wall built during the Ming Dynasty.")
    elif clean_input in ["what happened to pompeii", "when did mount vesuvius erupt"]:
        print(
            "Smarty: In 79 AD, Mount Vesuvius erupted in Italy and buried the Roman city of Pompeii under meters of volcanic ash—preserving buildings, art, and daily life for centuries.")
    elif clean_input in ["what was the magna carta", "when was the magna carta signed"]:
        print(
            "Smarty: Signed by King John of England in 1215, the Magna Carta established the historic principle that everyone—including the king—is subject to the law.")
    elif clean_input in ["what was the black death", "when was the black death"]:
        print(
            "Smarty: The Black Death was a devastating bubonic plague pandemic that swept across Europe and Asia in the mid-1300s (peaking 1347–1351), wiping out roughly a third to half of Europe's population.")
    elif clean_input in ["what was the renaissance", "when did the renaissance happen"]:
        print(
            "Smarty: Spanning roughly the 1300s to 1600s, the Renaissance was a cultural rebirth in Europe sparked in Italy that revolutionized art, science, architecture, and human thought.")
    elif clean_input in ["who was leonardo da vinci", "what did leonardo da vinci invent"]:
        print(
            "Smarty: Leonardo da Vinci (1452–1519) was the ultimate Renaissance polymath—famous for painting the Mona Lisa and The Last Supper while sketching flying machines, parachutes, and anatomy studies.")
    elif clean_input in ["when did christopher columbus reach the americas", "1492 columbus"]:
        print(
            "Smarty: In 1492, Italian navigator Christopher Columbus sailed west for Spain and landed in the Caribbean—though Norse explorer Leif Erikson had already reached Newfoundland around 1000 AD!")
    elif clean_input in ["who were the vikings", "did vikings reach canada"]:
        print(
            "Smarty: Vikings were Norse seafarers from Scandinavia (late 700s to 1066 AD)—and archaeological remains at L'Anse aux Meadows in Newfoundland prove they reached Canada 500 years before Columbus!")
    elif clean_input in ["what was the industrial revolution", "when was the industrial revolution"]:
        print(
            "Smarty: Starting in Britain in the late 1700s, the Industrial Revolution shifted humanity from hand-crafted farming societies to steam engines, factories, railways, and modern cities.")
    elif clean_input in ["when was the american revolution", "when did the us declare independence"]:
        print(
            "Smarty: The American Revolutionary War ran from 1775 to 1783, with the 13 American colonies adopting the Declaration of Independence on July 4, 1776.")
    elif clean_input in ["when was the french revolution", "what caused the french revolution"]:
        print(
            "Smarty: Beginning in 1789 with the storming of the Bastille, the French Revolution overthrew France's absolute monarchy amid economic crisis, inequality, and Enlightenment ideas.")
    elif clean_input in ["who was napoleon bonaparte", "when was the battle of waterloo"]:
        print(
            "Smarty: Napoleon Bonaparte rose from the French Revolution to become Emperor of France, conquering much of Europe until his final defeat at the Battle of Waterloo in 1815.")
    elif clean_input in ["when was the american civil war", "who won the american civil war"]:
        print(
            "Smarty: Fought from 1861 to 1865 between the Northern Union and Southern Confederacy over slavery and states' rights, the Union victory preserved the United States and abolished slavery.")
    elif clean_input in ["who was harriet tubman", "what did harriet tubman do"]:
        print(
            "Smarty: Harriet Tubman escaped slavery and risked her life on roughly 13 missions to guide dozens of enslaved people to freedom via the Underground Railroad—including to St. Catharines, Ontario.")
    elif clean_input in ["when did the russian revolution happen", "when was the soviet union formed"]:
        print(
            "Smarty: In 1917, two revolutions in Russia toppled Tsar Nicholas II and brought Vladimir Lenin's Bolsheviks to power, leading to the creation of the Soviet Union in 1922.")
    elif clean_input in ["what caused the great depression", "when was the great depression"]:
        print(
            "Smarty: Triggered by the October 1929 Wall Street stock market crash, the Great Depression was a severe global economic crisis throughout the 1930s with massive unemployment and drought.")
    elif clean_input in ["what was d day", "when was d day in world war 2"]:
        print(
            "Smarty: On June 6, 1944, Allied forces—including 14,000 Canadians at Juno Beach—launched the largest amphibious invasion in history on the beaches of Normandy, France.")
    elif clean_input in ["what was the cold war", "when did the cold war end"]:
        print(
            "Smarty: From roughly 1947 to 1991, the Cold War was a tense geopolitical and nuclear standoff between the United States and the Soviet Union—ending when the USSR dissolved in December 1991.")
    elif clean_input in ["who was nelson mandela", "what was apartheid"]:
        print(
            "Smarty: Nelson Mandela spent 27 years in prison fighting South Africa's racist Apartheid system before being freed in 1990 and becoming South Africa's first Black president in 1994.")
    elif clean_input in ["who was martin luther king jr", "when was the i have a dream speech"]:
        print(
            "Smarty: Dr. Martin Luther King Jr. led the American Civil Rights Movement using nonviolent protest, delivering his iconic 'I Have a Dream' speech in Washington, D.C. on August 28, 1963.")
    elif clean_input in ["when was the first airplane flight", "who invented the airplane"]:
        print(
            "Smarty: Orville and Wilbur Wright achieved the first controlled, sustained, powered airplane flight at Kitty Hawk, North Carolina on December 17, 1903.")
    elif clean_input in ["what was the space race", "who put the first satellite in space"]:
        print(
            "Smarty: The Space Race was the Cold War competition between the US and USSR—starting when the Soviets launched Sputnik 1 in 1957 and peaking with NASA's Apollo 11 Moon landing in 1969.")
    # --- Extended World Records Pack (Specific Q&As) ---
    elif clean_input in ["what is the fastest production car in the world", "fastest car in the world",
                         "fastest street legal car"]:
        print(
            "Smarty: The BYD Yangwang U9 Xtreme holds the Guinness World Record as the fastest production car in the world, hitting 503.17 km/h (312.66 mph) in November 2026!")
    elif clean_input in ["who has the most youtube subscribers", "most subscribed youtube channel",
                         "biggest youtuber in the world"]:
        print(
            "Smarty: MrBeast is the #1 most-subscribed channel on YouTube with over 530 million subscribers as of December 2026—becoming the first channel ever to pass 500 million!")
    elif clean_input in ["what is the highest grossing movie of all time", "biggest movie at the box office"]:
        print(
            "Smarty: Avatar (2009) remains the #1 highest-grossing movie of all time worldwide at over $2.92 billion, followed by Avengers: Endgame and Spider-Man: Brand New Day (2026) at #3!")
    elif clean_input in ["what is the best selling video game of all time", "most sold video game ever"]:
        print(
            "Smarty: Minecraft is the #1 best-selling video game of all time with over 300 million copies sold across platforms, ahead of Grand Theft Auto V!")
    elif clean_input in ["what is the best selling console of all time", "most sold game console ever"]:
        print(
            "Smarty: The PlayStation 2 (PS2) holds the world record as the best-selling video game console of all time, with over 160 million units sold worldwide!")
    elif clean_input in ["who has the most grammy awards", "most grammys won by an artist"]:
        print(
            "Smarty: Beyoncé holds the all-time record for the most Grammy Awards won by any artist in history, with 35 Grammy wins!")
    elif clean_input in ["who has the most nba points", "nba all time scoring leader"]:
        print(
            "Smarty: LeBron James holds the NBA all-time scoring record, becoming the first player in league history to surpass 40,000 career regular-season points!")
    elif clean_input in ["who has the most nhl goals", "nhl all time goal record"]:
        print(
            "Smarty: Alex Ovechkin broke Wayne Gretzky's long-standing NHL record of 894 goals to become the all-time leading goal scorer in NHL history!")
    elif clean_input in ["who has the most career goals in soccer", "most goals in football history"]:
        print(
            "Smarty: Cristiano Ronaldo holds the Guinness World Record for the most official career goals in men's football history, surpassing 900+ career goals!")
    elif clean_input in ["what is the longest swimming pool in the world", "biggest swimming pool"]:
        print(
            "Smarty: The San Alfonso del Mar resort pool in Algarrobo, Chile holds the record as the world's largest crystalline lagoon pool—stretching over 1 kilometer (3,323 feet) long!")
    elif clean_input in ["what is the deepest swimming pool in the world", "deepest diving pool"]:
        print(
            "Smarty: Deep Dive Dubai holds the world record as the deepest swimming pool for diving at 60 meters (196 feet) deep, complete with an underwater sunken city!")
    elif clean_input in ["what is the longest train journey in the world", "longest continuous train ride"]:
        print(
            "Smarty: You can travel roughly 18,755 km (11,654 miles) by connected train routes from Lagos, Portugal all the way to Singapore—taking around 21 days!")
    elif clean_input in ["what is the shortest commercial flight in the world", "shortest plane flight"]:
        print(
            "Smarty: Loganair's flight between the Scottish islands of Westray and Papa Westray covers just 2.7 km (1.7 miles)—the flight lasts about 90 seconds (and 53 seconds with a tailwind)!")
    elif clean_input in ["what is the longest non stop commercial flight", "longest flight in the world"]:
        print(
            "Smarty: Singapore Airlines' non-stop route between New York (JFK) and Singapore covers over 15,300 km (9,500 miles) and takes roughly 18.5 to 19 hours!")
    elif clean_input in ["what is the heaviest land animal", "biggest land animal in the world"]:
        print(
            "Smarty: The African bush elephant holds the record as the heaviest living land animal, with large bulls weighing up to 6,000–7,000 kg (over 13,000 lbs)!")
    elif clean_input in ["what is the tallest animal in the world", "tallest living animal"]:
        print(
            "Smarty: The giraffe is the tallest living land animal, reaching up to 5.5 to 6 meters (18–20 feet) tall—their legs alone are taller than most humans!")
    elif clean_input in ["what is the oldest living tree in the world", "oldest tree on earth"]:
        print(
            "Smarty: Methuselah, a Great Basin bristlecone pine in California's White Mountains, is over 4,850 years old—making it older than the Egyptian pyramids!")
    elif clean_input in ["what is the largest living organism on earth", "biggest living thing in the world"]:
        print(
            "Smarty: A giant honey fungus (Armillaria ostoyae) in Oregon's Malheur National Forest spans nearly 10 square kilometers underground and is thousands of years old!")
    elif clean_input in ["what is the loudest animal on earth", "loudest creature in the world"]:
        print(
            "Smarty: The sperm whale produces clicking sounds up to 230 decibels underwater—loud enough to rupture human eardrums and travel hundreds of kilometers through the ocean!")
    elif clean_input in ["what is the most venomous animal in the world", "deadliest venomous creature"]:
        print(
            "Smarty: The Australian box jellyfish is considered the most venomous marine animal—its stingers can trigger cardiac arrest within minutes!")
    elif clean_input in ["what is the largest volcano on earth", "biggest active volcano"]:
        print(
            "Smarty: Mauna Loa in Hawaii is the largest active volcano on Earth by volume—rising over 9 km from its base on the ocean floor, taller than Mount Everest from base to peak!")
    elif clean_input in ["what is the tallest waterfall in the world", "highest waterfall on earth"]:
        print(
            "Smarty: Angel Falls in Venezuela is the world's tallest uninterrupted waterfall, plunging 979 meters (3,212 feet) straight down!")
    elif clean_input in ["what is the largest cave in the world", "biggest cave on earth"]:
        print(
            "Smarty: Hang Son Doong in Vietnam is the largest known cave passage by volume—big enough to fit a 40-story skyscraper and its own jungle and weather system inside!")
    elif clean_input in ["what is the fastest wind speed ever recorded on earth", "strongest wind gust recorded"]:
        print(
            "Smarty: An automated weather station on Barrow Island, Australia recorded a non-tornadic wind gust of 408 km/h (253 mph) during Cyclone Olivia in 1996!")
    elif clean_input in ["what is the wettest place on earth", "rainiest place in the world"]:
        print(
            "Smarty: Mawsynram in Meghalaya, India holds the Guinness World Record as the wettest inhabited place on Earth, averaging nearly 11,872 mm (467 inches) of rain a year!")
    elif clean_input in ["what is the driest place on earth", "driest desert in the world"]:
        print(
            "Smarty: Parts of the Atacama Desert in Chile haven't recorded measurable rainfall for centuries—making it the driest non-polar desert on Earth!")
    elif clean_input in ["who has the longest fingernails ever recorded", "longest fingernails world record"]:
        print(
            "Smarty: Lưu Công Huyền of Vietnam featured in Guinness World Records 2026 with fingernails grown over 34 years to a combined length of over 19 feet (5.9 meters)!")
    elif clean_input in ["what is the largest pizza ever made", "biggest pizza world record"]:
        print(
            "Smarty: A team in Los Angeles broke the Guinness World Record in 2023 by baking a single pizza measuring 1,299 square meters (13,990 square feet)—sliced into over 68,000 pieces!")
    elif clean_input in ["who is the fastest typist in the world", "fastest typing speed record"]:
        print(
            "Smarty: Competitive typists on modern mechanical keyboards have hit burst speeds over 300 words per minute—while Barbara Blackburn held the classic typewriter record at 212 wpm!")
    elif clean_input in ["what is the fastest rubiks cube solve", "rubiks cube world record"]:
        print(
            "Smarty: Human speedcubers have pushed the official WCA 3x3 single-solve world record down to the low 3-second range—faster than most people can blink twice!")
    # --- Who Created This? (Inventors, Founders & Creators) ---
    elif clean_input in ["who created python", "who invented python", "who made python language"]:
        print(
            "Smarty: Dutch programmer Guido van Rossum created Python in the late 1980s and first released it in 1991—naming it after the comedy group Monty Python!")
    elif clean_input in ["who created minecraft", "who made minecraft", "who invented minecraft"]:
        print(
            "Smarty: Markus 'Notch' Persson created the original version of Minecraft in 2009 at Mojang, before Jens 'Jeb' Bergensten took over lead development!")
    elif clean_input in ["who created youtube", "who founded youtube", "who made youtube"]:
        print(
            "Smarty: Former PayPal employees Chad Hurley, Steve Chen, and Jawed Karim founded YouTube in February 2005—with 'Me at the zoo' uploaded as the very first video!")
    elif clean_input in ["who created apple", "who founded apple", "who started apple"]:
        print(
            "Smarty: Steve Jobs, Steve Wozniak, and Ronald Wayne founded Apple Computer on April 1, 1976, in California!")
    elif clean_input in ["who created microsoft", "who founded microsoft", "who started microsoft"]:
        print(
            "Smarty: Bill Gates and Paul Allen founded Microsoft on April 4, 1975, originally writing BASIC interpreters for early personal computers!")
    elif clean_input in ["who created google", "who founded google", "who started google"]:
        print(
            "Smarty: Larry Page and Sergey Brin founded Google in September 1998 while they were PhD students at Stanford University!")
    elif clean_input in ["who created amazon", "who founded amazon", "who started amazon"]:
        print(
            "Smarty: Jeff Bezos founded Amazon on July 5, 1994, out of his garage in Bellevue, Washington—starting out as an online bookstore!")
    elif clean_input in ["who created roblox", "who made roblox", "who founded roblox"]:
        print(
            "Smarty: David Baszucki and Erik Cassel created Roblox in 2004 (originally testing it under the name DynaBlocks) before officially launching it in 2006!")
    elif clean_input in ["who created fortnite", "who made fortnite"]:
        print("Smarty: Epic Games (founded by Tim Sweeney) developed and released Fortnite in 2017!")
    elif clean_input in ["who invented basketball", "who created basketball"]:
        print(
            "Smarty: Canadian physical education instructor Dr. James Naismith invented basketball in December 1891 in Springfield, Massachusetts using two peach baskets and a soccer ball!")
    elif clean_input in ["who invented the light bulb", "who created the light bulb"]:
        print(
            "Smarty: While inventors like Humphry Davy and Joseph Swan built early versions, Thomas Edison and his team developed the first commercially practical, long-lasting incandescent light bulb in 1879!")
    elif clean_input in ["who invented penicillin", "who discovered penicillin"]:
        print(
            "Smarty: Scottish scientist Alexander Fleming discovered penicillin in 1928 when he noticed mold accidentally killing bacteria in a petri dish—revolutionizing modern medicine!")
    elif clean_input in ["who invented the airplane", "who created the first airplane"]:
        print(
            "Smarty: Brothers Orville and Wilbur Wright designed, built, and flew the first controlled, powered airplane in December 1903!")
    elif clean_input in ["who invented lego", "who created lego"]:
        print(
            "Smarty: Danish carpenter Ole Kirk Christiansen founded Lego in 1932, creating the iconic interlocking plastic bricks in 1958!")
    elif clean_input in ["who created harry potter", "who wrote harry potter"]:
        print(
            "Smarty: British author J.K. Rowling wrote the Harry Potter book series, publishing the first book in 1997!")
    elif clean_input in ["who created star wars", "who made star wars"]:
        print("Smarty: Filmmaker George Lucas created Star Wars, releasing the original movie in May 1977!")
    elif clean_input in ["who created mario", "who made super mario"]:
        print(
            "Smarty: Legendary Nintendo game designer Shigeru Miyamoto created Mario (originally called Jumpman in Donkey Kong in 1981)!")
    elif clean_input in ["who invented wi fi", "who created wifi"]:
        print(
            "Smarty: Wi-Fi grew out of radio-astronomy wireless technology pioneered in the 1990s by Australian engineer Dr. John O'Sullivan and his team at CSIRO, alongside IEEE 802.11 standards engineers!")
    elif clean_input in ["who created linux", "who invented linux"]:
        print(
            "Smarty: Finnish software engineer Linus Torvalds created the Linux kernel in 1991 while he was a university student in Helsinki!")
    elif clean_input in ["who created java", "who invented javascript"]:
        print(
            "Smarty: James Gosling created Java at Sun Microsystems in 1995 (at the University of Calgary alumni!), while Brendan Eich created JavaScript in just 10 days that same year!")
    # --- Biology & Chemistry (Specific Natural Questions) ---
    elif clean_input in ["how do cells make energy", "what does the mitochondria do", "powerhouse of the cell"]:
        print(
            "Smarty: Mitochondria are membrane-bound organelles inside your cells that convert nutrients into ATP (adenosine triphosphate)—the chemical energy currency that powers your body!")
    elif clean_input in ["how does water move through cells", "how does osmosis work", "explain osmosis"]:
        print(
            "Smarty: Osmosis is the movement of water molecules across a semipermeable membrane from an area of lower solute concentration to higher solute concentration to balance things out.")
    elif clean_input in ["how do body cells divide", "difference between mitosis and meiosis", "mitosis vs meiosis"]:
        print(
            "Smarty: Mitosis is cell division that creates two genetically identical body cells for growth and repair—while meiosis creates four unique reproductive cells (gametes) with half the chromosomes.")
    elif clean_input in ["how many elements are on the periodic table", "explain the periodic table"]:
        print(
            "Smarty: The periodic table organizes all 118 confirmed chemical elements by atomic number (number of protons), electron configuration, and recurring chemical properties!")
    elif clean_input in ["which element is the lightest", "which chemical element is number 1",
                         "tell me about hydrogen"]:
        print(
            "Smarty: Hydrogen (atomic number 1, symbol H) is the lightest and most abundant chemical element in the universe, making up roughly 75% of all normal matter!")
    elif clean_input in ["why is gold au on the periodic table", "chemical symbol for gold"]:
        print(
            "Smarty: Gold's chemical symbol is Au (atomic number 79), which comes from 'aurum'—the ancient Latin word for gold!")
    elif clean_input in ["how do atoms bond together", "covalent vs ionic bond",
                         "difference between covalent and ionic bonds"]:
        print(
            "Smarty: In a covalent bond, two atoms share pairs of electrons (like in water, H2O)—whereas in an ionic bond, one atom transfers electrons to another, creating opposite charges that attract (like table salt, NaCl)!")
    elif clean_input in ["how does the ph scale work", "what does ph measure", "acid vs base ph"]:
        print(
            "Smarty: The pH scale measures how acidic or basic (alkaline) a water-based solution is from 0 to 14—7 is neutral (pure water), below 7 is acidic (like lemon juice), and above 7 is basic (like baking soda)!")
    elif clean_input in ["why does dry ice turn straight into gas", "how is dry ice made",
                         "solid carbon dioxide sublimation"]:
        print(
            "Smarty: Dry ice is frozen solid carbon dioxide (CO2) at -78.5°C (-109.3°F)—instead of melting into a liquid, it sublimates straight from a solid into gas!")
    elif clean_input in ["how does your body digest food so fast", "what do enzymes do", "how do enzymes work"]:
        print(
            "Smarty: Enzymes are specialized proteins that act as biological catalysts—speeding up chemical reactions in your body (like digesting food) millions of times faster without being used up!")
    elif clean_input in ["why is human blood red", "how does oxygen travel in blood", "role of hemoglobin"]:
        print(
            "Smarty: Hemoglobin is an iron-rich protein inside red blood cells that binds to oxygen in your lungs and carries it throughout your body—the iron-oxygen bond gives blood its bright red color!")
    elif clean_input in ["which organ is the largest in the human body", "biggest organ in humans"]:
        print(
            "Smarty: Your skin is the largest organ in the human body, protecting your internal tissues from pathogens, UV light, and temperature changes!")
    elif clean_input in ["how do catalysts speed up reactions", "how does a chemical catalyst work"]:
        print(
            "Smarty: A catalyst speeds up a chemical reaction by lowering the activation energy needed—without getting permanently consumed in the reaction itself!")
    elif clean_input in ["how cold can temperature possibly get", "coldest possible temperature in physics",
                         "explain absolute zero"]:
        print(
            "Smarty: Absolute zero is 0 Kelvin (-273.15°C or -459.67°F)—the theoretical lowest possible temperature where atoms have minimum quantum thermal motion!")
    elif clean_input in ["how does gene editing work", "how does crispr work", "explain crispr cas9"]:
        print(
            "Smarty: CRISPR-Cas9 is a revolutionary gene-editing tool adapted from bacterial immune systems that lets scientists precisely cut and modify specific DNA sequences!")
    elif clean_input in ["why are plants green", "how do plants absorb sunlight", "role of chlorophyll"]:
        print(
            "Smarty: Chlorophyll is the green pigment inside plant chloroplasts that absorbs red and blue sunlight for photosynthesis while reflecting green light back to your eyes!")
    elif clean_input in ["why do noble gases not react", "why are noble gases unreactive", "list the noble gases"]:
        print(
            "Smarty: Noble gases (Helium, Neon, Argon, Krypton, Xenon, Radon, Oganesson) sit in Group 18 of the periodic table and have full outer electron shells, making them super stable and rarely reactive!")
    elif clean_input in ["what happens when matter meets antimatter", "explain antimatter", "matter vs antimatter"]:
        print(
            "Smarty: Antimatter consists of antiparticles with the opposite electrical charge of normal matter (like positrons instead of electrons)—when matter and antimatter collide, they annihilate into pure energy!")
    # --- More "What Is...?" Definitions ---
    elif clean_input in ["what is a gpu", "what is a graphics card"]:
        print(
            "Smarty: A GPU (Graphics Processing Unit) is a specialized processor built to render 3D video game graphics, edit video, and power heavy AI calculations!")
    elif clean_input in ["what is cloud computing", "what is the cloud"]:
        print(
            "Smarty: 'The cloud' just means storing files and running software on powerful remote servers over the internet instead of only on your own computer's hard drive.")
    elif clean_input in ["what is a vpn", "what does a vpn do"]:
        print(
            "Smarty: A VPN (Virtual Private Network) encrypts your internet traffic and routes it through a secure server, hiding your IP address and protecting your privacy on public Wi-Fi.")
    elif clean_input in ["what is open source", "what is open source software"]:
        print(
            "Smarty: Open-source software is code that anyone can inspect, modify, and share for free—like Python and Linux!")
    elif clean_input in ["what is a firewall", "what is a computer firewall"]:
        print(
            "Smarty: A firewall is a digital security guard that monitors incoming and outgoing network traffic and blocks suspicious connections from reaching your device.")
    elif clean_input in ["what is a nebula", "what is a nebula in space"]:
        print(
            "Smarty: A nebula is a giant cloud of gas and dust in space—often acting as a stellar nursery where brand-new stars are born!")
    elif clean_input in ["what is a supernova", "what happens in a supernova"]:
        print(
            "Smarty: A supernova is the massive explosion of a dying star at the end of its life, briefly shining brighter than an entire galaxy and scattering heavy elements into space.")
    elif clean_input in ["what is an aurora", "what are the northern lights", "what is aurora borealis"]:
        print(
            "Smarty: The Northern Lights (Aurora Borealis) happen when charged particles from the Sun collide with gases in Earth's upper atmosphere, creating glowing green, pink, and purple curtains in the night sky!")
    elif clean_input in ["what is an earthquake", "what causes an earthquake"]:
        print(
            "Smarty: An earthquake is the sudden shaking of Earth's surface caused when huge tectonic plates beneath the crust slip past each other and release built-up energy.")
    elif clean_input in ["what is the ozone layer", "what does the ozone layer do"]:
        print(
            "Smarty: The ozone layer is a protective shield of ozone gas high in Earth's stratosphere that absorbs most of the Sun's harmful ultraviolet (UV) radiation.")
    elif clean_input in ["what is compound interest", "how does compound interest work"]:
        print(
            "Smarty: Compound interest is when you earn interest not only on your original savings, but also on the interest you've already earned—making your money snowball faster over time!")
    elif clean_input in ["what is a stock", "what is the stock market"]:
        print(
            "Smarty: Buying a stock means owning a tiny slice (share) of a real company—if the company grows and becomes more valuable, your share usually goes up in value too.")
    elif clean_input in ["what is a palindrome", "give me an example of a palindrome"]:
        print(
            "Smarty: A palindrome is a word, phrase, or number that reads the exact same forward and backward—like 'racecar', 'kayak', or '12321'!")
    elif clean_input in ["what is deja vu", "why do we get deja vu"]:
        print(
            "Smarty: Déjà vu is that eerie feeling that you've already experienced a brand-new moment before—scientists think it's a brief memory-processing hiccup in the brain.")
    elif clean_input in ["what is placebo effect", "what is a placebo"]:
        print(
            "Smarty: The placebo effect happens when someone feels real symptom relief from a fake treatment (like a sugar pill) simply because their brain genuinely expects it to work!")
    # --- More "What Year Was This Created?" Timelines ---
    elif clean_input in ["what year was youtube created", "when was youtube launched"]:
        print(
            "Smarty: YouTube was created in February 2005, and its very first video ('Me at the zoo') was uploaded on April 23, 2005!")
    elif clean_input in ["what year was instagram created", "when was instagram launched"]:
        print("Smarty: Instagram was created and launched on October 6, 2010, by Kevin Systrom and Mike Krieger!")
    elif clean_input in ["what year was tiktok created", "when was tiktok launched"]:
        print(
            "Smarty: ByteDance launched Douyin in China in 2016 and rolled out TikTok internationally in 2017 (merging with Musical.ly in 2018)!")
    elif clean_input in ["what year was discord created", "when was discord launched"]:
        print(
            "Smarty: Discord was created by Jason Citron and Stanislav Vishnevskiy and officially launched in May 2015!")
    elif clean_input in ["what year was minecraft created", "when did minecraft come out"]:
        print(
            "Smarty: Markus 'Notch' Persson created and released the first public alpha of Minecraft in May 2009, with version 1.0 releasing in November 2011!")
    elif clean_input in ["what year was roblox created", "when did roblox come out"]:
        print(
            "Smarty: Roblox was created in 2004 (originally as DynaBlocks) and officially launched to the public on September 1, 2006!")
    elif clean_input in ["what year was playstation created", "when did the first playstation come out"]:
        print(
            "Smarty: Sony launched the original PlayStation in Japan in December 1994, and in North America in September 1995!")
    elif clean_input in ["what year was xbox created", "when did the first xbox come out"]:
        print("Smarty: Microsoft launched the original Xbox console in November 2001 alongside Halo: Combat Evolved!")
    elif clean_input in ["what year was wi fi created", "when was wifi invented"]:
        print(
            "Smarty: Wi-Fi was officially introduced to consumers in 1997 when the first IEEE 802.11 wireless standard was released!")
    elif clean_input in ["what year was bluetooth created", "when was bluetooth invented"]:
        print(
            "Smarty: Ericsson engineers began developing Bluetooth in 1994, and the first consumer Bluetooth devices hit the market in 1999!")
    elif clean_input in ["what year was gps created", "when was gps invented"]:
        print(
            "Smarty: The U.S. Department of Defense began launching GPS satellites in 1978, and the full 24-satellite constellation became operational in 1993!")
    elif clean_input in ["what year was the eiffel tower built", "when was the eiffel tower completed"]:
        print(
            "Smarty: Construction on the Eiffel Tower in Paris started in 1887 and finished in March 1889 for the World's Fair!")
    elif clean_input in ["what year was the statue of liberty built", "when was the statue of liberty dedicated"]:
        print(
            "Smarty: France gifted the Statue of Liberty to the United States, and it was officially dedicated in New York Harbor on October 28, 1886!")
    elif clean_input in ["what year was the cn tower built", "when was the cn tower completed"]:
        print(
            "Smarty: Construction on Toronto's CN Tower began in 1973 and was completed in 1976—standing as the world's tallest freestanding structure for over 30 years!")
    elif clean_input in ["what year was dna discovered", "when was dna structure discovered"]:
        print(
            "Smarty: Friedrich Miescher first isolated DNA in 1869, and James Watson, Francis Crick, Rosalind Franklin, and Maurice Wilkins unlocked its double-helix structure in 1953!")
    elif clean_input in ["what year was electricity discovered", "when did benjamin franklin fly his kite"]:
        print(
            "Smarty: Ancient Greeks noticed static electricity around 600 BC, Benjamin Franklin conducted his famous lightning kite experiment in 1752, and Michael Faraday discovered electromagnetic induction in 1831!")
    elif clean_input in ["what year was the telephone invented", "when was the first phone call made"]:
        print(
            "Smarty: Alexander Graham Bell patented the telephone and made the first successful voice call ('Mr. Watson, come here') in March 1876!")
    elif clean_input in ["what year was the camera invented", "when was photography invented"]:
        print(
            "Smarty: Joseph Nicéphore Niépce captured the earliest surviving camera photograph around 1826, and Louis Daguerre introduced practical daguerreotype photography in 1839!")
    elif clean_input in ["what year was banff national park created", "when was banff founded",
                         "oldest national park in canada"]:
        print(
            "Smarty: Banff National Park was created in 1885—making it Canada's very first national park and one of the oldest in the world!")
    elif clean_input in ["what year was google created", "when was google launched"]:
        print("Smarty: Larry Page and Sergey Brin officially incorporated Google on September 4, 1998!")
    elif clean_input in ["what year was netflix created", "when was netflix founded"]:
        print(
            "Smarty: Reed Hastings and Marc Randolph founded Netflix in 1997—starting out as a DVD-by-mail rental service before launching streaming in 2007!")
    elif clean_input in ["what year was spotify created", "when was spotify launched"]:
        print(
            "Smarty: Daniel Ek and Martin Lorentzon founded Spotify in 2006 in Sweden and officially launched the music streaming app in October 2008!")
    elif clean_input in ["what year was the pyramids built", "when were the pyramids of giza built"]:
        print("Smarty: The Great Pyramid of Giza was built around 2560 BC—making it over 4,580 years old today!")
    # --- Obscure & Specific Facts: Mega Pack (Part 1 of 2) ---
    elif clean_input in ["why is there a town in alberta with a ufo landing pad", "st paul alberta ufo landing pad"]:
        print(
            "Smarty: In 1967, the town of St. Paul, Alberta built the world's very first official UFO Landing Pad for Canada's Centennial—complete with a map of Canada made from stones from every province and a time capsule to be opened in 2067!")
    elif clean_input in ["why does calgary have a white cowboy hat tradition", "calgary white hat ceremony origin"]:
        print(
            "Smarty: Calgary's iconic White Hat tradition started in 1946 when Morris Shumiatcher of Smithbilt Hats designed the white Stetson and Calgary Stampede fans wore them to Toronto for the 1948 Grey Cup—turning it into the city's official symbol of hospitality!")
    elif clean_input in ["how did potato chips get invented", "george crum potato chips story"]:
        print(
            "Smarty: In 1853 in Saratoga Springs, New York, chef George Crum got annoyed when a picky customer kept sending back thick fried potatoes—so he sliced them paper-thin, fried them crisp, and overloaded them with salt out of spite, accidentally inventing potato chips!")
    elif clean_input in ["why did coca cola originally contain cocaine", "original coca cola recipe 1886"]:
        print(
            "Smarty: When pharmacist John Pemberton invented Coca-Cola in 1886 as a brain tonic, it contained extracts from coca leaves (trace cocaine) and caffeine-rich kola nuts—cocaine was completely removed from the formula by 1903!")
    elif clean_input in ["how did post it notes get invented", "accidental invention of sticky notes"]:
        print(
            "Smarty: In 1968, 3M chemist Spencer Silver accidentally invented a 'low-tack' adhesive that stuck lightly without leaving residue—and in 1974, colleague Art Fry realized it was perfect for keeping bookmarks from falling out of his church hymnal!")
    elif clean_input in ["why did a sea otter hold hands while sleeping", "why do sea otters hold hands"]:
        print(
            "Smarty: Sea otters wrap themselves in kelp and hold paws while floating on their backs to sleep so ocean currents don't drift them apart from their group!")
    elif clean_input in ["why is the sky on mars blue at sunset", "mars sunset color fact"]:
        print(
            "Smarty: While Earth has blue daytime skies and red sunsets, Mars is the exact opposite—dust in the Martian atmosphere scatters red light during the day and lets cool blue light shine around the Sun at sunset!")
    elif clean_input in ["how did play doh start out as wallpaper cleaner", "play doh original purpose"]:
        print(
            "Smarty: Play-Doh was originally invented in the 1930s as a non-toxic putty for scrubbing coal soot off wallpaper—when homes switched to natural gas heating, the company rebranded it in 1956 as a children's modeling toy!")
    elif clean_input in ["why do wombats have reinforced butts", "how do wombats defend themselves"]:
        print(
            "Smarty: Besides pooping cubes, wombats have thick cartilage plates in their rear ends—when chased into a burrow by a predator, they plug the tunnel with their tough backside so nothing can bite or pull them out!")
    elif clean_input in ["what happened when the tower of pisa was built", "why does the leaning tower of pisa lean"]:
        print(
            "Smarty: Construction on the Leaning Tower of Pisa started in 1173 on soft marshy clay soil—it began tilting just five years later on the third floor, and because wars paused construction for nearly a century, the soil settled enough to stop it from toppling completely!")
    elif clean_input in ["how did a dog become mayor of a town", "duke the dog mayor cormorant"]:
        print(
            "Smarty: In 2014, a Great Pyrenees dog named Duke was elected honorary mayor of Cormorant, Minnesota by landslide write-in votes—and won re-election three times before retiring!")
    elif clean_input in ["why did a man sell the eiffel tower twice", "victor lustig sold eiffel tower"]:
        print(
            "Smarty: In 1925, con artist Victor Lustig posed as a French government official and convinced a scrap metal dealer that Paris couldn't afford to maintain the Eiffel Tower—selling it for scrap cash, and then trying the exact same scam a second time!")
    elif clean_input in ["what is the deadliest animal to humans on earth", "which animal kills the most humans"]:
        print(
            "Smarty: Despite fears of sharks or snakes, the tiny mosquito is by far the deadliest animal to humans—transmitting diseases like malaria and dengue that cause hundreds of thousands of deaths every year.")
    elif clean_input in ["why did ancient romans use crushed mouse brains as toothpaste",
                         "weird ancient roman toothpaste"]:
        print(
            "Smarty: Ancient Romans used abrasive mixtures like crushed oyster shells, charcoal, and even powdered mouse brains to scrub their teeth—and some wealthy Romans even imported human urine because its ammonia acted as a whitening agent!")
    elif clean_input in ["how did a pigeon win a war medal", "cher ami world war 1 pigeon"]:
        print(
            "Smarty: During WWI in 1918, a homing pigeon named Cher Ami flew 40 km in 25 minutes despite being shot through the chest and losing a leg, delivering the message that saved 194 trapped soldiers of the 'Lost Battalion'!")
    # --- Obscure & Specific Facts: Mega Pack (Part 2 of 2) ---
    elif clean_input in ["why did a man survive falling out of a plane without a parachute",
                         "vesna vulovic plane fall survival"]:
        print(
            "Smarty: In 1972, Serbian flight attendant Vesna Vulović survived a fall of 10,160 meters (33,333 feet) without a parachute after her plane broke apart mid-air—trapped inside a fuselage section that landed in snowy trees!")
    elif clean_input in ["how did bubble wrap start out as wallpaper", "bubble wrap original invention"]:
        print(
            "Smarty: In 1957, engineers Alfred Fielding and Marc Chavannes sealed two shower curtains together to create textured 3D plastic wallpaper—when that flopped, they tried marketing it as greenhouse insulation before IBM used it to protect computers in 1960!")
    elif clean_input in ["why is there a place in canada where gravity is slightly weaker",
                         "hudson bay gravity anomaly"]:
        print(
            "Smarty: Around Hudson Bay in Canada, Earth's gravity is slightly weaker than average—caused both by convection currents in Earth's mantle and the crust still slowly rebounding from the massive weight of Ice Age glaciers that melted 10,000 years ago!")
    elif clean_input in ["why did a king in france think he was made of glass", "king charles vi glass delusion"]:
        print(
            "Smarty: King Charles VI of France suffered from 'glass delusion' in the late 1300s—he was convinced his body was made of fragile glass and had iron rods sewn into his clothes so he wouldn't shatter if someone bumped into him!")
    elif clean_input in ["how do tardigrades survive in outer space", "water bears space survival"]:
        print(
            "Smarty: Microscopic tardigrades ('water bears') can enter a dehydrated state called cryptobiosis—surviving boiling temperatures, near-absolute-zero cold, crushing deep-ocean pressure, and even the vacuum and radiation of open space!")
    elif clean_input in ["why did the united states once plan to nuke the moon", "project a119 nuke the moon"]:
        print(
            "Smarty: During the 1958 Space Race, the U.S. Air Force secretly studied 'Project A119'—a plan to detonate a nuclear bomb on the Moon so the flash would be visible from Earth to boost American morale after Sputnik, before scrapping it over fallout and PR fears!")
    elif clean_input in ["what is the heaviest single object ever moved by humans", "troll a gas platform record"]:
        print(
            "Smarty: Norway's Troll A offshore natural gas platform—standing 472 meters tall and weighing around 1.2 million tons—is the heaviest object ever moved by humans across Earth's surface when tugboats towed it into the North Sea in 1995!")
    elif clean_input in ["why do sloths only poop once a week", "sloth bathroom fact"]:
        print(
            "Smarty: Sloths have such a slow metabolism that digesting a single leaf can take up to a month—they climb down from the trees only once a week to poop on the ground, losing up to one-third of their body weight in a single bathroom trip!")
    elif clean_input in ["how did a cat fly to space and survive", "felicette first cat in space"]:
        print(
            "Smarty: In October 1963, a Parisian stray cat named Félicette became the first and only cat ever launched into space—reaching 157 km altitude aboard a French sounding rocket and parachuting safely back to Earth!")
    elif clean_input in ["why is oxford street in london named after oxford", "oldest subway system in the world"]:
        print(
            "Smarty: The London Underground ('The Tube') opened in January 1863 using steam locomotives underground—making it the world's oldest subterranean railway, running a full four years before Canada even became a country!")
    elif clean_input in ["why do sharks not have bones", "what are shark skeletons made of"]:
        print(
            "Smarty: Sharks don't have a single bone in their bodies—their entire skeleton is made of lightweight, flexible cartilage (the same tissue in your nose and ears), which helps them stay buoyant and turn fast!")
    elif clean_input in ["what happens if you cry in outer space", "how do tears work in zero gravity"]:
        print(
            "Smarty: Without gravity to pull tears down your cheeks, crying in space causes tears to clump into a growing, wobbly bubble of water stuck right over your eyeballs until you wipe it away with a towel!")
    elif clean_input in ["why did ancient egyptians shave off their eyebrows", "ancient egyptian cat mourning"]:
        print(
            "Smarty: In ancient Egypt, cats were considered sacred—when a family's pet cat died, every member of the household shaved off their eyebrows as a sign of deep mourning until they grew back!")
    elif clean_input in ["what is the longest traffic jam in history", "china national highway 110 traffic jam"]:
        print(
            "Smarty: In August 2010, road construction and broken-down coal trucks triggered a 100-kilometer (62-mile) gridlock on China National Highway 110 that lasted for 12 full days—some drivers moved less than 1 kilometer per day!")
    elif clean_input in ["why did a man eat an entire airplane", "michel lotito ate an airplane"]:
        print(
            "Smarty: French entertainer Michel Lotito had a rare condition and an unusually thick stomach lining that allowed him to eat metal and glass—between 1978 and 1980, he literally dismantled and ate an entire Cessna 150 airplane piece by piece!")
    # --- Brand-New Knowledge Pack: Psychology, Weather, Music, Food Science & Sports ---

    # --- Human Psychology & Brain Hacks ---
    elif clean_input in ["what is the dunning kruger effect", "why do beginners think they know everything"]:
        print(
            "Smarty: The Dunning-Kruger effect is a cognitive bias where people with low skill in a topic overestimate their ability because they don't yet know enough to spot their own mistakes—while experts often underestimate themselves!")
    elif clean_input in ["what is the zeigarnik effect", "why do unfinished tasks stick in your head"]:
        print(
            "Smarty: The Zeigarnik effect is your brain's tendency to remember unfinished or interrupted tasks way better than completed ones—which is why cliffhangers work and why writing a quick to-do list clears mental clutter!")
    elif clean_input in ["what is imposter syndrome", "why do successful people feel like frauds"]:
        print(
            "Smarty: Imposter syndrome is the persistent feeling that your achievements are just luck and that you're not actually as capable as others think—even when you have clear proof of your skills.")
    elif clean_input in ["what is confirmation bias", "why do people only look for proof they are right"]:
        print(
            "Smarty: Confirmation bias is the habit of automatically noticing, favoring, and remembering information that backs up what you already believe while ignoring evidence that challenges it.")
    elif clean_input in ["what is the spotlight effect", "do people notice my mistakes as much as i think"]:
        print(
            "Smarty: The spotlight effect is our tendency to overestimate how much other people notice our awkward moments or appearance—in reality, almost everyone is too busy worrying about themselves!")
    elif clean_input in ["what is the baader meinhof phenomenon",
                         "why do i see something everywhere right after learning about it"]:
        print(
            "Smarty: That's the Baader-Meinhof phenomenon (frequency illusion)—once your brain notices a new word, car model, or concept, your selective attention flags it every single time it pops up!")

    # --- Weather & Extreme Atmospheric Science ---
    elif clean_input in ["what is ball lightning", "can lightning form a floating ball"]:
        print(
            "Smarty: Ball lightning is a rare, unexplained atmospheric phenomenon where a glowing, basketball-sized sphere of electricity floats through the air during thunderstorms for several seconds before vanishing or popping!")
    elif clean_input in ["what causes thunder", "why does thunder boom after lightning"]:
        print(
            "Smarty: A lightning bolt superheats the air around it to roughly 30,000°C (five times hotter than the Sun's surface) in a split second—making the air violently expand and create a shockwave we hear as thunder!")
    elif clean_input in ["what is a chinook wind", "why does calgary warm up so fast in winter"]:
        print(
            "Smarty: A Chinook wind is a warm, dry wind that rushes down the eastern slopes of the Rocky Mountains in Alberta—capable of jumping winter temperatures by 20°C or more in just a few hours!")
    elif clean_input in ["what is virga rain", "rain that evaporates before hitting the ground"]:
        print(
            "Smarty: Virga is precipitation that falls from a cloud but evaporates completely into dry air before ever reaching the ground—looking like wispy curtains hanging beneath clouds!")
    elif clean_input in ["how heavy is a cloud", "how much does a cumulus cloud weigh"]:
        print(
            "Smarty: Even though clouds float effortlessly, an average fluffy cumulus cloud holds so many tiny water droplets that it weighs around 500,000 kilograms (1.1 million pounds)—about as much as 100 elephants!")
    elif clean_input in ["what is petrichor", "why does rain smell so good"]:
        print(
            "Smarty: That fresh earthy smell right before or after rain is called 'petrichor'—caused when raindrops hit dry soil and release plant oils alongside a molecule called geosmin made by soil bacteria!")

    # --- Music Theory & Sound Physics ---
    elif clean_input in ["what is perfect pitch", "what is absolute pitch in music"]:
        print(
            "Smarty: Perfect pitch (absolute pitch) is the rare ability to identify or sing any musical note (like F# or B-flat) completely out of thin air without hearing a reference note first!")
    elif clean_input in ["why do minor chords sound sad", "major vs minor chords"]:
        print(
            "Smarty: Major chords use wider, simple frequency ratios that sound bright and stable to our ears, while minor chords lower the middle note by one semitone—creating subtle frequency tension our brains interpret as moody or sad!")
    elif clean_input in ["what is the doppler effect", "why does a siren change pitch as it passes"]:
        print(
            "Smarty: The Doppler effect happens when a moving sound source squishes sound waves closer together as it approaches you (higher pitch) and stretches them apart as it speeds away (lower pitch)!")
    elif clean_input in ["how fast does sound travel", "what is the speed of sound"]:
        print(
            "Smarty: Through dry air at 20°C, sound travels at about 343 meters per second (1,235 km/h or 767 mph)—nearly 900,000 times slower than light!")

    # --- Food Science & Kitchen Chemistry ---
    elif clean_input in ["why does bread turn brown when toasted", "what is the maillard reaction"]:
        print(
            "Smarty: The Maillard reaction is a chemical reaction between amino acids and sugars at high heat (above 140°C/285°F) that browns toasted bread, seared steak, and roasted coffee while creating hundreds of rich flavor compounds!")
    elif clean_input in ["why do chili peppers taste hot", "what is capsaicin"]:
        print(
            "Smarty: Chili peppers contain a molecule called capsaicin that tricks pain receptors on your tongue (TRPV1) into thinking your mouth is literally burning—triggering sweat and endorphins even though there's zero actual heat!")
    elif clean_input in ["why does pineapple make your tongue tingle", "does pineapple eat you back"]:
        print(
            "Smarty: Fresh pineapple contains bromelain, a mixture of protein-digesting enzymes that temporarily breaks down proteins on the surface of your tongue—meaning pineapple literally tenderizes your mouth while you eat it!")
    elif clean_input in ["why does caffeine keep you awake", "how does caffeine work in the brain"]:
        print(
            "Smarty: Caffeine has a molecular shape almost identical to adenosine (the brain chemical that makes you feel sleepy)—so it plugs into your brain's adenosine receptors and blocks drowsiness signals from getting through!")

    # --- Sports Rules & Mechanics ---
    elif clean_input in ["what is offside in hockey", "explain hockey offside rule"]:
        print(
            "Smarty: In ice hockey, a play is offside if any attacking player completely crosses the opponent's blue line into the attacking zone before the puck does!")
    elif clean_input in ["what is icing in hockey", "explain hockey icing rule"]:
        print(
            "Smarty: Icing happens when a player shoots the puck from behind their own center red line all the way past the opponent's goal line without anyone touching it—stopping play for a face-off back in their own defensive zone.")
    elif clean_input in ["what is a hat trick in sports", "where did the term hat trick come from"]:
        print(
            "Smarty: A hat trick is scoring three goals in a single game (popular in hockey and soccer)—originally coined in 1858 cricket when a bowler took three wickets in three balls and fans bought him a new hat!")
    elif clean_input in ["how does a curveball curve in baseball", "what is the magnus effect"]:
        print(
            "Smarty: A curveball bends in mid-air because of the Magnus effect—rapidly spinning the ball creates higher air pressure on one side and lower pressure on the other, pushing the ball sideways!")
    # --- Mechanics, Engineering & "What If?" Scenarios (20 Specific Q&As) ---
    elif clean_input in ["what is torque in mechanics", "what is torque", "horsepower vs torque"]:
        print(
            "Smarty: Torque is rotational twisting force (measured in Newton-meters or pound-feet) that gets a heavy vehicle moving from a stop—while horsepower measures how fast that work is done at high speeds!")
    elif clean_input in ["what is friction in physics", "what is friction", "why do tires need friction"]:
        print(
            "Smarty: Friction is the resistance force created when two surfaces rub against each other—without friction between tires and asphalt, cars would just spin their wheels in place without moving forward!")
    elif clean_input in ["what is a flywheel", "how does a flywheel work"]:
        print(
            "Smarty: A flywheel is a heavy spinning wheel attached to a rotating shaft that stores rotational kinetic energy—smoothing out jerky engine pulses and keeping machinery running steadily!")
    elif clean_input in ["what is hydraulics", "how do hydraulic systems work"]:
        print(
            "Smarty: Hydraulics use incompressible liquid (usually oil) inside sealed pipes to multiply force—allowing a tiny push on a brake pedal or excavator lever to lift tons of steel!")
    elif clean_input in ["what is a transmission in a car", "how do gears work in a car"]:
        print(
            "Smarty: A car's transmission uses interlocking gears of different sizes to trade speed for torque—using low gears for strong climbing/starting power and high gears for efficient highway cruising!")
    elif clean_input in ["what is aerodynamics", "what is downforce on a race car"]:
        print(
            "Smarty: Aerodynamics studies how air flows around moving objects—Formula 1 cars use upside-down airplane wings to create 'downforce,' pushing the car onto the track so it can corner at insane speeds without sliding!")
    elif clean_input in ["what is the bernoulli principle", "how do airplane wings create lift"]:
        print(
            "Smarty: Airplane wings are curved so air moves faster over the top than underneath—creating lower pressure on top (Bernoulli's principle) while deflecting air downward (Newton's third law) to lift the plane into the sky!")
    elif clean_input in ["what is inertia", "what is newtons first law"]:
        print(
            "Smarty: Inertia is an object's resistance to changing its motion—an object at rest stays at rest, and a moving object keeps moving in a straight line at constant speed unless an outside force acts on it!")
    elif clean_input in ["what is tensile strength", "what is compression vs tension"]:
        print(
            "Smarty: Tension is a pulling force that stretches materials (like suspension bridge cables), compression is a squeezing force (like concrete pillars), and tensile strength measures how much pull a material can take before snapping!")
    elif clean_input in ["what is a turbocharger", "how does a turbo work in an engine"]:
        print(
            "Smarty: A turbocharger uses hot exhaust gases leaving the engine to spin a turbine that forces extra compressed air into the cylinders—burning more fuel and boosting power from a smaller engine!")
    elif clean_input in ["what if earth suddenly stopped spinning", "what would happen if the earth stopped rotating"]:
        print(
            "Smarty: If Earth suddenly stopped spinning at the equator (where it moves at ~1,670 km/h), inertia would fling everything not anchored to bedrock—oceans, buildings, and atmosphere—eastward at supersonic speeds!")
    elif clean_input in ["what if the sun suddenly disappeared", "what would happen if the sun vanished"]:
        print(
            "Smarty: Because gravity travels at the speed of light, Earth would keep orbiting normally and stay lit for about 8 minutes and 20 seconds—then plunge into darkness and shoot off in a straight line into deep space!")
    elif clean_input in ["what if you fell into a black hole", "what is spaghettification"]:
        print(
            "Smarty: If you fell feet-first into a stellar-mass black hole, gravity would pull millions of times harder on your feet than your head—stretching you out like a long thin noodle in a process physicists literally call 'spaghettification'!")
    elif clean_input in ["what if all the ice on earth melted", "what would happen if all glaciers melted"]:
        print(
            "Smarty: If every glacier and ice sheet on Earth melted, global sea levels would rise by roughly 65 to 70 meters (over 215 feet)—submerging coastal cities like New York, London, Tokyo, and Vancouver!")
    elif clean_input in ["what if there was no friction on earth", "what would happen without friction"]:
        print(
            "Smarty: Without friction, nobody could walk, cars couldn't brake or turn, knots would instantly untie, nails and screws would slide right out of walls, and everything would slide toward the lowest point on Earth!")
    elif clean_input in ["what if you dug a tunnel straight through the earth",
                         "what happens if you jump through a hole in the earth"]:
        print(
            "Smarty: Ignoring heat and air resistance, gravity would accelerate you toward Earth's core at up to 28,000 km/h, then slow you down symmetrically on the other side—popping you out at the opposite side of the planet in about 42 minutes!")
    elif clean_input in ["what if the moon disappeared", "what would happen without the moon"]:
        print(
            "Smarty: Without the Moon's gravity, ocean tides would shrink by about 75%, nocturnal animals would lose their navigation light, and Earth's axial tilt would wobble wildly over millions of years—causing extreme climate swings!")
    elif clean_input in ["what if you fired a gun in space", "can a gun shoot in outer space"]:
        print(
            "Smarty: Yes! Modern gunpowder carries its own chemical oxidizer so it doesn't need atmospheric oxygen—and by Newton's third law, firing a bullet forward in zero gravity would push the astronaut backward at a steady speed forever!")
    elif clean_input in ["what if all humans disappeared from earth", "what would happen if humans vanished"]:
        print(
            "Smarty: Within days, subways would flood and power grids would shut down; within decades, forests would reclaim cities; and within a few thousand years, almost all human structures would crumble except massive stone monuments like Mount Rushmore and the Pyramids!")
    elif clean_input in ["what if you dropped a penny from the empire state building",
                         "can a penny from a skyscraper kill someone"]:
        print(
            "Smarty: Myth busted! Because a penny is flat and light, air drag limits its terminal velocity to around 50 to 80 km/h (30–50 mph)—it would sting if it hit you, not pierce concrete or kill someone!")
    # --- More Atoms, Molecules & Subatomic Physics (20 Specific Q&As) ---
    elif clean_input in ["what created gold and platinum", "where does gold come from in space"]:
        print(
            "Smarty: Elements heavier than iron—like gold, platinum, and uranium—are forged during violent collisions between ultra-dense neutron stars (kilonovae) and massive supernova explosions, scattering precious metals across space!")
    elif clean_input in ["what is nuclear fusion", "how does the sun make energy"]:
        print(
            "Smarty: Nuclear fusion slams light atomic nuclei (like hydrogen) together under extreme heat and pressure to form heavier helium nuclei—releasing massive amounts of energy that power our Sun and stars!")
    elif clean_input in ["what is nuclear fission", "how do nuclear power plants work"]:
        print(
            "Smarty: Nuclear fission splits heavy, unstable atomic nuclei (like Uranium-235) into smaller atoms when struck by a neutron—releasing heat used to boil water, spin turbines, and generate electricity!")
    elif clean_input in ["what is an isotope", "carbon 12 vs carbon 14"]:
        print(
            "Smarty: Isotopes are versions of the exact same chemical element that have the same number of protons but different numbers of neutrons—like Carbon-12 (stable) and Carbon-14 (radioactive, used for carbon dating ancient artifacts)!")
    elif clean_input in ["what is an ion", "cation vs anion"]:
        print(
            "Smarty: An ion is an atom or molecule that gained or lost electrons, giving it a net electrical charge—positively charged ions are called cations, and negatively charged ions are called anions!")
    elif clean_input in ["what is plasma state of matter", "what is the fourth state of matter"]:
        print(
            "Smarty: Plasma is the fourth state of matter—a superheated gas where electrons are stripped away from atomic nuclei, forming an electrically charged soup that makes up lightning, neon signs, and over 99% of the visible universe!")
    elif clean_input in ["what is bose einstein condensate", "fifth state of matter"]:
        print(
            "Smarty: Bose-Einstein condensate (BEC) is a fifth state of matter created when atoms are cooled to within billionths of a degree above absolute zero—causing separate atoms to overlap and behave like one single 'super-atom'!")
    elif clean_input in ["what is the higgs boson", "what is the god particle"]:
        print(
            "Smarty: Discovered at CERN's Large Hadron Collider in 2012, the Higgs boson is an elementary particle linked to the Higgs field—an invisible energy field across space that gives fundamental particles their mass!")
    elif clean_input in ["what is a neutrino", "ghost particle physics"]:
        print(
            "Smarty: Neutrinos are nearly massless, neutral subatomic particles produced in the Sun and supernovae—trillions of them pass straight through your body every single second without hitting a single atom!")
    elif clean_input in ["what is a photon", "does light have mass"]:
        print(
            "Smarty: A photon is an elementary particle of light and electromagnetic radiation—it has zero rest mass, always travels at the speed of light in a vacuum, and carries both energy and momentum!")
    elif clean_input in ["what is a polymer", "what are plastics made of"]:
        print(
            "Smarty: A polymer is a giant chain-like molecule built from thousands of repeating smaller molecular units (monomers) linked together—including natural polymers like DNA and cellulose, as well as synthetic plastics and nylon!")
    elif clean_input in ["what is graphene", "strongest material one atom thick"]:
        print(
            "Smarty: Graphene is a single, one-atom-thick sheet of carbon atoms arranged in a honeycomb lattice—it's roughly 200 times stronger than steel by weight and conducts electricity and heat better than copper!")
    elif clean_input in ["what is the difference between diamond and graphite",
                         "why are diamonds and pencil lead both carbon"]:
        print(
            "Smarty: Both diamond and graphite are made of 100% pure carbon atoms! In graphite, carbon atoms form flat sheets that slide easily (making pencil lead soft), while in diamond, every carbon atom is locked in a rigid 3D pyramid lattice!")
    elif clean_input in ["why does water expand when it freezes", "why does ice float on water"]:
        print(
            "Smarty: Unlike almost every other liquid, water molecules form open hexagonal crystal cages held by hydrogen bonds when they freeze—making solid ice about 9% less dense than liquid water so it floats!")
    elif clean_input in ["what is radioactivity", "why do radioactive atoms decay"]:
        print(
            "Smarty: Radioactivity happens when an unstable atomic nucleus has too many protons or neutrons and spontaneously sheds energy and particles (alpha, beta, or gamma radiation) to transform into a more stable element!")
    elif clean_input in ["what is half life in chemistry", "how does carbon dating work"]:
        print(
            "Smarty: Half-life is the exact time it takes for half of the radioactive atoms in a sample to decay—scientists measure the remaining Carbon-14 (half-life: 5,730 years) to calculate the age of ancient bones and wood!")
    elif clean_input in ["what is covalent network solid", "why is quartz so hard"]:
        print(
            "Smarty: Quartz (silicon dioxide) is a covalent network solid where billions of silicon and oxygen atoms are linked together in one continuous 3D web of strong chemical bonds—making it super hard and high-melting!")
    elif clean_input in ["what is electrolysis of water", "how to split water into hydrogen and oxygen"]:
        print(
            "Smarty: Electrolysis passes an electric current through water to split H2O molecules apart into pure hydrogen gas (H2) and oxygen gas (O2)!")
    elif clean_input in ["what is a buckyball molecule", "what is buckminsterfullerene"]:
        print(
            "Smarty: Buckminsterfullerene (C60), nicknamed a 'buckyball,' is a hollow spherical molecule made of 60 carbon atoms arranged in pentagons and hexagons—shaped identically to a classic soccer ball!")
    elif clean_input in ["who discovered the neutron", "when was the neutron discovered"]:
        print(
            "Smarty: British physicist James Chadwick discovered the neutron in 1932—solving the mystery of why atomic nuclei weighed roughly twice as much as their protons alone!")
    # --- Mega-Knowledge Part 1 of 5: Video Game Lore, Mechanics & Easter Eggs ---
    elif clean_input in ["why does mario wear a hat and mustache", "mario design origin"]:
        print("Smarty: Shigeru Miyamoto gave Mario a hat because hair was too hard to animate in 8-bit pixels, and a mustache because a mouth wouldn't show up clearly on a tiny 16x16 sprite!")
    elif clean_input in ["how were minecraft creepers created", "creeper accidental origin"]:
        print("Smarty: Creepers were a total coding accident! In 2009, Notch mixed up the height and length numbers when modeling a pig—creating a tall, awkward green creature that he decided to turn into an exploding monster!")
    elif clean_input in ["what is the konami code", "up up down down left right left right b a"]:
        print("Smarty: The Konami Code (Up, Up, Down, Down, Left, Right, Left, Right, B, A) was invented in 1986 by Kazuhisa Hashimoto while testing Gradius on the NES because the game was too hard for him to beat during testing!")
    elif clean_input in ["why do pac man ghosts have different colors", "how does pac man ghost ai work"]:
        print("Smarty: Each Pac-Man ghost actually has a completely different AI personality—Blinky (red) chases you directly, Pinky (pink) tries to ambush four tiles ahead of you, Inky uses a vector combo of Blinky and Pac-Man, and Clyde runs away whenever he gets too close!")
    elif clean_input in ["what is ray tracing in video games", "how does ray tracing work"]:
        print("Smarty: Ray tracing simulates how real rays of light bounce, reflect, and refract off water, glass, and metal in real time—making game lighting and shadows look photorealistic!")
    elif clean_input in ["what is fps in gaming", "difference between 60fps and 144fps"]:
        print("Smarty: FPS (Frames Per Second) is how many still images your GPU draws every second—higher FPS like 144 or 240 makes fast camera turns feel way smoother and reduces input lag!")
    elif clean_input in ["what is ping in online games", "what causes lag in video games"]:
        print("Smarty: Ping measures how many milliseconds it takes a data packet to travel from your computer to the game server and back—under 30ms feels super snappy, while over 150ms causes noticeable rubber-banding!")
    elif clean_input in ["why was grand theft auto originally called race n chase", "gta original police glitch"]:
        print("Smarty: GTA started out as a top-down cops-and-robbers game called 'Race'n'Chase'—playtesters found the game boring until a bug made the police cars hyper-aggressive and try to ram players off the road, which testers loved so much they built the whole game around it!")
    elif clean_input in ["what is an npc in gaming", "what does npc stand for"]:
        print("Smarty: NPC stands for Non-Player Character—any character in a game controlled by the computer's scripts or AI rather than a human player!")
    elif clean_input in ["what is procedural generation in games", "how does minecraft generate infinite worlds"]:
        print("Smarty: Procedural generation uses mathematical noise algorithms (like Perlin noise) and a random 'seed' number to build huge worlds, caves, and terrain automatically on the fly instead of designers hand-building every block!")
    elif clean_input in ["what is speedrunning in video games", "what is any percent speedrun"]:
        print("Smarty: Speedrunning is the competitive challenge of beating a video game as fast as humanly possible—often using frame-perfect movement tricks and sequence-breaking glitches!")
    elif clean_input in ["why is zelda named zelda", "who is princess zelda named after"]:
        print("Smarty: Nintendo creator Shigeru Miyamoto named Princess Zelda after American novelist Zelda Fitzgerald because he thought the name sounded pleasant and iconic!")
    # --- Mega-Knowledge Part 2 of 5: Movies, Animation & Music Production Secrets ---
    elif clean_input in ["what is the wilhelm scream", "famous movie scream sound effect"]:
        print("Smarty: The Wilhelm Scream is a classic 1951 stock audio scream that sound designers have hidden as an inside joke in over 400 movies—including Star Wars, Indiana Jones, Toy Story, and Lord of the Rings!")
    elif clean_input in ["how are movie sound effects made", "what is foley in movies"]:
        print("Smarty: Foley artists recreate everyday movie sounds in a studio after filming—like snapping celery for breaking bones, crinkling cellophane for crackling fire, or walking in cornstarch for crunching snow!")
    elif clean_input in ["how were dinosaur roars made in jurassic park", "jurassic park t rex roar sound"]:
        print("Smarty: Sound designer Gary Rydstrom created the Jurassic Park T-Rex roar by blending the audio of a baby elephant's squeal, a tiger's snarl, and an alligator's gurgle!")
    elif clean_input in ["how was toy story 2 accidentally deleted", "toy story 2 deletion story"]:
        print("Smarty: In 1998, someone accidentally ran a deletion command on Pixar's servers that wiped out 90% of Toy Story 2—and the movie was only saved because technical director Galyn Susman had a backup copy on her home computer while on maternity leave!")
    elif clean_input in ["what is 24 frames per second in movies", "why are movies shot in 24fps"]:
        print("Smarty: Cinema standardized on 24 frames per second (24fps) in the late 1920s when 'talkies' arrived—it was the slowest film speed that still looked smooth to human eyes while keeping audio tracks clear and saving expensive film reel!")
    elif clean_input in ["what is green screen in movies", "how does chroma key work"]:
        print("Smarty: Green screens use 'chroma keying' to digitally erase a solid bright green (or blue) background and replace it with CGI worlds—bright green is used most often because human skin tones don't contain that shade!")
    elif clean_input in ["what is autotune", "how does auto tune work"]:
        print("Smarty: Auto-Tune was actually invented in 1997 by Andy Hildebrand—a former oil-exploration geophysicist who adapted seismic-wave math to detect and correct off-key vocal pitches in real time!")
    elif clean_input in ["what is an 808 in music", "what is a roland tr 808"]:
        print("Smarty: The '808' comes from the Roland TR-808 drum machine released in 1980—it flopped commercially at first because its synthesized drums didn't sound 'realistic,' before hip-hop, trap, and electronic producers turned its booming bass kick into a legendary sound!")
    elif clean_input in ["what is a dutch angle in movies", "tilted camera shot in film"]:
        print("Smarty: A Dutch angle tilts the camera horizon sideways to create a subconscious feeling of unease, tension, madness, or disorientation in a scene!")
    elif clean_input in ["what is the fourth wall in movies", "breaking the fourth wall"]:
        print("Smarty: The 'fourth wall' is the imaginary invisible wall between actors and the audience—when a character like Deadpool looks straight at the camera and talks to viewers, that's called breaking the fourth wall!")
    elif clean_input in ["what iscgi in movies", "what does cgi stand for"]:
        print("Smarty: CGI stands for Computer-Generated Imagery—using 3D modeling, physics simulations, and digital rendering to create characters, explosions, and entire worlds that don't exist on set!")
    elif clean_input in ["why are movie trailers called trailers", "origin of movie trailers"]:
        print("Smarty: Movie previews are called 'trailers' because in the early days of cinema, theaters actually played them AFTER the main feature film ended—until studios realized audiences walked out before seeing them!")
    # --- Mega-Knowledge Part 3 of 5: Architecture, Bridges & Mega-Engineering ---
    elif clean_input in ["why do skyscrapers sway in the wind", "tuned mass damper skyscraper"]:
        print("Smarty: Tall skyscrapers are engineered to flex and sway slightly in strong winds so they don't snap—and many, like Taipei 101, hang a massive 660-ton steel pendulum ('tuned mass damper') inside to swing in the opposite direction and cancel out the wobble!")
    elif clean_input in ["why was ancient roman concrete stronger than modern concrete", "self healing roman concrete"]:
        print("Smarty: Ancient Roman marine concrete used volcanic ash and quicklime clasts—when tiny cracks formed and seawater seeped in, the quicklime dissolved and recrystallized to literally self-heal the cracks over thousands of years!")
    elif clean_input in ["how does the panama canal work", "panama canal locks explained"]:
        print("Smarty: Ships don't sail straight across at sea level—the Panama Canal uses giant water-filled 'locks' like aquatic elevators to lift ships 26 meters (85 feet) up to Gatun Lake and lower them back down on the other side, saving a 13,000 km detour around South America!")
    elif clean_input in ["how are underwater tunnels built", "how did they build the channel tunnel"]:
        print("Smarty: Engineers use colossal Tunnel Boring Machines (TBMs)—giant underground factories with rotating cutter heads—to grind through rock beneath the seabed while lining the tunnel walls with waterproof concrete rings behind them!")
    elif clean_input in ["how do suspension bridges work", "golden gate bridge cables"]:
        print("Smarty: Suspension bridges hang the roadway from vertical cables attached to massive main cables draped over tall towers—pulling the tension into deep concrete anchorages buried in rock on each shore!")
    elif clean_input in ["why are airplane windows round", "why arent airplane windows square"]:
        print("Smarty: Early 1950s jets had square windows, which concentrated cabin air-pressure stress at the sharp 90-degree corners and caused metal fatigue cracks—switching to rounded corners spreads stress evenly and keeps cabins safe!")
    elif clean_input in ["why are manhole covers round", "why are sewer lids circles"]:
        print("Smarty: Round manhole covers can never accidentally fall through their own circular opening no matter how you turn them—whereas a square cover could slip diagonally down into the hole!")
    elif clean_input in ["what is the international space station made of", "how was the iss built"]:
        print("Smarty: Built mostly from aerospace-grade aluminum, titanium, and Kevlar shielding, the International Space Station was launched in over 40 separate pieces starting in 1998 and assembled in orbit by astronauts and Canada's robotic Canadarm2!")
    elif clean_input in ["how does a dam generate electricity", "how does hydroelectricity work"]:
        print("Smarty: Hydroelectric dams hold back massive reservoirs of river water and channel it through steep pipes ('penstocks') to spin giant turbines—converting the kinetic energy of falling water into clean electricity!")
    elif clean_input in ["what is reinforced concrete", "why put steel rebar in concrete"]:
        print("Smarty: Concrete is super strong when squeezed (compression) but cracks easily when pulled or bent (tension)—embedding ridged steel rebar inside gives it the tensile strength needed for bridges and skyscrapers!")
    elif clean_input in ["what is the hoover dam", "how much concrete is in the hoover dam"]:
        print("Smarty: Completed in 1936 on the Colorado River, the Hoover Dam used 3.25 million cubic yards of concrete—so much that engineers ran cold river water through 930 km of embedded cooling pipes so it wouldn't take 125 years to cool down!")
    elif clean_input in ["how do elevators not fall if the cable snaps", "elisha otis elevator safety brake"]:
        print("Smarty: Modern elevators use multiple steel cables (each strong enough to hold the entire cab alone) plus Elisha Otis's 1852 spring-loaded safety brake—which automatically jams into the shaft rails the instant cable tension drops!")
    # --- Mega-Knowledge Part 4 of 5: Oceanography, Deep Sea & Earth Geology ---
    elif clean_input in ["why is the ocean salty", "where does sea salt come from"]:
        print("Smarty: Rainwater is slightly acidic and dissolves tiny amounts of mineral salts from rocks on land—rivers carry those dissolved ions into the ocean, where water evaporates into clouds while the salt stays behind and builds up over billions of years!")
    elif clean_input in ["what is the midnight zone in the ocean", "ocean depth zones"]:
        print("Smarty: Below 1,000 meters (3,300 feet) lies the ocean's Bathypelagic or 'Midnight Zone'—where zero sunlight ever reaches, water pressure is crushing, temperatures hover near freezing, and almost every creature makes its own bioluminescent light!")
    elif clean_input in ["what is a hydrothermal vent", "black smokers deep ocean"]:
        print("Smarty: Hydrothermal vents are underwater volcanic geysers on the ocean floor that blast superheated, mineral-rich water up to 400°C—supporting entire ecosystems of giant tube worms and crabs that survive on chemosynthesis instead of sunlight!")
    elif clean_input in ["what is the ring of fire", "pacific ring of fire"]:
        print("Smarty: The Ring of Fire is a 40,000-km horseshoe-shaped belt around the edge of the Pacific Ocean where tectonic plates collide—home to roughly 75% of Earth's active volcanoes and 90% of all earthquakes!")
    elif clean_input in ["what was pangaea", "supercontinent pangaea"]:
        print("Smarty: Around 300 to 200 million years ago, all of Earth's continents were locked together into one giant supercontinent called Pangaea before plate tectonics slowly drifted them apart into today's map!")
    elif clean_input in ["what is the bloop sound in the ocean", "mysterious ocean sound bloop"]:
        print("Smarty: In 1997, underwater microphones picked up an ultra-low-frequency roar across the Pacific nicknamed 'The Bloop'—scientists eventually traced it to the thunderous sound of a massive Antarctic icequake cracking off a glacier!")
    elif clean_input in ["why do waves break at the beach", "how do ocean waves form"]:
        print("Smarty: Wind blowing across open water transfers energy into rolling swells—when a wave reaches shallow water near shore, friction slows the bottom of the wave down while the top keeps moving fast, causing it to curl and crash!")
    elif clean_input in ["what is magma vs lava", "difference between magma and lava"]:
        print("Smarty: They're the exact same molten rock—it's called 'magma' while it's still underground beneath Earth's crust, and 'lava' the moment it erupts out onto the surface!")
    elif clean_input in ["how are diamonds formed in earth", "where do natural diamonds form"]:
        print("Smarty: Natural diamonds form 150 to 200 kilometers deep inside Earth's mantle under extreme heat and pressure over billions of years—before deep volcanic 'kimberlite' eruptions rocket them up toward the surface!")
    elif clean_input in ["what is the mariana trench snailfish", "deepest fish in the ocean"]:
        print("Smarty: The Mariana snailfish holds the record as the deepest living fish ever filmed—surviving over 8,000 meters (26,000 feet) down by having flexible cartilage instead of hard bones and a gelatinous body without a swim bladder!")
    elif clean_input in ["what is a rogue wave", "monster ocean waves"]:
        print("Smarty: Rogue waves are sudden, massive walls of ocean water more than twice the height of surrounding waves—formed when multiple ocean swells and currents merge together unexpectedly in open sea!")
    elif clean_input in ["how old is the oldest rock on earth", "acasta gneiss canada oldest rock"]:
        print("Smarty: The oldest known intact rock formation on Earth is the Acasta Gneiss in Canada's Northwest Territories—dated at roughly 4.03 billion years old!")
    # --- Mega-Knowledge Part 5 of 5: Cryptography, Secret Codes & Cyber Secrets ---
    elif clean_input in ["what is encryption", "how does encryption protect data"]:
        print("Smarty: Encryption scrambles readable text ('plaintext') into unreadable code ('ciphertext') using a mathematical key—so only someone with the right decryption key can unlock and read your messages or passwords!")
    elif clean_input in ["what is the caesar cipher", "oldest secret code in history"]:
        print("Smarty: Used by Julius Caesar to protect military orders, the Caesar cipher shifts every letter in the alphabet forward or backward by a fixed number—for example, shifting by 3 turns 'HELLO' into 'KHOOR'!")
    elif clean_input in ["how was the enigma machine cracked", "alan turing enigma machine"]:
        print("Smarty: During WWII, German forces used the Enigma rotor machine to scramble messages with 158 quintillion possible settings—until Polish mathematicians and Alan Turing's team at Bletchley Park built the electro-mechanical 'Bombe' machine to crack it daily!")
    elif clean_input in ["what is end to end encryption", "how does whatsapp encryption work"]:
        print("Smarty: End-to-end encryption (E2EE) locks your message on your device and unlocks it only on the recipient's device—meaning not even the app company, hackers, or internet providers can read what's inside!")
    elif clean_input in ["what is two factor authentication", "why use 2fa"]:
        print("Smarty: Two-factor authentication (2FA) requires two proofs of identity to log in—something you know (your password) plus something you have (a phone code or security key), blocking over 99% of automated account hacks!")
    elif clean_input in ["what is a computer virus vs malware", "difference between virus and malware"]:
        print("Smarty: 'Malware' is the umbrella term for any malicious software (including ransomware, spyware, and trojans), while a 'virus' is a specific type of malware that attaches itself to clean programs and replicates when you run them!")
    elif clean_input in ["what is phishing in cybersecurity", "how to spot a phishing email"]:
        print("Smarty: Phishing is when scammers send fake emails or texts pretending to be your bank, delivery company, or boss to trick you into clicking a shady link and typing in your password!")
    elif clean_input in ["what is https in a website", "what does the padlock icon in a browser mean"]:
        print("Smarty: The 'S' in HTTPS stands for Secure—it uses TLS encryption to lock the connection between your browser and the website so nobody on public Wi-Fi can spy on your credit card or login info!")
    elif clean_input in ["what is hashing in passwords", "how do websites store passwords safely"]:
        print("Smarty: Good websites never store your actual password—they run it through a one-way mathematical 'hash' function (like SHA-256 or bcrypt) that turns it into a fixed scrambled fingerprint that can't be reversed back into text!")
    elif clean_input in ["what is a zero day vulnerability", "what is a zero day exploit"]:
        print("Smarty: A zero-day vulnerability is a secret security flaw in software that the creators haven't discovered or patched yet—giving developers 'zero days' to fix it before hackers try to exploit it!")
    elif clean_input in ["what is quantum cryptography", "can quantum computers break encryption"]:
        print("Smarty: Powerful future quantum computers could break traditional RSA encryption using Shor's algorithm—which is why cybersecurity engineers are already rolling out 'post-quantum cryptography' based on ultra-hard math lattices!")
    elif clean_input in ["what is social engineering in hacking", "human hacking explained"]:
        print("Smarty: Social engineering hacks people instead of computers—using psychology, urgency, or fake authority to trick someone into handing over a password or unlocking a door!")



    # 1. Check for French translation
    elif user_input.lower().startswith("translate "):
        text = user_input[10:].strip()
        print(f"Smarty: French translation: '{translate_to_french(text)}'")

    elif "in french" in user_input.lower():
        text = (
            user_input.lower()
            .replace("how do you say", "")
            .replace("what is", "")
            .replace("in french", "")
            .replace("?", "")
            .strip()
        )
        print(f"Smarty: French translation: '{translate_to_french(text)}'")

    # 2. Check if it's a math problem
    elif (math_result := solve_math(user_input)) is not None:
        print(f"Smarty: {math_result}")

    # 3. Otherwise, look up the answer on Wikipedia!
    else:
        print(f"Smarty: {search_knowledge(user_input)}")

