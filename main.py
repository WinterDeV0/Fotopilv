import os
from fastapi import FastAPI, Request, UploadFile, File
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import json

app = FastAPI()

# Render Disk mount path (väga oluline!)
UPLOAD_DIR = "/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Template süsteem
templates = Jinja2Templates(directory="templates")

# Staatilised failid (pildid)
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")


# Avaleht
@app.get("/")
async def home(request: Request):
    try:
        files = sorted(os.listdir(UPLOAD_DIR))
    except Exception:
        files = []

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "files": files,
            "files_json": json.dumps(files)
        }
    )


# Pildi üleslaadimine
@app.post("/upload")
async def upload_image(file: UploadFile = File(...)):
    filename = file.filename.replace(" ", "_")
    save_path = os.path.join(UPLOAD_DIR, filename)

    with open(save_path, "wb") as f:
        f.write(await file.read())

    return RedirectResponse("/", status_code=303)
