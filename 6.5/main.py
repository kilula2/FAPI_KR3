from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from passlib.context import CryptContext
import jwt
import secrets
from datetime import datetime, timedelta
from slowapi import Limiter
from slowapi.util import get_remote_address

app = FastAPI()
security = HTTPBearer()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
limiter = Limiter(key_func=get_remote_address, default_limits=["100/minute"])
app.state.limiter = limiter

SECRET_KEY = "mysecretkey"
ALGORITHM = "HS256"

fake_users_db = {}

class UserRegister(BaseModel):
    username: str
    password: str

class UserLogin(BaseModel):
    username: str
    password: str

def create_token(username: str):
    expire = datetime.utcnow() + timedelta(minutes=30)
    return jwt.encode({"sub": username, "exp": expire}, SECRET_KEY, algorithm=ALGORITHM)

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        return payload["sub"]
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except:
        raise HTTPException(status_code=401, detail="Invalid token")

@app.post("/register")
@limiter.limit("1/minute")
def register(request: Request, user: UserRegister):
    for u in fake_users_db.values():
        if secrets.compare_digest(u["username"], user.username):
            raise HTTPException(status_code=409, detail="User already exists")
    hashed = pwd_context.hash(user.password)
    user_id = len(fake_users_db) + 1
    fake_users_db[user_id] = {"username": user.username, "hashed_password": hashed}
    return {"message": "New user created"}

@app.post("/login")
@limiter.limit("5/minute")
def login(request: Request, user: UserLogin):
    found_user = None
    for u in fake_users_db.values():
        if secrets.compare_digest(u["username"], user.username):
            found_user = u
            break
    if not found_user:
        raise HTTPException(status_code=404, detail="User not found")
    if not pwd_context.verify(user.password, found_user["hashed_password"]):
        raise HTTPException(status_code=401, detail="Authorization failed")
    token = create_token(found_user["username"])
    return {"access_token": token, "token_type": "bearer"}

@app.get("/protected_resource")
def protected_resource(username: str = Depends(verify_token)):
    return {"message": "Access granted"}