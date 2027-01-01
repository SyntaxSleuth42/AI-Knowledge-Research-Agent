from src.tools import calculator, web_search


print("Calculator:")
print(calculator("25 * 47"))


print("\nWeb Search:")

results = web_search("latest developments in generative AI")


for result in results["results"]:

    print("\nTitle:", result["title"])
    print("URL:", result["url"])
    print("Content:", result["content"][:300])