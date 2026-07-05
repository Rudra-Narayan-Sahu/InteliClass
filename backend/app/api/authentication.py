from fastapi import APIRouter, Depends, HTTPException, status

from backend.app.core.security import hash_password, verify_password, create_access_token
from backend.app.schemas.response import APIResponse, LoginRequest, TokenResponse
from backend.app.dependencies import get_current_user
from backend.app.database.database import get_supabase, is_supabase_available, SessionLocal
from backend.app.core.logger import logger

router = APIRouter(prefix="/api", tags=["Authentication"])


def _get_user_by_username(username: str):
    if is_supabase_available():
        sb = get_supabase()
        res = sb.table("users").select("*").eq("username", username).execute()
        return dict(res.data[0]) if res.data else None

    from backend.app.database.models import User
    db = SessionLocal()
    try:
        return db.query(User).filter(User.username == username).first()
    finally:
        db.close()


@router.post("/login", response_model=APIResponse)
def login(request: LoginRequest):
    user = _get_user_by_username(request.username)
    if not user:
        logger.warning(f"Failed login attempt for '{request.username}'")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password.",
        )

    password = user.get("password") if isinstance(user, dict) else user.password
    user_id = user.get("id") if isinstance(user, dict) else user.id
    user_name = user.get("name") if isinstance(user, dict) else user.name
    user_role = user.get("role") if isinstance(user, dict) else (user.role.value if hasattr(user.role, 'value') else user.role)

    if not verify_password(request.password, password):
        logger.warning(f"Failed login attempt for '{request.username}'")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password.",
        )

    token = create_access_token({
        "sub": str(user_id),
        "username": request.username,
        "role": user_role,
    })

    logger.info(f"User '{request.username}' logged in")
    return APIResponse(
        message="Login successful.",
        data=TokenResponse(
            access_token=token,
            user_id=user_id,
            name=user_name,
            role=user_role,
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
