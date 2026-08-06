"""LangGraph workflow wiring for the Planner Agent."""

from __future__ import annotations

from typing import Literal

from langgraph.graph import END, StateGraph

from app.planner.nodes import (
    ATSNode,
    CandidateNode,
    JobAnalysisNode,
    ResumeCriticNode,
    ResumeGeneratorNode,
    ResumeOptimizationNode,
)
from app.planner.state import PlannerState


def _route_or_stop(state: PlannerState) -> Literal["continue", "stop"]:
    return "stop" if state.get("execution_status") == "FAILED" else "continue"


def _route_after_critic(state: PlannerState) -> Literal["generate", "stop"]:
    if state.get("execution_status") in {"FAILED", "REVISION_REQUIRED"}:
        return "stop"
    return "generate"


def build_planner_workflow():
    """Compile the Planner Agent LangGraph workflow."""
    workflow = StateGraph(PlannerState)

    workflow.add_node("Candidate", CandidateNode)
    workflow.add_node("JDAnalysis", JobAnalysisNode)
    workflow.add_node("ATSAnalysis", ATSNode)
    workflow.add_node("ResumeOptimization", ResumeOptimizationNode)
    workflow.add_node("ResumeCritic", ResumeCriticNode)
    workflow.add_node("ResumeGenerator", ResumeGeneratorNode)

    workflow.set_entry_point("Candidate")
    workflow.add_conditional_edges(
        "Candidate",
        _route_or_stop,
        {"continue": "JDAnalysis", "stop": END},
    )
    workflow.add_conditional_edges(
        "JDAnalysis",
        _route_or_stop,
        {"continue": "ATSAnalysis", "stop": END},
    )
    workflow.add_conditional_edges(
        "ATSAnalysis",
        _route_or_stop,
        {"continue": "ResumeOptimization", "stop": END},
    )
    workflow.add_conditional_edges(
        "ResumeOptimization",
        _route_or_stop,
        {"continue": "ResumeCritic", "stop": END},
    )
    workflow.add_conditional_edges(
        "ResumeCritic",
        _route_after_critic,
        {"generate": "ResumeGenerator", "stop": END},
    )
    workflow.add_edge("ResumeGenerator", END)

    return workflow.compile()


planner_workflow = build_planner_workflow()
