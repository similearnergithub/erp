from authlib.integrations.starlette_client import OAuth
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import JSONResponse, RedirectResponse
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.database import get_db
from app.models.user import User
from app.schemas.auth import TokenResponse
from app.services.auth_service import create_access_token


router = APIRouter(prefix="/auth", tags=["auth"])

oauth = OAuth()
oauth.register(
    name="github",
    client_id=settings.github_client_id,
    client_secret=settings.github_client_secret,
    access_token_url="https://github.com/login/oauth/access_token",
    authorize_url="https://github.com/login/oauth/authorize",
    api_base_url="https://api.github.com/",
    client_kwargs={"scope": "read:user user:email"},
)


def _upsert_user(db: Session, oauth_provider: str, oauth_sub: str, email: str, full_name: str | None) -> User:
    user = db.query(User).filter(User.email == email).first()
    if not user:
        user = User(oauth_provider=oauth_provider, oauth_sub=oauth_sub, email=email, full_name=full_name)
        db.add(user)
    else:
        user.oauth_provider = oauth_provider
        user.oauth_sub = oauth_sub
        user.full_name = full_name
    db.commit()
    return user


@router.get("/login")
async def login(request: Request):
    if not settings.github_client_id or not settings.github_client_secret:
        raise HTTPException(status_code=500, detail="GitHub OAuth is not configured")
    redirect_uri = settings.oauth_redirect_uri
    return await oauth.github.authorize_redirect(request, redirect_uri)


@router.get("/callback")
async def auth_callback(request: Request, db: Session = Depends(get_db)):
    try:
        token = await oauth.github.authorize_access_token(request)
        resp = await oauth.github.get("user", token=token)
        profile = resp.json()
    except Exception as exc:
        raise HTTPException(status_code=401, detail=f"OAuth authentication failed: {exc}") from exc

    email = profile.get("email")
    if not email:
        emails_resp = await oauth.github.get("user/emails", token=token)
        emails = emails_resp.json()
        primary = next((item for item in emails if item.get("primary")), None)
        if primary:
            email = primary.get("email")

    if not email:
        raise HTTPException(status_code=400, detail="Unable to fetch user email from provider")

    oauth_sub = str(profile.get("id"))
    full_name = profile.get("name") or profile.get("login")

    _upsert_user(db, "github", oauth_sub, email, full_name)

    jwt_token = create_access_token(email)
    frontend_redirect = RedirectResponse(url="/")
    frontend_redirect.set_cookie("access_token", jwt_token, httponly=False, samesite="lax")
    return frontend_redirect


@router.get("/dev-login")
def dev_login(db: Session = Depends(get_db)):
    if settings.app_env.lower() != "dev":
        raise HTTPException(status_code=404, detail="Not found")

    email = "dev-user@local.erp"
    _upsert_user(db, "local", "dev-user", email, "Local Dev User")

    jwt_token = create_access_token(email)
    frontend_redirect = RedirectResponse(url="/")
    frontend_redirect.set_cookie("access_token", jwt_token, httponly=False, samesite="lax")
    return frontend_redirect


@router.get("/token", response_model=TokenResponse)
def get_token_from_cookie(request: Request):
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=401, detail="No active session")
    return TokenResponse(access_token=token)


@router.post("/logout")
def logout():
    response = JSONResponse({"message": "Logged out"})
    response.delete_cookie("access_token")
    return response
