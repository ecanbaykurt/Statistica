from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import OAuth2PasswordRequestForm

from app.core.security import create_access_token

router = APIRouter()


@router.post("/token")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    # Demo only: accept any username/password and use username as user_id
    if not form_data.username:
        raise HTTPException(status_code=400, detail="Username required")
    token = create_access_token(subject=form_data.username)
    return {"access_token": token, "token_type": "bearer", "user_id": form_data.username}
