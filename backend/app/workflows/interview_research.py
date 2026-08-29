from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from app.agents.interview_researcher import research_interview
from app.schema.research import ResearchResult
from app.tools.web_search import web_search


class InterviewResearchState(TypedDict):
    company: str
    role: str
    search_results: list[dict]
    research: ResearchResult | None
    previous_research: ResearchResult | None


def search_node(state: InterviewResearchState):
    queries = [
        (
            "interview_process",
            f"{state['company']} {state['role']} interview process rounds"
        ),
        (
            "interview_questions",
            f"{state['company']} {state['role']} most asked interview questions"
        ),
        (
            "candidate_experience",
            f"{state['company']} {state['role']} interview experience candidates"
        ),
        (
            "technical_topics",
            f"{state['company']} {state['role']} technical interview topics"
        ),
        (
            "work_life_balance",
            f"{state['company']} {state['role']} work life balance"
        ),
        (
            "compensation",
            f"{state['company']} {state['role']} salary compensation"
        ),
    ]

    unique_results = {}

    for category, query in queries:

        results = web_search(
            query=query,
            max_results=2
        )

        for result in results:

            url = result.get("url", "").strip()
            title = result.get("title", "").strip()
            content = result.get("content", "").strip()

            if not url or not title or not content:
                continue

            if url not in unique_results:
                unique_results[url] = {
                    "title": title,
                    "url": url,
                    "content": content,
                    "research_category": category,
                }

    return {
        "search_results": list(unique_results.values())
    }


def research_node(state: InterviewResearchState):
    return {
        "research": research_interview(
            company=state["company"],
            role=state["role"],
            search_results=state["search_results"],
            previous_research=state.get("previous_research"),
        )
    }


graph_builder = StateGraph(InterviewResearchState)
graph_builder.add_node("search", search_node)
graph_builder.add_node("researcher", research_node)
graph_builder.add_edge(START, "search")
graph_builder.add_edge("search", "researcher")
graph_builder.add_edge("researcher", END)

interview_research_graph = graph_builder.compile()