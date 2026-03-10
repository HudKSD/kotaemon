"""ASGI entrypoint for production deployment.

Run with:
    python -m uvicorn ui_server:app --host 0.0.0.0 --port 7860 --workers 2
"""

import os

import gradio as gr
from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from theflow.settings import settings as flowsettings

KH_APP_DATA_DIR = getattr(flowsettings, "KH_APP_DATA_DIR", ".")
GRADIO_TEMP_DIR = os.getenv("GRADIO_TEMP_DIR", None)
KH_UI_PATH = os.getenv("KH_UI_PATH", "/")


if GRADIO_TEMP_DIR is None:
    GRADIO_TEMP_DIR = os.path.join(KH_APP_DATA_DIR, "gradio_tmp")
    os.environ["GRADIO_TEMP_DIR"] = GRADIO_TEMP_DIR

from ktem.main import App  # noqa


gradio_app = App()
demo = gradio_app.make()

base_app = FastAPI()


@base_app.get("/healthz", include_in_schema=False)
def healthz() -> JSONResponse:
    return JSONResponse({"status": "ok"})


@base_app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    return FileResponse(gradio_app._favicon)


app = gr.mount_gradio_app(
    base_app,
    demo,
    path=KH_UI_PATH,
    allowed_paths=[
        "libs/ktem/ktem/assets",
        GRADIO_TEMP_DIR,
    ],
)
