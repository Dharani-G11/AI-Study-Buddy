from app.security import (
    create_access_token,
    verify_access_token
)

token = create_access_token(user_id=1)

user_id = verify_access_token(token)

print("Verified user ID:", user_id)