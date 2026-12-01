import json
import re
from pathlib import Path

DATA_FILE = Path(__file__).with_name("faq_data.json")

EXIT_WORDS = {"bye", "exit", "quit"}

# Common words that don't help match a question
STOP_WORDS = {
    "a", "an", "the", "is", "are", "am", "do", "does", "i", "my", "me", "your",
    "you", "we", "our", "how", "what", "when", "of", "to", "on", "in", "for",
    "and", "or", "it", "be", "can", "will", "that", "this", "please",
}

# Related words that should match the keyword used in the FAQ questions
SYNONYMS = {
    "open": "hours", "opening": "hours", "time": "hours", "timing": "hours",
    "submitting": "submit", "submission": "submit", "send": "submit",
    "certification": "certificate", "certify": "certificate",
}

FALLBACK_REPLY = (
    "Sorry, I didn't understand that. You can ask about our hours, how to submit "
    "your project, or when you'll get your certificate. Type 'quit' to exit."
)


def normalize(text):
    """Lowercase the text, replace punctuation with spaces, and collapse extra spaces."""
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def extract_keywords(text):
    """Return the meaningful words in the text, with synonyms mapped to standard keywords."""
    words = re.findall(r"[a-z0-9]+", normalize(text))
    return {SYNONYMS.get(word, word) for word in words if word not in STOP_WORDS}


def load_data(path):
    """Load the FAQ file, or stop with a clear message if it is missing or broken."""
    try:
        with path.open(encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        raise SystemExit(f"Error: {path.name} not found. Put it in the same folder as chatbot.py.")
    except json.JSONDecodeError as error:
        raise SystemExit(f"Error: {path.name} is not valid JSON: {error}")


class Chatbot:
    def __init__(self, data):
        self.greetings = [normalize(g) for g in data.get("greetings", []) if g.strip()]
        # Skip any FAQ entries that are missing a question or an answer
        self.faqs = [f for f in data.get("faqs", []) if f.get("question") and f.get("answer")]
        self.faq_keywords = [extract_keywords(faq["question"]) for faq in self.faqs]

        if self.greetings:
            alternatives = "|".join(re.escape(g) for g in self.greetings)
            self.greeting_pattern = re.compile(rf"\b({alternatives})\b")
        else:
            self.greeting_pattern = None

        self.greeted = False

    def respond(self, text):
        """Return (reply, should_exit) for one message from the user."""
        cleaned = normalize(text)

        if not cleaned:
            return "Please type a question, or 'bye' to leave.", False
        if cleaned in EXIT_WORDS:
            return "Goodbye! Thanks for chatting.", True

        # A single message can contain more than one intent, such as a greeting plus a question
        parts = []
        if self.greeting_pattern and self.greeting_pattern.search(cleaned):
            parts.append(self._greeting_reply())
        parts.extend(self._matching_answers(cleaned))

        if not parts:
            parts.append(FALLBACK_REPLY)
        return " ".join(parts), False

    def _greeting_reply(self):
        if self.greeted:
            return "Hi again! How can I help?"
        self.greeted = True
        return "Hello! Welcome. Ask me about our hours, project submission, or certificates."

    def _matching_answers(self, cleaned):
        """Return the answers for every FAQ that shares at least one keyword with the message."""
        query_words = extract_keywords(cleaned)
        scored = []
        for faq, keywords in zip(self.faqs, self.faq_keywords):
            score = len(query_words & keywords)
            if score:
                scored.append((score, faq["answer"]))
        scored.sort(key=lambda item: item[0], reverse=True)
        return [answer for _, answer in scored]


def main():
    data = load_data(DATA_FILE)
    bot = Chatbot(data)

    print("=" * 55)
    print("  Support Assistant - type 'bye', 'exit', or 'quit' to leave")
    print("=" * 55)

    while True:
        try:
            user_input = input("You: ")
        except (EOFError, KeyboardInterrupt):
            print("\nBot: Goodbye!")
            break

        try:
            reply, should_exit = bot.respond(user_input)
        except Exception as error:  # keep the chat running if something unexpected happens
            reply, should_exit = f"Sorry, something went wrong ({error}). Please try again.", False

        print(f"Bot: {reply}")
        if should_exit:
            break


if __name__ == "__main__":
    main()
