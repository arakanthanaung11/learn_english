"""Auth API exceptions (Day 6).

Rendered by the Day 4 core exception handler into the established
envelope: {"error": {"code": ..., "message": ..., "details": {}}}.
Messages are deliberately generic where revealing more would leak
account existence or token state.
"""

from rest_framework import status
from rest_framework.exceptions import APIException


class InvalidCredentials(APIException):
    status_code = status.HTTP_401_UNAUTHORIZED
    default_detail = "Email or password is incorrect."
    default_code = "invalid_credentials"


class AccountNotActive(APIException):
    status_code = status.HTTP_403_FORBIDDEN
    default_detail = (
        "This account is not active. Verify your email if you just "
        "registered, or contact support."
    )
    default_code = "account_not_active"


class InvalidToken(APIException):
    status_code = status.HTTP_401_UNAUTHORIZED
    default_detail = "This token is invalid or has expired. Sign in again."
    default_code = "invalid_token"


class TokenReuseDetected(APIException):
    status_code = status.HTTP_401_UNAUTHORIZED
    default_detail = (
        "This session has been revoked for security reasons. "
        "Sign in again."
    )
    default_code = "token_reuse_detected"


class InvalidPasswordResetToken(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = (
        "This password reset link is invalid or has expired. "
        "Request a new one."
    )
    default_code = "invalid_password_reset_token"


class InvalidEmailVerificationToken(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = (
        "This email verification link is invalid or has expired. "
        "Request a new one."
    )
    default_code = "invalid_email_verification_token"


class EmailAlreadyVerified(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "This email address has already been verified."
    default_code = "email_already_verified"
