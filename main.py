"""A small, dependency-free AI-style chatbot you can run from the terminal."""

import re
from difflib import SequenceMatcher


KNOWLEDGE = {
	"greeting": {
		"phrases": ["hello", "hi", "hey", "good morning", "good evening"],
		"answers": ["Hello! What would you like to talk about?", "Hi there! How can I help?"],
	},
	"name": {
		"phrases": ["what is your name", "who are you", "your name"],
		"answers": ["I'm PyBot, a tiny Python chatbot. What should I call you?"],
	},
	"python": {
		"phrases": ["what is python", "tell me about python", "python programming"],
		"answers": ["Python is a readable, general-purpose programming language used for web apps, automation, data science, and AI."],
	},
	"ai": {
		"phrases": ["what is ai", "artificial intelligence", "tell me about ai"],
		"answers": ["Artificial intelligence is the field of building systems that perform tasks associated with human intelligence, such as learning and language understanding."],
	},
	"help": {
		"phrases": ["help", "what can you do", "commands"],
		"answers": ["Ask me about Python or AI, tell me your name, or just chat. Type 'quit' to leave."],
	},
	"thanks": {
		"phrases": ["thanks", "thank you", "thx"],
		"answers": ["You're welcome!", "Happy to help."],
	},
	"goodbye": {
		"phrases": ["bye", "goodbye", "see you"],
		"answers": ["Goodbye! Have a great day.", "See you later!"],
	},
}


def normalize(text):
	"""Lowercase text and remove punctuation for simple matching."""
	return re.sub(r"[^a-z0-9\s]", "", text.lower()).strip()


def similarity(first, second):
	"""Compare phrases using both word overlap and character similarity."""
	first_words = set(first.split())
	second_words = set(second.split())
	overlap = len(first_words & second_words) / max(len(first_words | second_words), 1)
	return max(overlap, SequenceMatcher(None, first, second).ratio())


def reply(message, user_name=None):
	text = normalize(message)
	if not text:
		return "I didn't catch that. Try asking in a different way."

	# Remember a name when the user says, for example, "my name is Sam".
	name_match = re.search(r"\b(?:my name is|call me)\s+([a-z]+)\b", text)
	if name_match:
		name = name_match.group(1).capitalize()
		return f"Nice to meet you, {name}!", name

	best_intent, best_score = None, 0.0
	for intent, data in KNOWLEDGE.items():
		score = max(similarity(text, normalize(phrase)) for phrase in data["phrases"])
		if score > best_score:
			best_intent, best_score = intent, score

	if best_score >= 0.48:
		answers = KNOWLEDGE[best_intent]["answers"]
		# Pick a stable answer so the same input gets the same response.
		answer = answers[sum(map(ord, text)) % len(answers)]
		if best_intent == "greeting" and user_name:
			answer = f"Hello, {user_name}! What would you like to talk about?"
		return answer, user_name

	if user_name:
		return f"That's interesting, {user_name}. Could you tell me a little more?", user_name
	return "I'm still learning. Try asking about Python or AI, or type 'help'.", user_name


def main():
	print("PyBot: Hello! I'm a simple Python chatbot. Type 'help' for ideas or 'quit' to exit.")
	user_name = None
	while True:
		try:
			message = input("You: ").strip()
		except (EOFError, KeyboardInterrupt):
			print("\nPyBot: Goodbye!")
			break

		if normalize(message) in {"quit", "exit"}:
			print("PyBot: Goodbye!")
			break

		answer = reply(message, user_name)
		if isinstance(answer, tuple):
			response, user_name = answer
		else:
			response = answer
		print(f"PyBot: {response}")


if __name__ == "__main__":
	main()
