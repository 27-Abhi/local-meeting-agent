from langgraph.graph import StateGraph

from app.graph.state import MeetingState

from app.nodes.transcriber import transcriber_node
from app.nodes.topic_extractor import topic_extractor_node
from app.nodes.summarizer import summarizer_node
from app.nodes.action_extractor import action_extractor_node
from app.nodes.memory_writer import memory_writer_node

builder = StateGraph(MeetingState)

builder.add_node(
    "transcriber",
    transcriber_node
)

builder.add_node(
    "topic_extractor",
    topic_extractor_node
)

builder.add_node(
    "summarizer",
    summarizer_node
)

builder.add_node(
    "action_extractor",
    action_extractor_node
)

builder.add_node(
    "memory_writer",
    memory_writer_node
)

builder.set_entry_point("transcriber")

builder.add_edge(
    "transcriber",
    "topic_extractor"
)

builder.add_edge(
    "topic_extractor",
    "summarizer"
)

builder.add_edge(
    "summarizer",
    "action_extractor"
)

builder.add_edge(
    "action_extractor",
    "memory_writer"
)

graph = builder.compile()
