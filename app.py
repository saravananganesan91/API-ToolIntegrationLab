"""Interactive demo:  streamlit run app.py
Shows the agent's 'thinking' live: which tool it picked, what it sent, what came back."""
import streamlit as st
from agent import build_agent

st.set_page_config(page_title="Trip Buddy - Tool Calling Lab", page_icon="🧳")
st.title("🧳 Trip Buddy")
st.caption("An AI agent that calls real APIs. Watch every tool call on the right ➜ under each answer.")

EXAMPLES = [
    "I'm flying to Tokyo with ₹50,000 for 5 days. Weather there, and how many yen is that per day?",
    "Is it raining in London right now? Should I carry an umbrella?",
    "Convert 200 USD to INR and EUR.",
]
with st.sidebar:
    st.header("Try these")
    for ex in EXAMPLES:
        if st.button(ex, use_container_width=True):
            st.session_state["pending"] = ex
    show_trace = st.toggle("Show tool-call trace", value=True)

if "agent" not in st.session_state:
    st.session_state.agent = build_agent()
    st.session_state.history = []  # list of (role, text, trace)

for role, text, trace in st.session_state.history:
    with st.chat_message(role):
        st.markdown(text)
        if trace and show_trace:
            with st.expander("🔧 Tool calls"):
                for line in trace:
                    st.code(line)

prompt = st.chat_input("Ask about a trip...") or st.session_state.pop("pending", None)
if prompt:
    st.session_state.history.append(("user", prompt, None))
    with st.chat_message("user"):
        st.markdown(prompt)

    messages = [(r, t) for r, t, _ in st.session_state.history]
    trace, answer = [], ""
    with st.chat_message("assistant"):
        status = st.status("Thinking...", expanded=True)
        # stream_mode="updates" yields one chunk per graph step: model -> tools -> model ...
        for chunk in st.session_state.agent.stream({"messages": messages}, stream_mode="updates"):
            for node, update in chunk.items():
                for msg in update.get("messages", []):
                    if node == "model":
                        for call in getattr(msg, "tool_calls", []) or []:
                            line = f"CALL  {call['name']}({call['args']})"
                            trace.append(line)
                            status.write(f"🧠 Model chose a tool → `{call['name']}` with `{call['args']}`")
                        if msg.content and not getattr(msg, "tool_calls", None):
                            answer = msg.content if isinstance(msg.content, str) else "".join(
                                b.get("text", "") for b in msg.content if isinstance(b, dict))
                    elif node == "tools":
                        line = f"RESULT {msg.name} → {msg.content}"
                        trace.append(line)
                        status.write(f"🔧 API returned → {msg.content}")
        status.update(label="Done", state="complete", expanded=False)
        st.markdown(answer)
    st.session_state.history.append(("assistant", answer, trace))
    st.rerun()
