"""How each agent CLI names its session in the shells it runs, innermost first.

Mirrors packages/core/agent-session.ts in the Plannotator source; keep the order and ids in step.
Adding a CLI: one entry here (herdr is the agent and process name Herdr reports for its pane).
"""
import re

UUID = r'[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}'
AGENTS = {
    'opencode': {'env': 'OPENCODE_SESSION_ID', 'pattern': r'ses_[a-zA-Z0-9_-]{1,128}', 'herdr': 'opencode'},
    # agy sets this only in its own tool shells, so it names the innermost agent even under an outer Claude or Codex.
    'antigravity': {'env': 'ANTIGRAVITY_CONVERSATION_ID', 'pattern': UUID, 'herdr': 'agy'},
    'claude': {'env': 'CLAUDE_CODE_SESSION_ID', 'pattern': UUID, 'herdr': 'claude'},
    'codex': {'env': 'CODEX_THREAD_ID', 'pattern': UUID, 'herdr': 'codex'},
}
EXPLICIT_ENV = ('PLANNOTATOR_SESSION_TAG', 'PLANNOTATOR_DISCUSSION_PROVIDER', 'PLANNOTATOR_DISCUSSION_SESSION_ID')
SESSION_ENV = tuple(agent['env'] for agent in AGENTS.values()) + EXPLICIT_ENV


def launching_session(env):
    """(provider, session) of the launching agent, never the newest one; either may be None."""
    provider = env.get('PLANNOTATOR_DISCUSSION_PROVIDER')
    session = env.get('PLANNOTATOR_DISCUSSION_SESSION_ID')
    if provider is not None or session is not None:
        return provider, session
    tag = env.get('PLANNOTATOR_SESSION_TAG', '')
    for name, agent in AGENTS.items():
        value = tag.removeprefix('claude-code:') if name == 'claude' and tag.startswith('claude-code:') else env.get(agent['env'])
        if value:
            return name, value
    return None, None


def capture_session(env):
    """The session last-turn capture can key on: a UUID, from any CLI whose ids are UUIDs."""
    provider, session = launching_session(env)
    if provider in AGENTS and AGENTS[provider]['pattern'] != UUID:
        return None
    return session if isinstance(session, str) and re.fullmatch(UUID, session) else None
