from app.services.meeting_analysis import extract_actions

def action_extractor_node(state):

    transcript = state["transcript"]

    return {
        "actions": [action.model_dump() for action in extract_actions(transcript)]
    }
