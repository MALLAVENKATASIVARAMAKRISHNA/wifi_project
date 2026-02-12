from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from database import SessionLocal, WifiConfig

app = FastAPI()
templates = Jinja2Templates(directory="templates")

@app.get("/")
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/status")
def get_status():
    db = SessionLocal()
    config = db.query(WifiConfig).first()
    db.close()
    if not config:
        return {"ssid": "Not Set", "password": "none"}
    return {"ssid": config.ssid, "password": config.password}

@app.post("/set-ssid")
def set_ssid(name: str):
    db = SessionLocal()
    config = db.query(WifiConfig).first()
    if not config:
        config = WifiConfig(ssid=name)
        db.add(config)
    else:
        config.ssid = name
    db.commit()
    db.close()
    return {"status": "success"}