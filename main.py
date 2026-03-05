from fastapi import FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session
from database import SessionLocal
from fastapi.middleware.cors import CORSMiddleware
import psutil
import platform
import os

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/agents")
def get_agents():

    db: Session = SessionLocal()

    result = db.execute(text("SELECT * FROM agents WHERE  name IS NOT NULL ORDER BY CASE status WHEN 'running' THEN 1 WHEN 'stopped' THEN 2 WHEN 'unknown' THEN 3 ELSE 4 END, name;"))

    columns = result.keys()

    agents = [dict(zip(columns, row)) for row in result.fetchall()]

    db.close()

    return agents

@app.get("/agents/running")
def get_running_agents():
    db = SessionLocal()
    try:
        result = db.execute(
            text("""
                SELECT name
                FROM agents
                WHERE status = 'running'
                ORDER BY name
            """)
        )

        agents = [row[0] for row in result.fetchall()]

        return {"agents": agents}

    finally:
        db.close()

@app.get("/system")
def get_system_info():
    uptime_seconds = int(psutil.boot_time())

    return {
        "hostname": platform.node(),
        "os": platform.platform(),
        "cpu_percent": psutil.cpu_percent(interval=0.5),
        "memory_percent": psutil.virtual_memory().percent,
        "memory_used_gb": round(psutil.virtual_memory().used / (1024**3), 2),
        "memory_total_gb": round(psutil.virtual_memory().total / (1024**3), 2),
        "disk_percent": psutil.disk_usage("/").percent,
        "process_count": len(psutil.pids()),
        "python_version": platform.python_version()
    }