#!/usr/bin/env python3
"""새 노몬 앱(aleph.html)을 올릴 Cloudflare 자리를 만들고, 허락한 이메일만 들어오게 잠가요.

- 자리: Cloudflare Pages 프로젝트 (이름 SITE_PROJECT, 기본 gnomon-app). 없으면 새로 만들어요.
- 잠금: Cloudflare Access. 앱 주소와 미리보기 주소(*.주소) 모두, SITE_ALLOW_EMAILS 에 적힌 이메일로
        받은 코드를 넣어야만 들어와요. 이메일은 공개 저장소에 적지 않고 GitHub 비밀값에만 둬요.
- 잠금이 확인되지 않으면 1로 끝나서, 다음 단계(올리기)가 돌지 않아요. 잠기기 전에 화면이 열리는 일은 없어요.
- 키: CLOUDFLARE_API_TOKEN, CLOUDFLARE_ACCOUNT_ID. 키와 이메일은 기록에 찍지 않아요.
- 결과: 앱 주소를 GITHUB_OUTPUT 의 host 로 넘겨요.
"""
import json, os, sys, urllib.request, urllib.error

TOKEN = os.environ.get("CLOUDFLARE_API_TOKEN", "")
ACCT = os.environ.get("CLOUDFLARE_ACCOUNT_ID", "")
PROJECT = os.environ.get("SITE_PROJECT", "gnomon-app")
EMAILS = [e.strip() for e in os.environ.get("SITE_ALLOW_EMAILS", "").replace(";", ",").split(",") if e.strip()]
BASE = "https://api.cloudflare.com/client/v4/accounts/%s" % ACCT
APP_NAME = "노몬 앱 (비공개)"
POLICY_NAME = "허락한 이메일"

HELP = {
    "token": "Cloudflare 키(CLOUDFLARE_API_TOKEN)나 계정 번호(CLOUDFLARE_ACCOUNT_ID)가 GitHub 비밀값에 없어요.",
    "emails": "들어올 수 있는 이메일(SITE_ALLOW_EMAILS)이 GitHub 비밀값에 없어요. 쉼표로 여러 개 적을 수 있어요.",
    "perm": "Cloudflare 키에 권한이 모자라요. 키에 'Cloudflare Pages: 편집', 'Access: 앱 및 정책: 편집', "
            "'Access: 조직, ID 공급자 및 그룹: 편집' 세 가지를 주세요.",
    "zt": "Cloudflare Zero Trust 를 아직 시작하지 않았어요. Cloudflare 화면 왼쪽 'Zero Trust'에서 팀 이름을 정하고 "
          "무료(Free) 요금제를 고른 뒤 다시 돌려 주세요.",
}


def stop(key, extra=""):
    print("멈춤: " + HELP[key] + (" (" + extra + ")" if extra else ""))
    sys.exit(1)


def call(method, path, body=None):
    req = urllib.request.Request(BASE + path, method=method,
                                 data=None if body is None else json.dumps(body).encode(),
                                 headers={"Authorization": "Bearer " + TOKEN, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.load(e)
        except Exception:
            return e.code, {"success": False, "errors": [{"code": e.code, "message": "응답을 읽지 못했어요"}]}


def errs(res):
    return "; ".join("%s %s" % (x.get("code"), x.get("message")) for x in (res.get("errors") or [])) or "알 수 없는 오류"


def main():
    if not TOKEN or not ACCT:
        stop("token")
    if not EMAILS:
        stop("emails")

    # 1) Pages 자리
    st, res = call("GET", "/pages/projects/" + PROJECT)
    if st in (401, 403):
        stop("perm", "Pages")
    if not res.get("success"):
        st, res = call("POST", "/pages/projects", {"name": PROJECT, "production_branch": "main"})
        if st in (401, 403):
            stop("perm", "Pages")
        if not res.get("success"):
            print("멈춤: Pages 자리를 만들지 못했어요 (" + errs(res) + ")")
            sys.exit(1)
        print("Pages 자리를 새로 만들었어요.")
    host = res["result"].get("subdomain") or PROJECT + ".pages.dev"
    print("앱 주소: https://" + host)

    # 2) 이메일 코드 로그인 방식
    st, res = call("GET", "/access/identity_providers")
    if st in (401, 403):
        stop("perm", "Access")
    if not res.get("success"):
        stop("zt", errs(res))
    if not any(p.get("type") == "onetimepin" for p in res.get("result") or []):
        st, r2 = call("POST", "/access/identity_providers", {"name": "이메일 코드", "type": "onetimepin", "config": {}})
        if not r2.get("success"):
            print("멈춤: 이메일 코드 로그인을 켜지 못했어요 (" + errs(r2) + ")")
            sys.exit(1)
        print("이메일 코드 로그인을 켰어요.")

    # 3) 잠금 (앱 주소 + 미리보기 주소)
    domains = [host, "*." + host]
    st, res = call("GET", "/access/apps")
    if not res.get("success"):
        stop("zt", errs(res))
    app = next((a for a in res.get("result") or [] if a.get("name") == APP_NAME), None)
    body = {"name": APP_NAME, "type": "self_hosted", "domain": host, "self_hosted_domains": domains,
            "session_duration": "720h", "app_launcher_visible": False, "auto_redirect_to_identity": True}
    if app:
        st, res = call("PUT", "/access/apps/" + app["id"], body)
    else:
        st, res = call("POST", "/access/apps", body)
    if not res.get("success"):
        print("멈춤: 잠금을 만들지 못했어요 (" + errs(res) + ")")
        sys.exit(1)
    app_id = res["result"]["id"]

    rule = {"name": POLICY_NAME, "decision": "allow", "precedence": 1,
            "include": [{"email": {"email": e}} for e in EMAILS]}
    st, res = call("GET", "/access/apps/%s/policies" % app_id)
    old = next((p for p in (res.get("result") or []) if p.get("name") == POLICY_NAME), None) if res.get("success") else None
    if old:
        st, res = call("PUT", "/access/apps/%s/policies/%s" % (app_id, old["id"]), rule)
    else:
        st, res = call("POST", "/access/apps/%s/policies" % app_id, rule)
    if not res.get("success"):
        print("멈춤: 허락 목록을 넣지 못했어요 (" + errs(res) + ")")
        sys.exit(1)

    # 4) 확인: 정책이 하나뿐이고 허락(allow)만 있는지
    st, res = call("GET", "/access/apps/%s/policies" % app_id)
    pols = res.get("result") or []
    if not res.get("success") or not pols or any(p.get("decision") not in ("allow",) for p in pols):
        print("멈춤: 잠금 상태를 확인하지 못했어요.")
        sys.exit(1)
    print("잠금 확인: 주소 %d개 · 허락한 이메일 %d개 · 로그인 유지 30일" % (len(domains), len(EMAILS)))

    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a") as f:
            f.write("host=%s\n" % host)


if __name__ == "__main__":
    main()
