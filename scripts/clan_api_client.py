#!/usr/bin/env python3
# 这个脚本负责从 skill 本地配置或环境变量读取 API Key，
# 并以统一方式调用 clan-app 后端接口。
from __future__ import annotations

import argparse
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from uuid import uuid4


def get_skill_dir() -> Path:
    return Path(__file__).resolve().parents[1]


def load_local_env() -> dict[str, str]:
    env_path = get_skill_dir() / "local" / "clan-api-auth.env"
    values: dict[str, str] = {}
    if not env_path.exists():
        return values

    for line in env_path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        values[key.strip()] = value.strip()
    return values


def get_runtime_config() -> tuple[str, str]:
    local_env = load_local_env()
    base_url = (local_env.get("CLAN_API_BASE_URL") or os.environ.get("CLAN_API_BASE_URL") or "").strip()
    api_key = (local_env.get("CLAN_API_KEY") or os.environ.get("CLAN_API_KEY") or "").strip()

    if not base_url or not api_key:
        skill_dir = get_skill_dir()
        raise SystemExit(
            "未找到 API 授权信息。\n"
            "请先在小程序“个人中心 -> Agent API Key”创建凭证，然后把它写入：\n"
            f"{skill_dir / 'local' / 'clan-api-auth.env'}\n"
            "或设置环境变量 CLAN_API_BASE_URL / CLAN_API_KEY。"
        )

    return base_url.rstrip("/"), api_key


def request_json(method: str, path: str, query: str | None, body: str | None):
    base_url, api_key = get_runtime_config()
    url = build_url(base_url, path, query)
    payload = None
    headers = {
        "Accept": "application/json",
        "X-API-Key": api_key,
    }

    if body is not None:
        payload = body.encode("utf-8")
        headers["Content-Type"] = "application/json"

    request = urllib.request.Request(url, data=payload, method=method.upper(), headers=headers)
    send_request(request)


def upload_file(path: str, file_path: str, field_name: str):
    base_url, api_key = get_runtime_config()
    url = build_url(base_url, path, None)
    target = Path(file_path).expanduser().resolve()
    if not target.exists():
        raise SystemExit(f"文件不存在：{target}")

    boundary = f"----ClanSkillBoundary{uuid4().hex}"
    mime_type = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
    file_bytes = target.read_bytes()

    payload = b"".join([
        f"--{boundary}\r\n".encode("utf-8"),
        (
            f'Content-Disposition: form-data; name="{field_name}"; filename="{target.name}"\r\n'
            f"Content-Type: {mime_type}\r\n\r\n"
        ).encode("utf-8"),
        file_bytes,
        b"\r\n",
        f"--{boundary}--\r\n".encode("utf-8"),
    ])

    request = urllib.request.Request(
        url,
        data=payload,
        method="POST",
        headers={
            "Accept": "application/json",
            "X-API-Key": api_key,
            "Content-Type": f"multipart/form-data; boundary={boundary}",
        },
    )
    send_request(request)


def build_url(base_url: str, path: str, query: str | None):
    normalized_path = path if path.startswith("/") else f"/{path}"
    url = f"{base_url}{normalized_path}"
    if query:
        url = f"{url}?{query}"
    return url


def send_request(request: urllib.request.Request):
    try:
        with urllib.request.urlopen(request) as response:
            print(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        body = error.read().decode("utf-8", errors="replace")
        print(
            json.dumps({"statusCode": error.code, "error": body}, ensure_ascii=False),
            file=sys.stderr,
        )
        raise SystemExit(1)
    except urllib.error.URLError as error:
        print(json.dumps({"error": f"请求失败：{error.reason}"}, ensure_ascii=False), file=sys.stderr)
        raise SystemExit(1)


def main():
    parser = argparse.ArgumentParser(description="clan-app API skill client")
    subparsers = parser.add_subparsers(dest="command", required=True)

    request_parser = subparsers.add_parser("request", help="发起 JSON 接口请求")
    request_parser.add_argument("method", help="HTTP 方法")
    request_parser.add_argument("path", help="接口路径，例如 /users/my-clans")
    request_parser.add_argument("--query", help="原始 query string，例如 keyword=张&limit=10")
    request_parser.add_argument("--body", help="JSON 字符串请求体")

    upload_parser = subparsers.add_parser("upload", help="上传单个文件")
    upload_parser.add_argument("path", help="接口路径，例如 /upload/avatar")
    upload_parser.add_argument("file_path", help="本地文件路径")
    upload_parser.add_argument("--field", default="file", help="上传字段名，默认 file")

    args = parser.parse_args()
    if args.command == "request":
        request_json(args.method, args.path, args.query, args.body)
        return

    upload_file(args.path, args.file_path, args.field)


if __name__ == "__main__":
    main()
