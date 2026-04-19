from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
import jwt
from enum import Enum
from typing import List

app = FastAPI()
security = HTTPBearer()
SECRET_KEY = "mysecretkey"
ALGORITHM = "HS256"

class Role(str, Enum):
    ADMIN = "admin"
    USER = "user"
    GUEST = "guest"

fake_users_db = {
    "admin1": {"username": "admin1", "password": "adminpass", "role": Role.ADMIN},
    "user1": {"username": "user1", "password": "userpass", "role": Role.USER},
    "guest1": {"username": "guest1", "password": "guestpass", "role": Role.GUEST},
}

def create_token(username: str):
    user = fake_users_db.get(username)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid user")
    payload = {"sub": username, "role": user["role"]}
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        return {"username": payload["sub"], "role": payload["role"]}
    except:
        raise HTTPException(status_code=401, detail="Invalid token")

def require_role(required_roles: List[Role]):
    def role_checker(current_user: dict = Depends(get_current_user)):
        if current_user["role"] not in required_roles:
            raise HTTPException(status_code=403, detail="Access denied")
        return current_user
    return role_checker

@app.post("/login")
def login(username: str, password: str):
    user = fake_users_db.get(username)
    if not user or user["password"] != password:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_token(username)
    return {"access_token": token}

@app.post("/resources")
def create_resource(current_user: dict = Depends(require_role([Role.ADMIN]))):
    return {"message": f"Resource created by {current_user['username']}"}

@app.get("/resources")
def read_resources(current_user: dict = Depends(require_role([Role.ADMIN, Role.USER, Role.GUEST]))):
    return {"message": f"Resources read by {current_user['username']}"}

@app.put("/resources/{resource_id}")
def update_resource(resource_id: int, current_user: dict = Depends(require_role([Role.ADMIN, Role.USER]))):
    return {"message": f"Resource {resource_id} updated by {current_user['username']}"}

@app.delete("/resources/{resource_id}")
def delete_resource(resource_id: int, current_user: dict = Depends(require_role([Role.ADMIN]))):
    return {"message": f"Resource {resource_id} deleted by {current_user['username']}"}

@app.get("/protected_resource")
def protected_resource(current_user: dict = Depends(require_role([Role.ADMIN, Role.USER]))):
    return {"message": f"Access granted for {current_user['username']}"}