from typing import TypedDict
from app.agents.jd_analyzer import analyze_jd
from langgraph.graph import START, StateGraph, END

from app.schema.jd import jdAnalysis

class jdAnalysisState(TypedDict):
    jd_text: str
    analysis: jdAnalysis | None

def jd_analyzer_node(state: jdAnalysisState):
    analysis = analyze_jd(state["jd_text"])

    return {
        "analysis": analysis
    }


graph_builder = StateGraph(jdAnalysisState)

graph_builder.add_node("jd_analyzer", jd_analyzer_node)
graph_builder.add_edge(START, "jd_analyzer")
graph_builder.add_edge("jd_analyzer", END)

jd_analysis_graph = graph_builder.compile()
    
