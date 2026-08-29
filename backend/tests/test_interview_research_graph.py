from app.workflows.interview_research import interview_research_graph


result = interview_research_graph.invoke(
    {
        "company": "Amazon",
        "role": "Software Development Engineer",
        "research": None,
    }
)

print("\nRESEARCH RESULT:\n")
print(result["research"])