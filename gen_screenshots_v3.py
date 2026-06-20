#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
v3: 修 3 个问题
1. emoji 用 Segoe UI Emoji 字体（解决方块乱码）
2. 评分框改纯白底（不要米色）
3. 按钮文案改成买家视角（"立即查看评分报告"）
"""
import os
from PIL import Image, ImageDraw, ImageFont

# 脚本自身所在目录（输出图片就放同目录的 screenshots/ 子目录）
from pathlib import Path
WS = str(Path(__file__).parent)

# Windows 系统自带字体，跨机器兼容
ZH_FONT = r"C:\Windows\Fonts\msyh.ttc"
EMOJI_FONT = r"C:\Windows\Fonts\seguiemj.ttf"

def get_zh(size):
    return ImageFont.truetype(ZH_FONT, size)

def get_emoji(size):
    return ImageFont.truetype(EMOJI_FONT, size)

# 颜色
PURPLE_LIGHT = (102, 126, 234)
PURPLE_DARK = (118, 75, 162)
WHITE = (255, 255, 255)
GRAY = (245, 245, 247)
DARK = (29, 29, 31)
GRAY_TEXT = (102, 102, 102)
GREEN = (29, 209, 161)
GREEN_DARK = (0, 184, 148)
GOLD = (255, 193, 7)
LIGHT_BG = (252, 252, 254)

def draw_emoji_text(draw, xy, text, size, color):
    """画文字 - emoji 用 emoji 字体，普通字用中文字体"""
    # 简单实现：每个字符单独判断
    # 实际 PIL 可以混用（如果字体支持），但 msys + emoji 经常冲突
    # 用 split 处理
    x, y = xy
    for ch in text:
        code = ord(ch)
        # emoji 范围
        if code > 0x1F000:
            f = get_emoji(size)
        else:
            f = get_zh(size)
        draw.text((x, y), ch, fill=color, font=f)
        bbox = draw.textbbox((0, 0), ch, font=f)
        x += bbox[2] - bbox[0]

def draw_purple_header(d, w, y_start, h, title, badge_text=None):
    """紫色渐变头部"""
    for i in range(h):
        t = i / h
        r = int(PURPLE_LIGHT[0] * (1 - t) + PURPLE_DARK[0] * t)
        g = int(PURPLE_LIGHT[1] * (1 - t) + PURPLE_DARK[1] * t)
        b = int(PURPLE_LIGHT[2] * (1 - t) + PURPLE_DARK[2] * t)
        d.line([(30, y_start + i), (w - 30, y_start + i)], fill=(r, g, b))
    # 标题文字（用 emoji 字体因为可能含 emoji）
    font_title = get_zh(40)
    d.text((50, y_start + 28), title, fill=WHITE, font=font_title)
    if badge_text:
        font_badge = get_zh(20)
        title_w = int(d.textlength(title, font=font_title))
        badge_x = 50 + title_w + 20
        bw = int(d.textlength(badge_text, font=font_badge)) + 28
        bh = 34
        d.rounded_rectangle(
            [badge_x, y_start + 36, badge_x + bw, y_start + 36 + bh],
            radius=17, fill=(255, 255, 255, 80)
        )
        d.text((badge_x + 14, y_start + 39), badge_text, fill=WHITE, font=font_badge)
    return y_start + h

def draw_input_box(d, x, y, w, label, hint, value, value_color=None):
    """输入框"""
    value_color = value_color or DARK
    font_label = get_zh(22)
    d.text((x, y), label, fill=DARK, font=font_label)
    y += 32
    if hint:
        font_hint = get_zh(15)
        d.text((x, y), hint, fill=GRAY_TEXT, font=font_hint)
        y += 24
    # input box
    lines = value.split('\n') if value else ['']
    max_line = max(lines, key=len) if lines else ''
    bbox = d.textbbox((0, 0), max_line, font=get_zh(22))
    line_w = bbox[2] - bbox[0]
    box_h = max(50, 20 + len(lines) * 30)
    d.rounded_rectangle([x, y, x + w, y + box_h], radius=10, outline=(220, 220, 224), width=2, fill=WHITE)
    font_value = get_zh(20)
    d.text((x + 15, y + 12), value, fill=value_color, font=font_value)
    return y + box_h + 12

def draw_score_block(d, x, y, w, score, rating):
    """大分数块 - 纯白底"""
    box_h = 150
    d.rounded_rectangle([x, y, x + w, y + box_h], radius=14, fill=WHITE, outline=(102, 126, 234), width=2)
    # 阴影效果 (简化:画 1 像素深色)
    # 大字
    font_big = get_zh(60)
    d.text((x + 35, y + 25), f"总分 {score}", fill=PURPLE_DARK, font=font_big)
    # 评级
    font_rating = get_zh(22)
    d.text((x + 35, y + 95), f"评级: {rating}", fill=DARK, font=font_rating)
    # 装饰图标(右上角)
    # 画一个圆形图标
    cx, cy = x + w - 60, y + 60
    d.ellipse([cx - 32, cy - 32, cx + 32, cy + 32], fill=PURPLE_LIGHT)
    # 在圆圈里写 A
    font_a = get_zh(36)
    bbox = d.textbbox((0, 0), "A", font=font_a)
    aw = bbox[2] - bbox[0]
    ah = bbox[3] - bbox[1]
    d.text((cx - aw // 2, cy - ah // 2 - 5), "A", fill=WHITE, font=font_a)
    return y + box_h + 18

def draw_button(d, x, y, w, text):
    """绿色按钮 - 买家视角文案"""
    h = 58
    for i in range(h):
        t = i / h
        r = int(GREEN[0] * (1 - t) + GREEN_DARK[0] * t)
        g = int(GREEN[1] * (1 - t) + GREEN_DARK[1] * t)
        b = int(GREEN[2] * (1 - t) + GREEN_DARK[2] * t)
        d.line([(x, y + i), (x + w, y + i)], fill=(r, g, b))
    d.rounded_rectangle([x, y, x + w, y + h], radius=12, fill=None)
    font_btn = get_zh(24)
    tw = d.textlength(text, font=font_btn)
    d.text((x + (w - tw) / 2, y + 16), text, fill=WHITE, font=font_btn)
    return y + h + 12

def draw_trust_strip(d, x, y, w, text):
    '''trust strip'''
    h = 40
    # 浅色背景
    d.rounded_rectangle([x, y, x + w, y + h], radius=8, fill=(255, 248, 225), outline=GOLD, width=1)
    font_t = get_zh(15)
    tw = d.textlength(text, font=font_t)
    d.text((x + (w - tw) / 2, y + 11), text, fill=(180, 83, 9), font=font_t)
    return y + h + 12

# ============= 主图 1 =============
def make_main_image():
    W, H = 800, 800
    img = Image.new("RGB", (W, H), GRAY)
    d = ImageDraw.Draw(img)
    # 紫色头部
    draw_purple_header(d, W, 0, 100, "AI 简历优化", "MiniMax M3")
    y = 130
    # 输入区
    y = draw_input_box(d, 50, y, W - 100, "目标岗位", "比如: Java 后端 / 产品经理 / 数据分析", "Java 后端开发")
    y = draw_input_box(d, 50, y, W - 100, "粘贴你的简历内容", "支持 Word / PDF / 纯文本复制", "张三  985 计算机  GPA 3.7\n字节跳动 后端实习生\n负责推荐系统数据管道开发...")
    y += 5
    # 信任标签
    y = draw_trust_strip(d, 50, y, W - 100, "10 维度评分  |  30 秒出报告  |  不满意全额退款")
    # 报告头
    font_h = get_zh(22)
    d.text((50, y), "AI 评分报告", fill=PURPLE_DARK, font=font_h)
    y += 32
    # 分数块
    y = draw_score_block(d, 50, y, W - 100, "7.5 / 10", "良好 7-8.5")
    # 3 个维度预览
    font_d = get_zh(16)
    items = [
        ("内容完整度", "8/10", (39, 174, 96)),
        ("数据量化", "6/10", (243, 156, 18)),
        ("差异化亮点", "5/10", (231, 76, 60)),
    ]
    for label, sc, color in items:
        d.text((60, y), label, fill=DARK, font=font_d)
        d.text((220, y), sc, fill=color, font=font_d)
        y += 24
    y += 8
    # 按钮 - 买家视角
    draw_button(d, 50, y, W - 100, "立即获取我的评分报告")
    return img

# ============= 第 2 张: 报告全屏 =============
def make_report_image():
    W, H = 1024, 1024
    img = Image.new("RGB", (W, H), GRAY)
    d = ImageDraw.Draw(img)
    draw_purple_header(d, W, 0, 90, "AI 简历评分报告", "MiniMax M3")
    y = 120
    # 应聘信息
    font_h = get_zh(20)
    d.text((50, y), "应聘岗位: Java 后端开发      优化日期: 2026-06-12", fill=DARK, font=font_h)
    y += 40
    # 分数
    y = draw_score_block(d, 50, y, W - 100, "7.5 / 10", "良好 7-8.5")
    y += 10
    # 10 维度表
    font_t = get_zh(24)
    d.text((50, y), "10 维度详细评分", fill=DARK, font=font_t)
    y += 40
    dimensions = [
        ('内容完整度', '8/10', '基础信息完整,实习时间连贯', 39, 174, 96),
        ('排版清晰度', '7/10', '板块清晰,可加项目分页', 243, 156, 18),
        ('关键词匹配', '6/10', '缺少 高并发/分布式 关键词', 231, 76, 60),
        ('数据量化', '6/10', '实习描述缺少数据支撑', 231, 76, 60),
        ('动词强度', '7/10', '用了 负责/协助,可加强', 243, 156, 18),
        ('经历相关性', '9/10', '字节实习和岗位高度匹配', 39, 174, 96),
        ('技能合理性', '7/10', 'Java/Python/MySQL 匹配', 243, 156, 18),
        ('长度控制', '8/10', '1 页纸刚好', 39, 174, 96),
        ('错别字格式', '9/10', '基本无误', 39, 174, 96),
        ('差异化亮点', '5/10', '缺乏个人特色', 231, 76, 60),
    ]
    font_d = get_zh(16)
    for dim, score, comment, r, g, b in dimensions:
        d.rounded_rectangle([50, y, W - 50, y + 36], radius=4, fill=WHITE, outline=(232, 232, 237), width=1)
        d.text((65, y + 8), dim, fill=DARK, font=font_d)
        d.text((200, y + 8), score, fill=(r, g, b), font=font_d)
        d.text((290, y + 8), comment, fill=GRAY_TEXT, font=font_d)
        y += 40
    y += 12
    # 改进建议
    font_top = get_zh(24)
    d.text((50, y), "Top 3 最需改进", fill=DARK, font=font_top)
    y += 38
    improvements = [
        '1. 数据量化 - 把 协助团队 改为 独立完成 X 模块,日活千万级',
        '2. 关键词匹配 - 加上 高并发 / 分布式 / 微服务',
        '3. 差异化 - 加上 1 个开源贡献或个人项目',
    ]
    font_imp = get_zh(17)
    for imp in improvements:
        d.text((50, y), imp, fill=DARK, font=font_imp)
        y += 30
    return img

# ============= 第 3 张: LOGO 头 =============
def make_logo_image():
    W, H = 800, 800
    img = Image.new("RGB", (W, H), GRAY)
    d = ImageDraw.Draw(img)
    # 全屏紫色渐变
    for y in range(H):
        t = y / H
        r = int(PURPLE_LIGHT[0] * (1 - t) + PURPLE_DARK[0] * t)
        g = int(PURPLE_LIGHT[1] * (1 - t) + PURPLE_DARK[1] * t)
        b = int(PURPLE_LIGHT[2] * (1 - t) + PURPLE_DARK[2] * t)
        d.line([(0, y), (W, y)], fill=(r, g, b))
    # 大字 logo
    font_emoji = get_emoji(120)
    d.text((W / 2 - 80, 180), "🤖", fill=WHITE, font=font_emoji)
    font_title = get_zh(72)
    text = "AI 简历优化"
    tw = d.textlength(text, font=font_title)
    d.text(((W - tw) / 2, 340), text, fill=WHITE, font=font_title)
    font_sub = get_zh(32)
    sub = "v1.5"
    sw = d.textlength(sub, font=font_sub)
    d.text(((W - sw) / 2, 440), sub, fill=WHITE, font=font_sub)
    # badge
    badge_text = "MiniMax M3"
    font_b = get_zh(30)
    bw = int(d.textlength(badge_text, font=font_b)) + 40
    bh = 50
    bx = (W - bw) / 2
    by = 510
    d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=25, fill=(255, 255, 255, 60))
    d.text((bx + 20, by + 8), badge_text, fill=WHITE, font=font_b)
    # 底部
    font_bot = get_zh(24)
    bot = "10 维度评分  ·  30 秒出报告"
    botw = d.textlength(bot, font=font_bot)
    d.text(((W - botw) / 2, 620), bot, fill=(255, 255, 255, 220), font=font_bot)
    return img

# ============= 主流程 =============
out_dir = os.path.join(WS, "docs", "screenshots")
os.makedirs(out_dir, exist_ok=True)

print()
print("=" * 60)
print("v3 主图生成（修 emoji + 评分框 + 按钮文案）")
print("=" * 60)
print()

img1 = make_main_image()
out1 = os.path.join(out_dir, "1_main_800x800.png")
img1.save(out1, "PNG")
print(f"[OK] 主图 -> {out1}")

img2 = make_report_image()
out2 = os.path.join(out_dir, "2_report_full.png")
img2.save(out2, "PNG")
print(f"[OK] 第 2 张 -> {out2}")

img3 = make_logo_image()
out3 = os.path.join(out_dir, "3_logo_800x800.png")
img3.save(out3, "PNG")
print(f"[OK] 第 3 张 -> {out3}")

print()
print("=" * 60)
print("修了的 3 个问题：")
print("  ✓ emoji 字体换 Segoe UI Emoji（解决方块乱码）")
print("  ✓ 评分框改纯白底（去掉米色）")
print("  ✓ 按钮文案 改成'立即获取我的评分报告'（买家视角）")
print("=" * 60)
