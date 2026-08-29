import psycopg
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, EmailStr,Field
from app.db.database import get_connection
from app.auth.security import hash_password, verify_password, create_access_token
from app.auth.dependencies import get_current_user_id




router = APIRouter(prefix="/auth", tags = ["Authentication"])

class RegisterRequest(BaseModel):
    name: str = Field(min_length=2)
    email: EmailStr
    password: str = Field(min_length=5)

class LoginRequest(BaseModel):
    email: EmailStr
    password: str
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"



@router.post("/register")
def register(data: RegisterRequest):
    password_hash = hash_password(data.password)

    try:

        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(
                """
                INSERT INTO users (name, email, password_hash)
                VALUES(%s, %s, %s)
                RETURNING name, id, email, created_at;
                """,
                (data.name, data.email, password_hash)
                )
                user = cursor.fetchone()
    except psycopg.errors.UniqueViolation:
        raise HTTPException(
            status_code = 409,
            detail="Email already registred"
        )
    return {
        "name": user[0],
        "id": user[1],
        "email": user[2],
        "created_at": user[3]
    }


@router.post("/login", response_model = TokenResponse)
def login(data: LoginRequest):

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, password_hash
                FROM users
                WHERE email = %s;

                   """,
                   (data.email,)
            )
            user = cursor.fetchone()
    if not user:
        raise HTTPException(
            status_code = 401,
            detail = "Invalid email or password"
        )  
    user_id, password_hash = user

    if not verify_password(data.password, password_hash)    :
        raise HTTPException(
            status_code = 401,
            detail = "Invalid email or password"
        )  
    access_token = create_access_token(user_id)

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

@router.get("/me")
def get_me(user_id: int = Depends(get_current_user_id)):

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT id, name, email, created_at
                FROM users
                WHERE id = %s;
                """,
                (user_id,)
            )

            user = cursor.fetchone()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return {
        "id": user[0],
        "name": user[1],
        "email": user[2],
        "created_at": user[3]
    }