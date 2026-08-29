from app.tools.web_search import web_search


results = web_search(
    "Amazon Software Development Engineer interview questions",
    max_results=3
)

for result in results:
    print(result["title"])
    print(result["url"])
    print(result.get("content"))
    print("---")