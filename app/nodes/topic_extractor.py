from app.services.meeting_analysis import extract_topics

def topic_extractor_node(state):

    transcript = state["transcript"]

    return {
        "topics": extract_topics(transcript)
    }
