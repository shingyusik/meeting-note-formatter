"""FastAPI dependencies for authentication and settings."""

from typing import Annotated

from fastapi import Depends, Header, HTTPException, status

from mnf.config import Settings, get_settings


def verify_auth_token(
    x_auth_token: Annotated[str, Header()],
    settings: Annotated[Settings, Depends(get_settings)],
) -> str:
    """
    Verify the X-Auth-Token header matches the configured token.

    Args:
        x_auth_token: Token from request header
        settings: Application settings

    Returns:
        The verified token

    Raises:
        HTTPException: If token is invalid
    """
    if x_auth_token != settings.auth_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token",
        )
    return x_auth_token
