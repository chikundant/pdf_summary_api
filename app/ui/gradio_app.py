import asyncio
from pathlib import Path

import gradio as gr
import httpx

from app.core.settings import settings
from app.schemas.document import DocumentResponse

THEME = gr.themes.Soft(
    primary_hue=gr.themes.colors.teal,
    secondary_hue=gr.themes.colors.slate,
    neutral_hue=gr.themes.colors.slate,
    radius_size=gr.themes.sizes.radius_lg,
    spacing_size=gr.themes.sizes.spacing_lg,
    font=[gr.themes.GoogleFont("Inter"), "system-ui", "sans-serif"],
).set(
    body_background_fill="#f7f9fb",
    body_background_fill_dark="#0f1620",
    block_background_fill="white",
    block_border_width="1px",
    block_shadow="0 1px 2px rgba(15, 23, 42, 0.04)",
    button_primary_background_fill="*primary_500",
    button_primary_background_fill_hover="*primary_400",
)

CSS = """
.gradio-container { max-width: 1200px !important; margin: 0 auto; }
#summary-card { padding: 5px 5px; }
#summary-card .prose,
#summary-card .markdown,
#summary-card .md { line-height: 1.65; padding: 4px 2px; }
#history-card { padding: 2px 2px; }
#history-card table { font-size: 0.92rem; }
#history-card thead tr { background: var(--neutral-50); }
.status-pill { display: inline-block; padding: 8px 16px; border-radius: 5px;
               font-size: 0.85rem; background: var(--neutral-100); color: var(--neutral-600); }
.status-pill.busy { background: #fff7e6; color: #b45309; }
.status-pill.ok   { background: #ecfdf5; color: #047857; }
.status-pill.err  { background: #fef2f2; color: #b91c1c; }
"""

INTRO_MD = (
    "### PDF Summary\n"
    "Upload a PDF (up to **50 MB / 100 pages**) and we'll return a concise summary. "
    "Scanned PDFs are OCR'd automatically and embedded figures are described inline."
)


def build_blocks() -> gr.Blocks:
    base_url = settings.INTERNAL_API_URL.rstrip("/")

    def pill(text, kind=""):
        return f"<span class='status-pill {kind}'>{text}</span>"

    async def get_history(client):
        r = await client.get("/history")
        r.raise_for_status()
        return [
            [
                d.filename,
                d.created_at.strftime("%Y-%m-%d %H:%M"),
                (d.summary or "")[:120],
            ]
            for d in (DocumentResponse.model_validate(x) for x in r.json())
        ]

    async def fetch_history():
        async with httpx.AsyncClient(base_url=base_url, timeout=30.0) as client:
            return await get_history(client)

    async def summarize(file_obj):
        if file_obj is None:
            yield (
                "_Your summary will appear here once a PDF is processed._",
                pill("Idle"),
                gr.skip(),
            )
            return
        path = Path(file_obj.name)
        yield gr.skip(), pill(f"Processing {path.name}…", "busy"), gr.skip()
        file_bytes = await asyncio.to_thread(path.read_bytes)
        async with httpx.AsyncClient(
            base_url=base_url, timeout=settings.UPLOAD_TIMEOUT_S
        ) as client:
            response = await client.post(
                "/upload", files={"file": (path.name, file_bytes, "application/pdf")}
            )
            if response.status_code == 400:
                raise ValueError(response.json().get("detail") or "Invalid PDF.")
            response.raise_for_status()
            doc = DocumentResponse.model_validate(response.json())
            history = await get_history(client)
        yield doc.summary, pill(f"Done — {path.name}", "ok"), history

    with gr.Blocks(title="PDF Summary") as demo:
        gr.Markdown(INTRO_MD)
        with gr.Row(equal_height=False):
            with gr.Column(scale=5, min_width=380):
                with gr.Group():
                    upload_btn = gr.UploadButton(
                        "📄  Choose a PDF to summarise",
                        file_types=[".pdf"],
                        file_count="single",
                        variant="primary",
                        size="lg",
                    )
                    status_md = gr.Markdown(pill("Idle"))
                with gr.Group(elem_id="summary-card"):
                    gr.Markdown("#### Summary")
                    summary_output = gr.Markdown(
                        value="_Your summary will appear here once a PDF is processed._",
                        line_breaks=True,
                    )
            with gr.Column(scale=4, min_width=320):
                with gr.Group(elem_id="history-card"):
                    gr.Markdown("#### Recent documents")
                    history_table = gr.Dataframe(
                        headers=["File", "When", "Summary (preview)"],
                        datatype=["str", "str", "str"],
                        column_count=(3, "fixed"),
                        interactive=False,
                        wrap=True,
                        value=[],
                        show_label=False,
                    )

        upload_btn.upload(
            summarize,
            inputs=upload_btn,
            outputs=[summary_output, status_md, history_table],
            show_progress="minimal",
        )
        demo.load(fetch_history, outputs=history_table, show_progress="minimal")

    demo.queue(default_concurrency_limit=4)
    return demo
