from fastapi import FastAPI, Request, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import os

app = FastAPI()

# Lubatud IP-d
ALLOWED_IPS = ["127.0.0.1"]

# Piltide kaust
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Template süsteem
templates = Jinja2Templates(directory="templates")

# Staatilised pildid
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")


# IP filter
@app.middleware("http")
async def ip_filter(request: Request, call_next):
    client_ip = request.client.host

    if client_ip not in ALLOWED_IPS:
        raise HTTPException(status_code=403, detail="Forbidden")

    return await call_next(request)


# Avaleht
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    files = os.listdir(UPLOAD_DIR)

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "files": files
        }
    )


# Pildi üleslaadimine
@app.post("/upload")
async def upload_image(file: UploadFile = File(...)):
    file_path = os.path.join(UPLOAD_DIR, file.filename)

    with open(file_path, "wb") as f:
        f.write(await file.read())

    return {
        "status": "ok",
        "filename": file.filename
    }