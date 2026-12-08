"""매월 1회: 인스타그램 장기 토큰을 갱신한다.

GH_PAT(저장소 Secrets 쓰기 권한이 있는 GitHub 토큰)가 있으면 IG_TOKEN Secret 을 자동 교체하고,
없으면 텔레그램으로 새 토큰 교체를 안내한다(토큰 값은 텔레그램에 보내지 않는다).
"""
import os
import subprocess

from common import env, http, tg_send


def main():
    res = http("GET", "https://graph.instagram.com/refresh_access_token",
               params={"grant_type": "ig_refresh_token", "access_token": env("IG_TOKEN", required=True)})
    new, days = res["access_token"], int(res.get("expires_in", 0)) // 86400
    if os.environ.get("GH_PAT"):
        subprocess.run(["gh", "secret", "set", "IG_TOKEN", "--repo", env("GITHUB_REPOSITORY"), "--body", new],
                       check=True, env={**os.environ, "GH_TOKEN": os.environ["GH_PAT"]})
        tg_send(f"🔑 인스타그램 토큰을 자동 갱신했어요 (유효 {days}일)")
    else:
        tg_send(f"🔑 인스타그램 토큰 갱신이 필요해요 (새 토큰 유효 {days}일).\n"
                "GH_PAT 를 등록하면 다음부터 자동으로 교체돼요. 지금은 Claude 세션에서 함께 교체해 주세요.")
    print("refreshed; expires in", days, "days")


if __name__ == "__main__":
    main()
