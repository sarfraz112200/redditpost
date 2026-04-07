from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import FileResponse
import shutil
import os
import subprocess
import time

app = FastAPI()

BASE_DIR = "runs"
os.makedirs(BASE_DIR, exist_ok=True)

@app.get("/")
def home():
    return FileResponse("index.html")

@app.post("/start")
async def start_process(
    subreddits: UploadFile = File(...),
    imgur_config: UploadFile = File(None),
    output_folder: str = Form(...)
):
    run_id = str(int(time.time()))
    run_path = os.path.join(BASE_DIR, run_id)

    os.makedirs(run_path, exist_ok=True)

    # save subreddit file
    sub_path = os.path.join(run_path, "subreddits.txt")
    with open(sub_path, "wb") as f:
        shutil.copyfileobj(subreddits.file, f)

    # save imgur config
    imgur_path = None
    if imgur_config:
        imgur_path = os.path.join(run_path, "imgur_config.xlsx")
        with open(imgur_path, "wb") as f:
            shutil.copyfileobj(imgur_config.file, f)

    # run script
    cmd = ["python3", "main_script.py", sub_path, output_folder]

    if imgur_path:
        cmd.append(imgur_path)

    subprocess.Popen(cmd)

    return {"status": "started", "run_id": run_id}