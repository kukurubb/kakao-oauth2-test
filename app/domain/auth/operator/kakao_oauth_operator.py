import httpx
import os
from dotenv import load_dotenv

load_dotenv(dotenv_path="../.env", verbose=True)

client = httpx.Client()

def get_kakao_auth_url() -> str:
    """사용자가 카카오 로그인 페이지로 이동할 URL을 생성합니다."""
    KAKAO_AUTHORIZATION_URL = os.getenv("KAKAO_AUTHORIZATION_URL")
    KAKAO_CLIENT_ID = os.getenv("KAKAO_CLIENT_ID")
    KAKAO_REDIRECT_URI = os.getenv("KAKAO_REDIRECT_URI")
    scope_string = os.getenv("KAKAO_USER_SCOPES")

    return (
        f"{KAKAO_AUTHORIZATION_URL}?"
        f"client_id={KAKAO_CLIENT_ID}&"
        f"redirect_uri={KAKAO_REDIRECT_URI}&"
        f"response_type=code&"
        f"scope={scope_string}"
    )

def get_kakao_token(code: str) -> dict:
    """인가 코드(Authorization Code)를 사용하여 Access Token을 발급받습니다."""
    KAKAO_CLIENT_ID = os.getenv("KAKAO_CLIENT_ID")
    KAKAO_REDIRECT_URI = os.getenv("KAKAO_REDIRECT_URI")
    KAKAO_TOKEN_URL = os.getenv("KAKAO_TOKEN_URL")

    data = {
        "grant_type": "authorization_code",
        "client_id": KAKAO_CLIENT_ID,
        "redirect_uri": KAKAO_REDIRECT_URI,
        "code": code,
    }
    
    try:
        response = client.post(KAKAO_TOKEN_URL, data=data)
        response.raise_for_status()  # HTTP 오류 발생 시 예외 발생
        return response.json()
    except httpx.HTTPStatusError as e:
        print(f"Token 발급 실패: {e.response.text}")
        raise
    except Exception as e:
        print(f"Token 발급 중 예기치 않은 오류 발생: {e}")
        raise

def get_kakao_user_info(access_token: str) -> dict:
    """발급받은 Access Token을 사용하여 카카오 사용자 정보를 조회합니다."""
    KAKAO_USER_INFO_URL = os.getenv("KAKAO_USER_INFO_URL")

    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    try:
        response = client.get(KAKAO_USER_INFO_URL, headers=headers)
        response.raise_for_status()
        return response.json()
    except httpx.HTTPStatusError as e:
        print(f"사용자 정보 조회 실패: {e.response.text}")
        raise
    except Exception as e:
        print(f"사용자 정보 조회 중 예기치 않은 오류 발생: {e}")
        raise

def handle_kakao_oauth_callback(code: str):
    """
    전체 카카오 OAuth2 인증 및 사용자 정보 처리 흐름을 관리합니다.
    """
    try:
        # 1. 인가 코드로 Access Token 발급
        token_data = get_kakao_token(code)
        access_token = token_data.get("access_token")

        if not access_token:
            print("Access Token 발급에 실패했습니다.")
            return None
        
        # 2. Access Token으로 사용자 정보 조회
        user_info = get_kakao_user_info(access_token)
        print(user_info)


    except Exception as e:
        print(f"🔴 OAuth 처리 중 치명적인 오류 발생: {e}")
        return None