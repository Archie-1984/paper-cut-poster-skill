import base64
import os
import sys
import json
import urllib.parse
from pathlib import Path

# 用法: python _upload.py <token> <owner> <repo> <root_dir>
TOKEN = sys.argv[1]
OWNER = sys.argv[2]
REPO = sys.argv[3]
ROOT = sys.argv[4]

API = "https://api.github.com"
HEADERS = {
    "Authorization": f"token {TOKEN}",
    "Accept": "application/vnd.github+json",
}

def upload_file(rel_path, content_bytes):
    """上传单个文件到仓库。"""
    path = rel_path.replace("\\", "/")
    url_path = urllib.parse.quote(path, safe="/")
    url = f"{API}/repos/{OWNER}/{REPO}/contents/{url_path}"
    data = {
        "message": f"add {path}",
        "content": base64.b64encode(content_bytes).decode("ascii"),
    }
    # 先检查是否已存在（获取 sha 以便更新）
    check = curl("GET", url)
    if isinstance(check, dict) and "sha" in check:
        data["sha"] = check["sha"]
        data["message"] = f"update {path}"
    return curl("PUT", url, data)

def curl(method, url, data=None):
    import urllib.request
    req = urllib.request.Request(url, method=method, headers=HEADERS)
    body = None
    if data is not None:
        body = json.dumps(data).encode("utf-8")
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, body) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return {"error": e.code, "msg": e.read().decode("utf-8")[:500]}

def main():
    root = Path(ROOT)
    # 排除 .git 目录和 __pycache__
    skip_dirs = {".git", "__pycache__", ".venv"}
    files = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in skip_dirs]
        for fn in filenames:
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, root)
            files.append(rel)
    files.sort()
    ok = 0
    fail = []
    for rel in files:
        full = os.path.join(root, rel)
        with open(full, "rb") as f:
            content = f.read()
        result = upload_file(rel, content)
        if "error" in result:
            fail.append((rel, result))
            print(f"  [FAIL] {rel}: {result}")
        else:
            ok += 1
            print(f"  [OK] {rel}")
    print(f"\n完成: {ok} 成功, {len(fail)} 失败")
    if fail:
        print("失败明细:")
        for rel, r in fail:
            print(f"  {rel} -> {r}")

if __name__ == "__main__":
    main()
