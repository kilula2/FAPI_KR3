from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import HTTPBasic, HTTPBasicCredentials

app = FastAPI()
security = HTTPBasic()

fake_user = {"username": "admin", "password": "secret"}

@app.get("/login")
def login(credentials: HTTPBasicCredentials = Depends(security)):
    if credentials.username != fake_user["username"] or credentials.password != fake_user["password"]:
        raise HTTPException(
            status_code=401,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Basic"}
        )
    return {"message": "You got my secret, welcome"}