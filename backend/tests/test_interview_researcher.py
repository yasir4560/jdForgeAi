from app.agents.interview_researcher import research_interview
from app.tools.web_search import web_search


company = "Amazon"
role = "Software Development Engineer"
search_results = web_search(
    query=f"{company} {role} interview process questions experiences",
    max_results=5,
)


result = research_interview(
    company=company,
    role=role,
    search_results=search_results,
)

print("\nSUMMARY:")
print(result.summary)

print("\nKEY FINDINGS:")
for finding in result.key_findings:
    print("-", finding)

print("\nINTERVIEW ROUNDS:")
for round_name in result.interview_rounds:
    print("-", round_name)

print("\nIMPORTANT TOPICS:")
for topic in result.important_topics:
    print("-", topic)

print("\nINTERVIEW EXPERIENCES:")
for experience in result.interview_experiences:
    print("-", experience.summary)
    print(" ", experience.source_url)

print("\nWORK-LIFE BALANCE:")
for finding in result.work_life_balance:
    print("-", finding)

print("\nCOMPENSATION:")
for compensation in result.compensation:
    print("-", compensation.model_dump(exclude_none=True))

print("\nSOURCES:")
for source in result.sources:
    print("-", source.title)
    print(" ", source.url)
    print(" ", source.research_category)