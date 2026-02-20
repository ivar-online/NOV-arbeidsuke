from typing import List
from fastapi import FastAPI, File, Form, UploadFile, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import uvicorn
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
from main import load_data, one_key

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")

@app.post("/uploadfile/")
async def create_upload_file(
    request: Request,
    file: UploadFile = File(...),
    content: str = Form(...),
    target_column: str = Form(...)
):
    result = load_data(file.file, target_column, content)
    return templates.TemplateResponse("response.html", {"request": request, "result": result})


@app.post("/uploadfile-key/")
async def create_upload_file(
    request: Request,
    file: UploadFile = File(...),
    keys: str = Form(...)
):
    key_list = [key for key in keys.split(",")]
    result = one_key(file.file, *key_list)
    return templates.TemplateResponse("response.html", {"request": request, "result": result})

@app.get("/styles.css")
async def main():
    return FileResponse("styles.css", media_type="text/css")

@app.get("/")
async def main(request: Request):

    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/key-search")
async def main(request: Request):

    return templates.TemplateResponse("key-search.html", {"request": request})



if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
