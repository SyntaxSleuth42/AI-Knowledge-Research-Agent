from src.agent import choose_tool


questions = [
    "What does my PDF say about artificial intelligence?",
    "What are the latest developments in generative AI?",
    "What is 847 * 293?",
    "What is Python?"
]


for question in questions:

    tool = choose_tool(question)

    print("\nQuestion:", question)
    print("Selected tool:", tool)