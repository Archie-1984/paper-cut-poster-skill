# 外部图像生成 API 配置

> 本文件记录本技能可调用的外部图像生成模型。默认首选豆包 Seedream 5.5（中文小字渲染好、真实感强、图生图强、便宜），GPT Image 为备选，内置 ImageGen 为兜底。

## 首选：豆包 / 即梦 Seedream 5.5（火山方舟）

调用脚本：`scripts/seedream_image.py`

| 字段 | 值 |
| --- | --- |
| 模型名 | `doubao-seedream-5-5-261028`（或火山方舟接入点 ID `ep-xxxx`） |
| API 地址 | `https://ark.cn-beijing.volces.com/api/v3/images/generations` |
| 鉴权方式 | Bearer API Key |
| 鉴权密钥存放位置 | 环境变量 `ARK_API_KEY`（禁止明文写入） |
| 请求参数 | `prompt`、`image`（参考图数组，最多 10 张）、`size`、`seed` |
| 返回格式 | `b64_json` 或 `url` |
| 依赖 | `pip install requests` |
| 费用 | 输入图 ¥0.05/张；输出图 ≤261万像素 ¥0.13/张、>261万像素 ¥0.23/张 |

### 用法示例

```bash
export ARK_API_KEY="..."

# 文生图
python scripts/seedream_image.py --prompt "一只黑白奶牛英短猫端纸杯的荒诞纪实海报" --size 1024x1536

# 图生图（主体替换：模板图 + 主体图双参考）
python scripts/seedream_image.py --prompt "把主体替换成猫，保持模板排版配色" \
    --image assets/高雅人士.jpg --image 主体图.jpg
```

### 优势

Seedream 5.5 专为「小字密集排版渲染 + 真实感 + 参考图生图」优化，与「Meme 实体化海报」玩法（大量中文小字 + 纪实照片质感 + 主体替换）高度契合，成本仅为 GPT Image 的约 1/5。

## 备选：OpenAI GPT Image

调用脚本：`scripts/gpt_image.py`

| 字段 | 值 |
| --- | --- |
| 模型名 | `gpt-image-1` 或 `dall-e-3` |
| 鉴权方式 | OpenAI API Key |
| 鉴权密钥存放位置 | 环境变量 `OPENAI_API_KEY` |
| 费用 | 约 $0.02~$0.19/张（≈ ¥0.14~¥1.4/张） |

```bash
export OPENAI_API_KEY="sk-..."
python scripts/gpt_image.py --prompt "..." --image 模板图.jpg --image 主体图.jpg
```

## 兜底：内置 ImageGen 工具

当未配置任何外部 API Key、或用户未明确指定外部模型时，回退到 WorkBuddy 内置 ImageGen 工具（消耗积分，约 5-10 积分/张）。

## 本技能专属提示词约定（所有模型通用）

调用任何模型时，沿用 `references/meme-reification.md` 的「主体替换」规则：
- 主体（服装/面容/物种/装扮）原样保留用户参考图。
- 还原模板标志性姿态与手持道具（举纸杯）。
- 三段式固定景别（左上侧脸特写 / 左中手部持杯特写 / 右下半身持杯）。
- 所有小图主体同步替换、小图背景沿用模板场景局部、禁止人物残留。

## 使用约定

1. 密钥一律通过环境变量读取，禁止写入 SKILL.md 或本文件明文。
2. 调用失败按 SKILL.md「异常处理规则」处理，最多重试 3 次。
3. 生成前须向用户说明费用/积分消耗。
