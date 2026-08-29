import jwt

from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.core.config import settings


security = HTTPBearer(auto_error=False)


def get_current_user_id(
     credentials: HTTPAuthorizationCredentials | None = Depends(security)
) -> int:
    if not settings.AUTH_ENABLED:
        print("Auth bypassed for local")
        return 1
    print("Authenticating")

    if credentials is None:
        raise HTTPException(
        status_code=401,
        detail="Authentication required"
    )


    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM]
        )

        user_id = payload.get("sub")

        if user_id is None:
            raise HTTPException(
                status_code=401,
                detail="Invalid token"
            )

        return int(user_id)

    except (jwt.InvalidTokenError, ValueError):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )