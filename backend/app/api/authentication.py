from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.database.database import get_db
from backend.app.database.models import User
from backend.app.core.security import hash_password, verify_password, create_access_token, decode_access_token
from backend.app.schemas.response import APIResponse, LoginRequest, TokenResponse
from backend.app.dependencies import get_current_user, HTTPAuthorizationCredentials, security
from backend.app.core.logger import logger

router = APIRouter(prefix="/api", tags=["Authentication"])


@router.post("/login", response_model=APIResponse)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == request.username).first()
    if not user or not verify_password(request.password, user.password):
        logger.warning(f"Failed login attempt for '{request.username}'")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password.",
        )

    token = create_access_token({
        "sub": str(user.id),
        "username": user.username,
        "role": user.role.value if hasattr(user.role, 'value') else user.role,
    })

    logger.info(f"User '{user.username}' logged in")
    return APIResponse(
        message="Login successful.",
        data=TokenResponse(
            access_token=token,
            user_id=user.id,
            name=user.name,
            role=user.role.value if hasattr(user.role, 'value') else user.role,
        ),
    )


@router.post("/logout", response_model=APIResponse)
def logout(current_user: dict = Depends(get_current_user)):
    logger.info(f"User '{current_user.get('username')}' logged out")
    return APIResponse(message="Logged out successfully.")


@router.post("/refresh", response_model=APIResponse)
def refresh_token(current_user: dict = Depends(get_current_user)):
    new_token = create_access_token({
        "sub": current_user.get("sub"),
        "username": current_user.get("username"),
        "role": current_user.get("role"),
    })
    return APIResponse(
        message="Token refreshed.",
        data={"access_token": new_token, "token_type": "bearer"},
    )
