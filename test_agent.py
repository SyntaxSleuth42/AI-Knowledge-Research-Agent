from src.agent import agent


questions = [
    "According to my PDF, what is Retrieval-Augmented Generation, and what are the latest developments in RAG?"
]


for question in questions:

    print("\n" + "=" * 70)

    print("QUESTION:")
    print(question)

    answer, tool, sources = agent(question)

    print("\n" + "-" * 70)
    print("TOOL USED:")
    print(tool)

    print("\n" + "-" * 70)
    print("ANSWER:")
    print(answer)

    print("\n" + "-" * 70)
    print("SOURCES:")

if not sources:

    print("No sources available.")

else:

    for i, source in enumerate(sources, start=1):

        print(f"\nSource {i}:")

        # ==============================
        # WEB SOURCE
        # ==============================

        if "url" in source:

            print("Type: WEB")
            print("Title:", source.get("title", "Unknown"))
            print("URL:", source.get("url", "Unknown"))


        # ==============================
        # RAG SOURCE
        # ==============================

        elif "page" in source:

            print("Type: RAG")
            print("Document:", source.get("title", "Unknown"))
            print("Page:", source.get("page", "Unknown"))
            print("Chunk:", source.get("chunk", "Unknown"))
            print("Distance:", source.get("distance", "Unknown"))


        # ==============================
        # OTHER
        # ==============================

        else:

            print("Type: Other")
            print(source)


    print("\n" + "=" * 70)