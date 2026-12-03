#!/usr/bin/env python3
"""调用豆包/即梦 Seedream（火山方舟 Volcano Ark）生成或编辑图像。

首选模型 doubao-seedream-5-5（中文小字渲染好、真实感强、支持参考图生图），
与「Meme 实体化海报」玩法（大量中文小字 + 纪实照片质感 + 图生图主体替换）高度契合。

用法：
    # 文生图
    python seedream_image.py --prompt "一只猫端纸杯的海报"

    # 图生图（参考图生图，最多 10 张）
    python seedream_image.py --prompt "把主体替换成猫，保持模板排版配色" \
        --image 模板图.jpg --image 主体图.jpg

依赖：
    pip install requests

鉴权：
    通过环境变量 ARK_API_KEY 读取火山方舟 API Key，禁止明文写入。
    在火山方舟控制台（console.volcengine.com/ark）创建推理接入点后，
    模型名使用接入点 ID（ep-xxxx）或模型 ID（doubao-seedream-5-5-261028）。

费用参考（2026-11，火山方舟官方）：
    输入参考图 ¥0.05/张，输出图 ≤261万像素 ¥0.13/张，>261万像素 ¥0.23/张。
"""
import argparse
import base64
import os
import sys
from pathlib import Path

BASE_URL = "https://ark.cn-beijing.volces.com/api/v3/images/generations"
DEFAULT_MODEL = "doubao-seedream-5-5-261028"


def load_requests():
    try:
        import requests
        return requests
    except ImportError:
        print("缺少 requests 库，请先执行: pip install requests", file=sys.stderr)
        sys.exit(2)


def encode_image(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def main():
    parser = argparse.ArgumentParser(description="调用豆包 Seedream 生成/编辑图像")
    parser.add_argument("--prompt", required=True, help="提示词")
    parser.add_argument("--size", default="1024x1536", help="输出尺寸，如 1024x1536 / 1536x1024 / 2048x1024")
    parser.add_argument("--model", default=DEFAULT_MODEL, help="模型 ID 或接入点 ID")
    parser.add_argument("--image", action="append", default=[], help="参考图路径（可多次指定）")
    parser.add_argument("--output", default=None, help="输出文件路径")
    parser.add_argument("--seed", type=int, default=None, help="随机种子（可选，保证可复现）")
    args = parser.parse_args()

    api_key = os.environ.get("ARK_API_KEY")
    if not api_key:
        print("未检测到环境变量 ARK_API_KEY。请先设置：export ARK_API_KEY=\"...\"", file=sys.stderr)
        sys.exit(3)

    requests = load_requests()

    payload = {
        "model": args.model,
        "prompt": args.prompt,
        "size": args.size,
        "response_format": "b64_json",
    }
    if args.seed is not None:
        payload["seed"] = args.seed

    if args.image:
        images = []
        for p in args.image:
            if not Path(p).exists():
                print(f"参考图不存在: {p}", file=sys.stderr)
                sys.exit(4)
            images.append(encode_image(p))
        payload["image"] = images

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    print(f"调用模型: {args.model}  尺寸: {args.size}  参考图数: {len(args.image)}")
    try:
        resp = requests.post(BASE_URL, json=payload, headers=headers, timeout=120)
    except Exception as e:
        print(f"请求失败: {e}", file=sys.stderr)
        sys.exit(5)

    if resp.status_code != 200:
        print(f"API 返回错误 {resp.status_code}: {resp.text}", file=sys.stderr)
        sys.exit(6)

    data = resp.json()
    results = data.get("data", [])
    if not results:
        print(f"未返回图像: {data}", file=sys.stderr)
        sys.exit(7)

    out_dir = Path(args.output) if args.output else Path("generated-images")
    out_dir.mkdir(parents=True, exist_ok=True)

    saved = []
    for i, item in enumerate(results):
        b64 = item.get("b64_json")
        if b64:
            name = out_dir / f"seedream_{i}_{args.size.replace('x', 'x')}.png"
            name.write_bytes(base64.b64decode(b64))
            saved.append(str(name))
        elif item.get("url"):
            import urllib.request
            name = out_dir / f"seedream_{i}_{args.size.replace('x', 'x')}.png"
            urllib.request.urlretrieve(item["url"], name)
            saved.append(str(name))

    for s in saved:
        print(f"已保存: {s}")


if __name__ == "__main__":
    main()
