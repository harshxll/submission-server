
import os, json, time
from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel

app = FastAPI()

TEAM_TOKENS = json.loads(os.getenv("TEAM_TOKENS_JSON", "{}"))
ADMIN_TOKEN = os.getenv("ADMIN_TOKEN", "HARSHUL1744")

SUBMISSIONS = {}   # team → {"answer":..., "timestamp":...}

class Submission(BaseModel):
    answer: str
    timestamp: float = None

class NewTeam(BaseModel):
    team_id: str
    token: str

def is_admin(team_id, token):
    return team_id == "ADMIN" and token == ADMIN_TOKEN

def is_valid_team(team_id, token):
    return team_id in TEAM_TOKENS and TEAM_TOKENS[team_id] == token


@app.get("/")
def home():
    return {"status": "submission server running"}


@app.post("/submit")
def submit(sub: Submission, team_id: str = Header(None), token: str = Header(None)):

    if team_id is None or token is None:
        raise HTTPException(401, "missing headers")

    if is_admin(team_id, token):
        raise HTTPException(403, "admin cannot submit")

    if not is_valid_team(team_id, token):
        raise HTTPException(401, "invalid credentials")

    sub.timestamp = time.time()
    SUBMISSIONS[team_id] = sub.dict()
    return {"status": "ok", "message": "submission recorded"}


@app.get("/admin/submissions")
def admin_all(team_id: str = Header(None), token: str = Header(None)):
    if not is_admin(team_id, token):
        raise HTTPException(401, "admin required")
    return {"total_submissions": len(SUBMISSIONS), "submissions": SUBMISSIONS}


@app.get("/admin/submission/{team}")
def admin_single(team: str, team_id: str = Header(None), token: str = Header(None)):
    if not is_admin(team_id, token):
        raise HTTPException(401, "admin required")
    if team not in SUBMISSIONS:
        return {"team": team, "status": "no submission yet"}
    return {"team": team, "submission": SUBMISSIONS[team]}


@app.post("/admin/reset")
def admin_reset(team_id: str = Header(None), token: str = Header(None)):
    if not is_admin(team_id, token):
        raise HTTPException(401, "admin required")
    SUBMISSIONS.clear()
    return {"status": "reset done"}


@app.post("/admin/add_team")
def admin_add(new: NewTeam, team_id: str = Header(None), token: str = Header(None)):
    if not is_admin(team_id, token):
        raise HTTPException(401, "admin required")

    TEAM_TOKENS[new.team_id] = new.token

    return {"status": "team added", "team": new.team_id, "token": new.token}


@app.get("/admin/list_teams")
def list_teams(team_id: str = Header(None), token: str = Header(None)):
    if not is_admin(team_id, token):
        raise HTTPException(401, "admin required")
    return {"total": len(TEAM_TOKENS), "teams": TEAM_TOKENS}
