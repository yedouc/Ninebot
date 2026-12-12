import os, time, json, sys
import requests

def env(name, default=""):
    return os.environ.get(name, default).strip()

device_id = env("NINEBOT_DEVICE_ID")
auth = env("NINEBOT_AUTHORIZATION")
if auth.lower().startswith("bearer "):
    auth = auth[7:].strip()
ua = env("NINEBOT_UA", "Mozilla/5.0 (iPhone; CPU iPhone OS 18_7 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 Segway v6 C 610143873")
uid = env("NINEBOT_UID")
x_app_id = env("NINEBOT_X_APP_ID")
client_ver = env("NINEBOT_CLIENT_VER", "610143873")

def headers():
    return {
        "Referer": "https://h5-bj.ninebot.com/",
        "Language": "zh",
        "X-App-Id": x_app_id,
        "User-Agent": ua,
        "Client-Ver": client_ver,
        "Sec-Fetch-Mode": "cors",
        "Service-Time": str(int(time.time()*1000)),
        "Origin": "https://h5-bj.ninebot.com",
        "Sec-Fetch-Dest": "empty",
        "Business-Type": "2",
        "sys_language": "zh",
        "Sec-Fetch-Site": "same-site",
        "Platform": "h5",
        "Connection": "keep-alive",
        "UID": uid,
        "Authorization": auth,
        "Accept-Language": "zh-CN,zh-Hans;q=0.9",
        "Accept": "application/json, text/plain, */*",
        "Content-Type": "application/json",
        "Accept-Encoding": "gzip, deflate, br",
        "RegionX": "bj",
    }

def request(method, url, body=None):
    for attempt in range(1, 4):
        try:
            resp = requests.request(method, url, headers=headers(), json=body, timeout=30)
            print(method, url, resp.status_code, resp.text[:1000], flush=True)
            return resp.json()
        except Exception as e:
            print(f"attempt {attempt} failed: {e}", flush=True)
            if attempt == 3:
                return {"code": -1, "msg": str(e)}
            time.sleep(2)

def main():
    if not device_id or not auth:
        print("missing NINEBOT_DEVICE_ID or NINEBOT_AUTHORIZATION")
        sys.exit(1)
    status = request("GET", f"https://cn-cbu-gateway.ninebot.com/portal/api/user-sign/v2/status?t={int(time.time()*1000)}")
    if status.get("code") != 0:
        print("验证失败:", status.get("msg"))
        return
    data = status.get("data") or {}
    print("连续签到天数:", data.get("consecutiveDays"))
    print("今日签到状态:", "已签到" if data.get("currentSignStatus") == 1 else "未签到")
    if data.get("currentSignStatus") == 1:
        return
    sign = request("POST", "https://cn-cbu-gateway.ninebot.com/portal/api/user-sign/v2/sign", {"deviceId": device_id})
    print("签到结果:", sign.get("code"), sign.get("msg"))

if __name__ == "__main__":
    main()
