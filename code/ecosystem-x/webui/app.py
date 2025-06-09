from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
import yaml
import os

app = FastAPI(title="Ecosystem X Web UI + API")

CONFIG_PATH = "/app/config/ri_config.yaml"
scripts = []

# Mount static and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

class Script(BaseModel):
    name: str
    script_body: str

@app.get("/", response_class=HTMLResponse)
def read_index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/scripts")
def get_scripts():
    return scripts

@app.post("/scripts")
def save_script(script: Script):
    scripts.append(script.dict())
    return {"status": "saved"}

@app.get("/config")
def get_config():
    try:
        with open(CONFIG_PATH) as f:
            config = yaml.safe_load(f)
        return config
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
