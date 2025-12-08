from fastapi import FastAPI

from app.domain.auth.router.kakao_oauth_router import router as kakao_oauth_router

app = FastAPI(
    title="oauth2 연습",
)

app.include_router(kakao_oauth_router)