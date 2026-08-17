import jwt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2AuthorizationCodeBearer
from jwt import PyJWKClient

from app.infrastructure.config import get_settings

settings = get_settings()
oauth2 = OAuth2AuthorizationCodeBearer(
    authorizationUrl=f"{settings.oidc_issuer}/protocol/openid-connect/auth" if settings.oidc_issuer else "/auth",
    tokenUrl=f"{settings.oidc_issuer}/protocol/openid-connect/token" if settings.oidc_issuer else "/token",
)

async def require_user(token: str = Depends(oauth2)) -> dict:
    if not settings.oidc_issuer:
        raise HTTPException(status_code=503, detail="OIDC is not configured")
    try:
        jwks = PyJWKClient(f"{settings.oidc_issuer}/protocol/openid-connect/certs")
        key = jwks.get_signing_key_from_jwt(token).key
        return jwt.decode(token, key, algorithms=["RS256"], audience=settings.oidc_audience, issuer=settings.oidc_issuer)
    except Exception as error:
        raise HTTPException(status_code=401, detail="Invalid access token") from error
