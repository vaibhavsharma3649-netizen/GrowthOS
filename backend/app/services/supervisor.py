from app.models import Agent


def parse_mention(message: str, agents: list[Agent]) -> Agent | None:
    text = (message or "").strip()
    if not text.startswith("@"):
        return None
    mention = text[1:].strip()
    token = mention.split()[0].lower() if mention else ""

    for agent in agents:
        if agent.slug.lower() == token:
            return agent
    for agent in agents:
        if mention.lower().startswith(agent.name.lower()):
            return agent
    for agent in agents:
        if agent.name.lower().replace(" ", "").startswith(token):
            return agent
    return None
