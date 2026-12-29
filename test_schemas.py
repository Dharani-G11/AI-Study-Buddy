
import pytest
from pydantic import ValidationError
from app.schemas import UserCreate


def test_user_create_with_valid_email():
    user = UserCreate(
        email="student@example.com",
        password="mypassword123"
    )

    assert user.email == "student@example.com"


def test_user_create_with_invalid_email():
    with pytest.raises(ValidationError):
        UserCreate(
            email="wrong-email",
            password="mypassword123"
        )
