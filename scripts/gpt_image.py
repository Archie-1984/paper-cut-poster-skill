#!/usr/bin/env python3
"""调用 OpenAI GPT Image（gpt-image-1 / DALL·E 3）生成或编辑图像。

用法：
    # 文生图
    python gpt_image.py --prompt "一只猫端纸杯的海报" --size 1024x1536

    # 图生图（编辑/参考，gpt-image-1 支持多张输入图）
    python gpt_image.py --prompt "把主体替换成猫" \
        --image 模板图.jpg --image 主体图.jpg

依赖：
    pip install openai

鉴权：
    通过环境变量 OPENAI_API_KEY 读取密钥，禁止在命令行/代码中写明文。
    export OPENAI_API_KEY="sk-..."

默认模型：gpt-image-1（支持 1024x1024 / 1536x1024 / 1024x1536）
备选模型：dall-e-3（仅 1024x1024 等，不支持多图输入）
"""
import argparse
import base64
import os
import sys
from pathlib import Path


def load_client():
    try:
        from openai import OpenAI
    except ImportError:
        print("缺少 openai 库，请先执行: pip install openai", file=sys.stderr)
        sys.exit(2)

    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("未检测到环境变量 OPENAI_API_KEY。请先设置：export OPENAI_API_KEY=\"sk-...\"", file=sys.stderr)
        sys.exit(3)
    return OpenAI(api_key=api_key), api_key


def encode_image(path):
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def main():
    parser = argparse.ArgumentParser(description="调用 OpenAI GPT Image 生成/编辑图像")
    parser.add_argument("--prompt", required=True, help="正向提示词")
    parser.add_argument("--size", default="1024x1536", help="输出尺寸，如 1024x1024 / 1024x1536 / 1536x1024")
    parser.add_argument("--quality", default="high", choices=["low", "medium", "high"], help="质量")
    parser.add_argument("--model", default="gpt-image-1", help="模型名：gpt-image-1 或 dall-e-3")
    parser.add_argument("--image", action="append", default=[], help="输入参考图路径（可多次指定，用于图生图）")
    parser.add_argument("--output", default=None, help="输出文件路径，默认输出到 generated-images/")
    parser.add_argument("--mime", default="image/jpeg", help="参考图 MIME 类型")
    args = parser.parse_args()

    client, _ = load_client()

    # 组装输入图
    input_images = []
    for p in args.image:
        if not Path(p).exists():
            print(f"参考图不存在: {p}", file=sys.stderr)
            sys.exit(4)
        ext = Path(p).suffix.lower()
        mime = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg", "webp": "image/webp"}.get(ext.lstrip("."), args.mime)
        input_images.append({"type": "input_image", "image_url": f"data:{mime};base64,{encode_image(p)}"})

    content = [{"type": "text", "text": args.prompt}] + input_images

    print(f"调用模型: {args.model}  尺寸: {args.size}  质量: {args.quality}  参考图数: {len(args.image)}")
    try:
        result = client.images.generate(
            model=args.model,
            prompt=content,
            size=args.size,
            quality=args.quality,
            n=1,
        )
    except Exception as e:
        print(f"生成失败: {e}", file=sys.stderr)
        sys.exit(5)

    # 取第一张结果（gpt-image-1 返回 base64，dall-e-3 返回 url）
    data = result.data[0]
    out_dir = Path(args.output) if args.output else Path("generated-images")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_name = out_dir / f"gpt_image_{args.model}_{args.size.replace('x', 'x')}.png"

    if getattr(data, "b64_json", None):
        out_name.write_bytes(base64.b64decode(data.b64_json))
        print(f"已保存: {out_name}")
    elif getattr(data, "url", None):
        import urllib.request
        urllib.request.urlretrieve(data.url, out_name)
        print(f"已保存: {out_name}")
    else:
        print("未获取到图像数据", file=sys.stderr)
        sys.exit(6)


if __name__ == "__main__":
    main()
