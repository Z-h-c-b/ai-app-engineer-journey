"""
AI 简历评分工具 v1.0 (L1 半自动版)
用法：
  1. set DEEPSEEK_API_KEY=sk-xxx  (一次性，存到系统环境变量)
  2. python resume_grader_v1.py resume.txt "Java 后端开发"
  3. 看输出 report_时间戳.md，复制到闲鱼
"""
import os
import sys
import requests
from datetime import datetime

# ============ 配置 ============
API_KEY = os.environ.get("DEEPSEEK_API_KEY")
if not API_KEY:
    print("❌ 请先设置环境变量: set DEEPSEEK_API_KEY=sk-xxx")
    sys.exit(1)

# ============ 1. 读简历 + 目标岗位 ============
if len(sys.argv) < 3:
    print("用法: python resume_grader_v1.py <简历文件> <目标岗位>")
    print("示例: python resume_grader_v1.py resume.txt \"Java 后端开发\"")
    sys.exit(1)

resume_file = sys.argv[1]
target_role = sys.argv[2]

with open(resume_file, "r", encoding="utf-8") as f:
    resume_text = f.read()

# ============ 2. 评分 Prompt（v1 精简版）============
PROMPT = f"""你是一位有 10 年经验的资深 HR + 简历优化专家。

【任务】基于以下 10 个维度对简历评分（每项 0-10 分）：

1. 内容完整度 2. 排版清晰度 3. 关键词匹配 4. 数据量化
5. 动词强度 6. 经历相关性 7. 技能合理性 8. 长度控制
9. 错别字格式 10. 差异化亮点

【输出格式】
## 总分
X.X / 10
评级：【优秀 8.5+ / 良好 7-8.5 / 待优化 < 7】

## 10 维度评分
| 维度 | 分数 | 1 句话点评 |
|---|---|---|
（10 行）

## Top 3 最需改进
1. xxx
2. xxx
3. xxx

## 3 条具体改写示例
【改写 1】xxx
❌ 原文：xxx
✅ 改后：xxx

【改写 2】xxx
❌ 原文：xxx
✅ 改后：xxx

【改写 3】xxx
❌ 原文：xxx
✅ 改后：xxx

【简历】
{resume_text}

【目标岗位】
{target_role}
"""

# ============ 3. 调 DeepSeek API ============
print("⏳ 正在调用 DeepSeek API...")
resp = requests.post(
    "https://api.deepseek.com/v1/chat/completions",
    headers={
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    },
    json={
        "model": "deepseek-chat",
        "messages": [{"role": "user", "content": PROMPT}],
        "temperature": 0.7,
        "max_tokens": 4000
    },
    timeout=60
)

if resp.status_code != 200:
    print(f"❌ API 错误: {resp.status_code}")
    print(resp.text)
    sys.exit(1)

report = resp.json()["choices"][0]["message"]["content"]

# ============ 4. 整理报告（套模板 2）============
final = f"""📊 【AI 简历优化报告】9.9 体验版

👤 应聘岗位：{target_role}
📅 优化日期：{datetime.now().strftime("%Y-%m-%d")}
🤖 评分模型：AI 简历 10 维度评估 v1.0

— — — — — — — —

{report}

— — — — — — — —

💬 反馈
· 满意的话欢迎下次来（深度优化 79 元 / 简历+面试陪跑 199 元）
· 不满意 24h 全额退款
· 加 v 进「AI 求职互助群」（群里每周 1 次模拟面试直播）

谢谢支持！祝 offer 多多 🎉
"""

# ============ 5. 保存到桌面 ============
desktop = os.path.join(os.path.expanduser("~"), "Desktop")
filename = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
out_path = os.path.join(desktop, filename)

with open(out_path, "w", encoding="utf-8") as f:
    f.write(final)

print(f"✅ 报告已生成: {out_path}")
print(f"   字数: {len(final)}")
print(f"   耗时: ~{resp.elapsed.total_seconds():.1f}s")
print()
print("👉 打开文件检查一下，复制到闲鱼聊天窗口发给客户")
