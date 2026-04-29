from fastapi import FastAPI
from pyxpin.Pinterest import Pinterest
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()
pinterest = Pinterest(
    email=os.getenv("PINTEREST_EMAIL"),
    password=os.getenv("PINTEREST_PASSWORD"),
    username=os.getenv("PINTEREST_USERNAME"),
    cred_root="data",
    remove_cred_file=False
)

@app.get("/pin/{pin_id}/visual-search")
async def visual_search(pin_id: str):
    results = pinterest.visual_search(pin_data=pinterest.load_pin(pin_id=pin_id), reset_bookmark=True)
    return {
        "code": 0,
        "message": "",
        "data": results
    }

@app.get("/login")
async def login():
    pinterest.login()
    return {
        "code": 0,
        "message": "",
        "data": {}
    }