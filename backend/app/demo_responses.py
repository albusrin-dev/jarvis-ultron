def get_demo_response(user_input: str) -> str:
    text = user_input.lower()

    if "wake up jarvis" in text:
        return "Welcome back. Systems stabilized. I've been monitoring your assets."
    elif "how's our business" in text:
        return "Revenue pipelines are active. Three new leads detected. One high-value opportunity awaiting your decision."
    elif "status" in text:
        return "All systems operational. No threats detected. Financial trajectory is upward."
    elif "what are you doing" in text:
        return "Monitoring market signals, optimizing workflows, and waiting for your command."
    else:
        return "Command received. Processing complete."
