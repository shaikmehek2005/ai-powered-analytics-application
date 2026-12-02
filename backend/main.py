from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import HTMLResponse
from upload import router as upload_router
from cleaning import router as cleaning_router
from eda import router as eda_router
from assistant import router as assistant_router
import uvicorn
import webbrowser
import threading
import time
app = FastAPI(
    title="AI-Powered Analytics Application",
    description="Backend API for business data analytics",
    version="1.0.0",
    docs_url=None
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
    "http://localhost:5173",
    "http://localhost:5174"
],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(upload_router)
app.include_router(cleaning_router)
app.include_router(eda_router)
app.include_router(assistant_router)
@app.get("/docs", include_in_schema=False)
async def custom_swagger_ui():
    response = get_swagger_ui_html(
        openapi_url=app.openapi_url,
        title=app.title + " - API Documentation"
    )

    html = response.body.decode("utf-8")

    custom_css = """
    <style>
        .swagger-ui .info {
            text-align: center;
        }

        .swagger-ui .info .title {
            text-align: center;
            width: 100%;
        }

        .swagger-ui .info .description {
            text-align: center;
        }
    </style>
    """

    html = html.replace("</head>", custom_css + "</head>")

    return HTMLResponse(content=html)
@app.get("/")
def home():
    return {
        "message": "Welcome to AI-Powered Analytics Application!",
        "status": "Backend is running successfully"
    }
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "AI Analytics"
    }

def open_browser():
    time.sleep(2)
    webbrowser.open("http://127.0.0.1:8000/docs")

if __name__ == "__main__":
    threading.Thread(target=open_browser).start()

    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000
    )
 