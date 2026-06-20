# 📄 AI 简历评分工具 (AI Resume Sage)

> 用 LLM 帮你 1 分钟拿到 HR 视角的简历反馈 —— 粘贴简历 → 10 维度评分 → Top 3 改进建议 → 3 条改写示例。

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

## ✨ 核心功能

- 🎯 **10 维度智能评分**：内容完整度 / 排版清晰度 / 关键词匹配 / 数据量化 / 动词强度 / 经历相关性 / 技能合理性 / 长度控制 / 错别字格式 / 差异化亮点
- 📝 **Top 3 改进建议**：从 10 个维度里挑出最关键、最容易改的 3 条
- ✏️ **3 条改写示例**：基于 HR 视角的 STAR 法则改写工作经历
- 🇨🇳 **中文输出**：报告全文中文，引用评分方便复制到闲鱼 / 小红书
- 💾 **自动落盘**：每次评分都存到 `reports/` 目录，文件名带时间戳

## 🖼️ 产品截图

| 上传 + 评分入口 | 完整评分报告 | 封面图 |
|---|---|---|
| ![](docs/screenshots/upload.png) | ![](docs/screenshots/score.png) | ![](docs/screenshots/logo.png) |

## 🛠️ 技术栈

| 层级 | 技术 |
|---|---|
| 后端 | FastAPI + Uvicorn |
| 前端 | 单文件 `index.html`（原生 HTML + JS，无框架） |
| LLM | 3 个 provider 可选（见下） |
| 截图生成 | Pillow（`gen_screenshots_v3.py`） |

### 3 个 LLM provider 切换

项目目录里有 3 个入口文件，对应 3 个不同的 LLM 服务，挑一个跑就行：

| 文件 | 服务 | API key 环境变量 | 特点 |
|---|---|---|---|
| [web_grader.py](web_grader.py) | **DeepSeek V3** | `DEEPSEEK_API_KEY` | 英文 prompt，速度快、便宜 |
| [web_grader_qwen.py](web_grader_qwen.py) | **通义千问 Qwen-Plus** | `DASHSCOPE_API_KEY` | 中文 prompt，新用户每天 200 万 token 免费 |
| [web_grader_minimax.py](web_grader_minimax.py) | **MiniMax M3** | `MINIMAX_API_KEY` | 中文 prompt，自动回退到旧模型 |

> 3 个版本的 prompt 不同（英文版更简洁、中文版更详细），其他逻辑（API 路由、HTML 模板、报告落盘）完全一致。

## 🚀 快速开始

### 1. 克隆 & 装依赖

```bash
git clone https://github.com/Z-h-c-b/ai-app-engineer-journey.git
cd ai-app-engineer-journey/简历AI优化工具    # 注意子目录
pip install -r requirements.txt
```

### 2. 设置 API key（任选一家）

```bash
# PowerShell
$env:DEEPSEEK_API_KEY = "sk-xxx"          # DeepSeek
$env:DASHSCOPE_API_KEY = "sk-xxx"         # 通义千问
$env:MINIMAX_API_KEY = "sk-xxx"           # MiniMax

# bash / Git Bash
export DEEPSEEK_API_KEY="sk-xxx"
```

申请地址：
- DeepSeek：<https://platform.deepseek.com/>
- 通义千问：<https://dashscope.console.aliyun.com/>（每天 200 万 token 免费）
- MiniMax：<https://platform.minimaxi.com/>

### 3. 启动

```bash
# 选一家跑
python web_grader.py            # DeepSeek
python web_grader_qwen.py       # 通义千问
python web_grader_minimax.py    # MiniMax
```

打开浏览器访问 <http://localhost:8000> 即可使用。

### 4. 命令行版（v1 半自动）

不想开网页？也有纯 CLI 版本：

```bash
python resume_grader_v1.py resume.txt "Java 后端开发"
# 报告输出到 report_时间戳.md
```

## 📂 目录结构

```
简历AI优化工具/
├── web_grader.py             # FastAPI 入口（DeepSeek 版）
├── web_grader_qwen.py        # FastAPI 入口（通义千问版）
├── web_grader_minimax.py     # FastAPI 入口（MiniMax 版）
├── resume_grader_v1.py       # CLI 入口（半自动版）
├── index.html                # 前端单页
├── requirements.txt
├── .gitignore
├── prompt_1_scoring.md       # 评分 prompt 文档
├── prompt_2_hr_view.md       # HR 视角 prompt 文档
├── prompt_3_jd_keywords.md   # JD 关键词 prompt 文档
├── prompt_4_rewrite.md       # 改写 prompt 文档
├── gen_screenshots_v3.py     # 用 Pillow 生成 README 截图
├── docs/
│   └── screenshots/          # README 引用图片
└── reports/                  # 评分报告输出（自动生成，已 .gitignore）
```

## 🧾 报告示例

报告长这样（节选）：

```
📊 【AI 简历优化报告】

👤 应聘岗位：Java 后端开发
📅 优化日期：2026-06-20

## 总分
7.5 / 10
评级：【良好 7-8.5】

## 10 维度评分
| 维度 | 分数 | 1 句话点评 |
|---|---|---|
| 内容完整度 | 8/10 | 基础信息完整... |
| 数据量化 | 6/10 | 实习描述缺少数据支撑 |
| ... | ... | ... |

## Top 3 最需改进
1. 【最关键】数据量化 - 把"协助团队"改为"独立完成 X 模块,日活千万级"
2. ...

## 3 条具体改写示例
【改写 1】最关键改进项
原文：xxx
改后：xxx
...
```

## 🔒 数据安全

- 简历内容**只发往你选的 LLM 服务商**，不上传其他第三方
- 报告自动保存到本地 `reports/` 目录
- HTML 前端没有第三方依赖，没有埋点

## 📝 License

MIT
