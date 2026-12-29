"""
HR Interview Agent — Gradio Web UI.
Uses gr.Blocks for the interview interface.
"""

import gradio as gr
from pathlib import Path
from agent import InterviewAgent

# ─── Load JD and Resume at startup ───────────────────────────────────────────
BASE = Path(__file__).parent
JD_TEXT = (BASE / "jd.txt").read_text(encoding="utf-8")
RESUME_TEXT = (BASE / "resume.txt").read_text(encoding="utf-8")


# ─── Callback Functions ──────────────────────────────────────────────────────
def start_fn(jd: str, resume: str):
    """Create agent, get opener, return state + initial chat."""
    try:
        agent = InterviewAgent(jd, resume)
        opener = agent.start()
        chat = [{"role": "assistant", "content": opener}]
        return agent, chat, gr.update(interactive=True)
    except RuntimeError as e:
        chat = [{"role": "assistant", "content": f"[Error] {e}"}]
        return None, chat, gr.update(interactive=False)


def send_fn(message: str, history: list, agent_state):
    """Send user message to agent, return updated history."""
    if not message.strip():
        return history, ""
    if agent_state is None:
        history = history + [{"role": "assistant", "content": "[Please press 'Start Interview' first.]"}]
        return history, ""

    # Append user message
    history = history + [{"role": "user", "content": message}]
    try:
        reply = agent_state.send(message)
    except RuntimeError as e:
        reply = f"[Error] {e}"

    history = history + [{"role": "assistant", "content": reply}]
    return history, ""


def restart_fn():
    """Reset chat and state."""
    return None, [{"role": "assistant", "content": "[Interview restarted. Press 'Start Interview' to begin.]"}], gr.update(interactive=False)


# ─── Gradio Blocks UI ────────────────────────────────────────────────────────
with gr.Blocks(title="HR Interview Agent") as demo:
    gr.Markdown(
        """
        # HR Interview Agent — Mock Interview

        **How to use:** Enter (or keep) the JD and Resume, then press **Start Interview** to begin.
        """
    )

    agent_state = gr.State(value=None)

    with gr.Row():
        with gr.Column():
            jd_box = gr.Textbox(
                value=JD_TEXT,
                lines=8,
                label="Job Description (JD)",
                interactive=True,
            )
            resume_box = gr.Textbox(
                value=RESUME_TEXT,
                lines=8,
                label="Resume",
                interactive=True,
            )
        with gr.Column():
            chatbot = gr.Chatbot(height=520, label="Interview transcript")
            user_input = gr.Textbox(
                label="Your answer",
                placeholder="Type your answer and press Enter...",
                interactive=False,
            )

    with gr.Row():
        start_btn = gr.Button("Start Interview", variant="primary")
        send_btn = gr.Button("Send", variant="secondary")
        restart_btn = gr.Button("Restart")

    # ─── Wiring ──────────────────────────────────────────────────────────────
    start_btn.click(
        fn=start_fn,
        inputs=[jd_box, resume_box],
        outputs=[agent_state, chatbot, user_input],
    )

    send_btn.click(
        fn=send_fn,
        inputs=[user_input, chatbot, agent_state],
        outputs=[chatbot, user_input],
    )

    user_input.submit(
        fn=send_fn,
        inputs=[user_input, chatbot, agent_state],
        outputs=[chatbot, user_input],
    )

    restart_btn.click(
        fn=restart_fn,
        inputs=[],
        outputs=[agent_state, chatbot, user_input],
    )

# ─── Launch ──────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    demo.queue().launch(server_name="127.0.0.1", server_port=7860, inbrowser=True)
