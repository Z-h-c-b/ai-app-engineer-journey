import os
import sys
from datetime import datetime
from pathlib import Path
import requests
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

API_KEY = os.environ.get('DASHSCOPE_API_KEY', '')

if not API_KEY:
    print('=' * 60)
    print('[错误] 没找到 DASHSCOPE_API_KEY 环境变量')
    print('白嫖地址: https://dashscope.console.aliyun.com/')
    print('新用户每天 200 万 token 免费')
    print('PowerShell 先运行: $env:DASHSCOPE_API_KEY="sk-xxx"')
    print('=' * 60)
    sys.exit(1)

print('[OK] Qwen API key 已加载, 长度=' + str(len(API_KEY)))

PROMPT = """你是一位有 10 年经验的资深 HR + 简历优化专家。

【任务】基于以下 10 个维度对简历评分（每项 0-10 分）：

1. 内容完整度  2. 排版清晰度  3. 关键词匹配  4. 数据量化
5. 动词强度  6. 经历相关性  7. 技能合理性  8. 长度控制
9. 错别字格式  10. 差异化亮点

【输出格式】必须严格按以下格式：

## 总分
X.X / 10
评级：【优秀 8.5+ / 良好 7-8.5 / 待优化 < 7】

## 10 维度评分
| 维度 | 分数 | 1 句话点评 |
|---|---|---|
| 内容完整度 | X/10 | xxx |
| 排版清晰度 | X/10 | xxx |
| 关键词匹配 | X/10 | xxx |
| 数据量化 | X/10 | xxx |
| 动词强度 | X/10 | xxx |
| 经历相关性 | X/10 | xxx |
| 技能合理性 | X/10 | xxx |
| 长度控制 | X/10 | xxx |
| 错别字格式 | X/10 | xxx |
| 差异化亮点 | X/10 | xxx |

## Top 3 最需改进
1. 【最关键】xxx - 怎么改
2. 【次关键】xxx - 怎么改
3. 【加分项】xxx - 怎么改

## 3 条具体改写示例
【改写 1】最关键改进项
原文：xxx
改后：xxx

【改写 2】次关键改进项
原文：xxx
改后：xxx

【改写 3】加分项
原文：xxx
改后：xxx

【简历】
{resume}

【目标岗位】
{role}
"""

app = FastAPI()
HTML_PATH = os.path.join(os.path.dirname(__file__), 'index.html')
with open(HTML_PATH, 'r', encoding='utf-8') as f:
    HTML = f.read()

@app.get('/', response_class=HTMLResponse)
async def home():
    return HTML

@app.post('/grade')
async def grade(req: dict):
    try:
        role = req.get('role', '').strip()
        resume = req.get('resume', '').strip()
        if not role or not resume:
            return {'error': '岗位和简历都不能为空'}

        prompt = PROMPT.replace('{resume}', resume).replace('{role}', role)
        print('[' + datetime.now().strftime('%H:%M:%S') + '] 评分中: 岗位=' + role + ', 简历长度=' + str(len(resume)))

        r = requests.post(
            'https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions',
            headers={'Authorization': 'Bearer ' + API_KEY, 'Content-Type': 'application/json'},
            json={
                'model': 'qwen-plus',
                'messages': [{'role': 'user', 'content': prompt}],
                'temperature': 0.7,
                'max_tokens': 4000
            },
            timeout=60
        )

        if r.status_code != 200:
            return {'error': 'Qwen API 错误 ' + str(r.status_code) + ': ' + r.text[:200]}

        report = r.json()['choices'][0]['message']['content']

        full = '📊 【AI 简历优化报告】9.9 体验版\n\n'
        full += '👤 应聘岗位：' + role + '\n'
        full += '📅 优化日期：' + datetime.now().strftime('%Y-%m-%d') + '\n\n'
        full += report + '\n\n'
        full += '— — — — — — — —\n\n'
        full += '💬 售后\n'
        full += '· 满意欢迎下次（深度 79元 / 陪跑 199元）\n'
        full += '· 不满意 24h 全额退款\n'
        full += '谢谢支持！祝 offer 多多 🎉'

        Path('reports').mkdir(exist_ok=True)
        fname = 'reports/' + datetime.now().strftime('%Y%m%d_%H%M%S') + '_' + role[:20] + '.md'
        Path(fname).write_text(full, encoding='utf-8')
        print('   报告已保存: ' + fname)

        return {'report': full}
    except Exception as e:
        print('错误: ' + str(e))
        return {'error': '内部错误: ' + str(e)}

if __name__ == '__main__':
    import uvicorn
    print('=' * 60)
    print('AI 简历评分 v1.5 (通义千问免费版) 启动中')
    print('=' * 60)
    print('  浏览器: http://localhost:8000')
    print('  停止: Ctrl + C')
    print('=' * 60)
    uvicorn.run(app, host='127.0.0.1', port=8000)