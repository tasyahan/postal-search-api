from datetime import datetime, timedelta

from fastapi import HTTPException, status

from sqlalchemy.orm import Session

from src.auth.models import User, APIKey

from src.auth.security import (
    create_access_token,
    verify_password,
    hash_password,
    generate_secret_key
)


def create_user(
    db: Session,
    username: str,
    password: str
):
    existing_user = db.query(User).filter(
        User.username == username
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username already exists"
        )

    try:
        user = User(
            username=username,
            password=hash_password(password)
        )

        db.add(user)
        db.commit()
        db.refresh(user)

        raw_secret_key = generate_secret_key()

        api_key = APIKey(
            id_user=user.id_user,

            secret_key=hash_password(
                raw_secret_key
            ),

            expires_at=(
                datetime.utcnow() +
                timedelta(days=365)
            )
        )

        db.add(api_key)
        db.commit()

        return {
            "username": username,
            "secret_key": raw_secret_key
        }

    except HTTPException:
        raise

    except Exception as error:

        db.rollback()

        print(
            f"[create_user] Error: {error}"
        )

        raise HTTPException(
            status_code=(
                status.HTTP_500_INTERNAL_SERVER_ERROR
            ),
            detail=(
                "Failed to create user "
                "due to a server error"
            )
        )


def authenticate_user(
    db: Session,
    username: str,
    secret_key: str
):
    user = db.query(User).filter(
        User.username == username,
        User.is_active == True
    ).first()

    if not user:
        return None

    api_key = db.query(APIKey).filter(
        APIKey.id_user == user.id_user,
        APIKey.is_active == True,
        APIKey.is_revoked == False
    ).first()

    if not api_key:
        return None

    # check expired

    if (
        api_key.expires_at and
        api_key.expires_at < datetime.utcnow()
    ):
        return None

    if not verify_password(
        secret_key,
        api_key.secret_key
    ):
        return None

    api_key.last_used_at = datetime.utcnow()

    db.commit()

    token = create_access_token({
        "sub": str(user.id_user)
    })

    return token