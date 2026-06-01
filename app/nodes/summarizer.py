from app.services.meeting_analysis import generate_summary

def summarizer_node(state):

    transcript = state["transcript"]

    return {
        "summary": generate_summary(transcript).model_dump()
    }
