"""
User request schemas
"""
from typing import Annotated

from pydantic import (
    AfterValidator,
    BaseModel,
    EmailStr,
    Field,
    SecretStr,
    StringConstraints,
    ValidationInfo,
    field_validator,
)

PASSWORD_MIN_LENGTH = 8
BCRYPT_MAX_BYTES = 72


def check_password_rules(password:SecretStr) -> SecretStr:
    """Password length rules, bcrypt only accepts passwords up to 72 bytes"""
    password_text = password.get_secret_value()
    if len(password_text) < PASSWORD_MIN_LENGTH:
        raise ValueError(f"password must be at least {PASSWORD_MIN_LENGTH} characters")
    if len(password_text.encode("utf-8")) > BCRYPT_MAX_BYTES:
        raise ValueError(f"password must be at most {BCRYPT_MAX_BYTES} bytes")
    return password


def check_passwords_match(
    confirm_password:SecretStr, info:ValidationInfo, password_field:str
) -> SecretStr:
    """Compare confirm_password with the password field"""
    password = info.data.get(password_field)
    # password already failed its own validation, its error is reported instead
    if password is None:
        return confirm_password
    if password.get_secret_value() != confirm_password.get_secret_value():
        raise ValueError("passwords do not match")
    return confirm_password


# Password rules for any new password: 8 characters minimum, 72 bytes maximum for bcrypt
NewPassword = Annotated[
    SecretStr,
    Field(description=f"at least {PASSWORD_MIN_LENGTH} characters"),
    AfterValidator(check_password_rules),
]


class UserRegistrationRequest(BaseModel):
    """
    User base registration
    """
    fullname:Annotated[str, StringConstraints(strip_whitespace=True)] = Field(
        description="fullname", min_length=1, max_length=120
    )
    email_address:EmailStr = Field(description="user email")
    password:NewPassword
    confirm_password:SecretStr

    @field_validator("confirm_password")
    @classmethod
    def check_confirm_password(cls, confirm_password:SecretStr, info:ValidationInfo) -> SecretStr:
        """password and confirm_password must be the same"""
        return check_passwords_match(confirm_password, info, password_field="password")


class UserLoginRequest(BaseModel):
    """
    User login
    """
    email_address:EmailStr
    password:SecretStr


class ForgotPasswordRequest(BaseModel):
    """
    User forgot password, sends a reset link to the email
    """
    email_address:EmailStr


class NewPasswordRequest(BaseModel):
    """Update password"""
    new_password:NewPassword
    confirm_password:SecretStr

    @field_validator("confirm_password")
    @classmethod
    def check_confirm_password(cls, confirm_password:SecretStr, info:ValidationInfo) -> SecretStr:
        """new_password and confirm_password must be the same"""
        return check_passwords_match(confirm_password, info, password_field="new_password")
