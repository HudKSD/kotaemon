import os

from theflow.settings import settings as flowsettings

KH_APP_DATA_DIR = getattr(flowsettings, "KH_APP_DATA_DIR", ".")
KH_GRADIO_SHARE = getattr(flowsettings, "KH_GRADIO_SHARE", False)
GRADIO_TEMP_DIR = os.getenv("GRADIO_TEMP_DIR", None)


def _as_bool(value: str | None, default: bool) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


# override GRADIO_TEMP_DIR if it's not set
if GRADIO_TEMP_DIR is None:
    GRADIO_TEMP_DIR = os.path.join(KH_APP_DATA_DIR, "gradio_tmp")
    os.environ["GRADIO_TEMP_DIR"] = GRADIO_TEMP_DIR

from ktem.main import App  # noqa

app = App()
demo = app.make()

# Development launcher defaults (python app.py).
# For production, prefer using `python -m uvicorn ui_server:app`.
demo.queue(
    default_concurrency_limit=int(os.getenv("KH_GRADIO_CONCURRENCY_LIMIT", "8")),
    max_size=int(os.getenv("KH_GRADIO_MAX_QUEUE_SIZE", "128")),
).launch(
    favicon_path=app._favicon,
    inbrowser=_as_bool(os.getenv("KH_GRADIO_INBROWSER"), True),
    allowed_paths=[
        "libs/ktem/ktem/assets",
        GRADIO_TEMP_DIR,
    ],
    share=KH_GRADIO_SHARE,
    server_name=os.getenv("KH_GRADIO_SERVER_NAME", "127.0.0.1"),
    server_port=int(os.getenv("KH_GRADIO_SERVER_PORT", "7860")),
    show_api=_as_bool(os.getenv("KH_GRADIO_SHOW_API"), False),
)
