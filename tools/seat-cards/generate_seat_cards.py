#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第十三届苏州科技大学程序设计竞赛 —— 座位牌批量生成工具（极客美化版）

用法:
  python generate_seat_cards.py

设计: A4 横向整页，每页一张座位牌，纯黑白高对比激光打印友好
"""

import csv
import os
import re
import sys

try:
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.units import mm
    from reportlab.pdfgen import canvas
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
except ImportError:
    print("请先安装 reportlab：pip install reportlab")
    sys.exit(1)

# ============================================================
#  配置
# ============================================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_FILE = os.path.join(SCRIPT_DIR, "participants.csv")
XLSX_FILE = os.path.join(SCRIPT_DIR, "校赛报名.xlsx")
OUTPUT_PDF = os.path.join(SCRIPT_DIR, "seat_cards.pdf")

CONTEST_TITLE = "第十三届苏州科技大学程序设计竞赛"
EVENT_TAG = "ACM / ICPC RULES"

# 所有座位号
SEATS = (
    [f"A{i:02d}" for i in range(1, 11)] +
    [f"B{i:02d}" for i in range(1, 12)] +
    [f"C{i:02d}" for i in range(1, 21)] +
    [f"D{i:02d}" for i in range(1, 11)]
)

# 专业简写 → 全称 映射
MAJOR_FULLNAME = {
    "计算机": "计算机科学与技术",
    "通信": "通信工程",
    "信计": "信息与计算科学",
    "建智": "建筑电气与智能化",
    "建筑智能": "建筑电气与智能化",
    "电气": "电气工程及其自动化",
    "统计": "应用统计学",
    "机器人": "机器人工程",
    "区块链": "区块链工程",
}


def normalize_major(class_info: str) -> str:
    """从专业班级字段提取并规范化专业名称"""
    if not class_info:
        return ""
    major = re.sub(r"[\d班]+$", "", class_info).strip()
    return MAJOR_FULLNAME.get(major, major)


# ============================================================
#  字体注册（兼容 Windows / macOS / Linux + 西文等宽字体）
# ============================================================
def register_fonts() -> tuple[str, str]:
    ch_candidates = [
        # Windows
        (r"C:\Windows\Fonts\msyhbd.ttc", 0),   # 微软雅黑粗体
        (r"C:\Windows\Fonts\simhei.ttf", None),
        (r"C:\Windows\Fonts\msyh.ttc", 0),
        (r"C:\Windows\Fonts\simsun.ttc", 0),
        # macOS
        ("/System/Library/Fonts/PingFang.ttc", 0),
        ("/System/Library/Fonts/STHeiti Medium.ttc", 0),
        # Linux
        ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 0),
        ("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc", 0),
    ]

    ch_font = None
    for path, sub_idx in ch_candidates:
        if os.path.exists(path):
            try:
                name = "ChFont"
                if sub_idx is not None:
                    pdfmetrics.registerFont(TTFont(name, path, subfontIndex=sub_idx))
                else:
                    pdfmetrics.registerFont(TTFont(name, path))
                print(f"  中文字体: {os.path.basename(path)}")
                ch_font = name
                break
            except Exception:
                continue

    if not ch_font:
        print("错误：未找到中文字体，请检查系统字体路径")
        sys.exit(1)

    # 注册西文/数字粗体（用于超大座位号与代码标签）
    en_candidates = [
        (r"C:\Windows\Fonts\consolab.ttf", None),  # Consolas Bold
        (r"C:\Windows\Fonts\arialbd.ttf", None),   # Arial Bold
        ("/System/Library/Fonts/Menlo.ttc", 1),
    ]
    en_font = "Helvetica-Bold"
    for path, sub_idx in en_candidates:
        if os.path.exists(path):
            try:
                name = "EnCodeFont"
                if sub_idx is not None:
                    pdfmetrics.registerFont(TTFont(name, path, subfontIndex=sub_idx))
                else:
                    pdfmetrics.registerFont(TTFont(name, path))
                print(f"  西文字体: {os.path.basename(path)}")
                en_font = name
                break
            except Exception:
                continue

    return ch_font, en_font


# ============================================================
#  从 Excel 生成 CSV
# ============================================================
def generate_csv_from_xlsx():
    try:
        import openpyxl
    except ImportError:
        print("需要 openpyxl：pip install openpyxl")
        sys.exit(1)

    if not os.path.exists(XLSX_FILE):
        print(f"找不到 {XLSX_FILE}")
        sys.exit(1)

    wb = openpyxl.load_workbook(XLSX_FILE)
    ws = wb.active

    # 动态匹配表头字段
    header = [cell.value for cell in ws[1]]
    name_col = -1
    class_col = -1
    seat_col = -1
    for idx, col_name in enumerate(header):
        if col_name and "姓名" in str(col_name):
            name_col = idx
        elif col_name and "专业班级" in str(col_name):
            class_col = idx
        elif col_name and "座位" in str(col_name):
            seat_col = idx

    # 查找退赛标记列
    withdraw_col = -1
    for idx, col_name in enumerate(header):
        if col_name and "退赛" in str(col_name):
            withdraw_col = idx

    seat_to_participant = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        if name_col >= 0 and len(row) > name_col and row[name_col]:
            if withdraw_col >= 0 and len(row) > withdraw_col and row[withdraw_col] == '退赛':
                continue
            name = str(row[name_col]).strip()
            class_info = str(row[class_col]).strip() if class_col >= 0 and len(row) > class_col and row[class_col] else ""
            major = normalize_major(class_info)
            seat = str(row[seat_col]).strip() if seat_col >= 0 and len(row) > seat_col and row[seat_col] else ""
            if seat:
                seat_to_participant[seat] = (name, major)

    with open(CSV_FILE, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["座位号", "姓名", "专业"])
        for seat in SEATS:
            if seat in seat_to_participant:
                name, major = seat_to_participant[seat]
                writer.writerow([seat, name, major])
            else:
                writer.writerow([seat, "", ""])

    print(f"  已生成 {CSV_FILE}（{len(seat_to_participant)} 名分配选手，{len(SEATS)} 个座位）")


# ============================================================
#  辅助绘图函数
# ============================================================
def draw_dot_grid(c, x, y, w, h, step=6 * mm):
    """在指定区域内绘制极浅灰度点阵网格（算法草稿纸质感）"""
    c.saveState()
    c.setFillColorRGB(0.82, 0.82, 0.82)
    curr_x = x + step
    while curr_x < x + w - step / 2:
        curr_y = y + step
        while curr_y < y + h - step / 2:
            c.circle(curr_x, curr_y, 0.45, fill=1, stroke=0)
            curr_y += step
        curr_x += step
    c.restoreState()


# ============================================================
#  绘制整页座位牌
# ============================================================
def draw_card(c, pw, ph, seat, name, major, ch_font, en_font):
    """在整页 A4 横向上绘制一张极客风黑白座位牌"""
    cx = pw / 2.0
    margin = 10 * mm
    card_x = margin
    card_y = margin
    card_w = pw - 2 * margin
    card_h = ph - 2 * margin
    radius = 5 * mm

    # 1. 卡片主体底框（纯白底 + 粗黑外框）
    c.setFillColorRGB(1, 1, 1)
    c.setStrokeColorRGB(0, 0, 0)
    c.setLineWidth(2.5)
    c.roundRect(card_x, card_y, card_w, card_h, radius, fill=1, stroke=1)

    # 2. 顶部黑底通栏 Header（模拟终端窗口标题栏）
    header_h = 24 * mm
    header_y = card_y + card_h - header_h

    c.saveState()
    clip_path = c.beginPath()
    clip_path.roundRect(card_x, card_y, card_w, card_h, radius)
    c.clipPath(clip_path, stroke=0, fill=0)

    # 填充点阵背景（仅在 Header 以下区域）
    draw_dot_grid(c, card_x, card_y, card_w, card_h - header_h, step=6.5 * mm)

    # 填充顶部纯黑 Header
    c.setFillColorRGB(0.08, 0.08, 0.08)
    c.rect(card_x, header_y, card_w, header_h, fill=1, stroke=0)
    c.restoreState()

    # 重绘外框线压边，保证边缘锐利
    c.setStrokeColorRGB(0, 0, 0)
    c.setLineWidth(2.5)
    c.roundRect(card_x, card_y, card_w, card_h, radius, fill=0, stroke=1)

    # 顶部 Header 左侧：终端三圆点装饰
    dot_y = header_y + header_h / 2.0
    dot_start_x = card_x + 11 * mm
    for idx, filled in enumerate([1, 0, 0]):
        c.setStrokeColorRGB(1, 1, 1)
        c.setFillColorRGB(1, 1, 1)
        c.setLineWidth(1.2)
        c.circle(dot_start_x + idx * 5.5 * mm, dot_y, 1.8 * mm, fill=filled, stroke=1)

    # 顶部 Header 居中：比赛主标题（反白大字）
    c.setFillColorRGB(1, 1, 1)
    c.setFont(ch_font, 20)
    c.drawCentredString(cx, dot_y - 7, CONTEST_TITLE)

    # 顶部 Header 右侧：代码注释标签
    c.setFont(en_font, 9.5)
    c.setFillColorRGB(0.85, 0.85, 0.85)
    c.drawRightString(card_x + card_w - 10 * mm, dot_y - 3.5, f"// {EVENT_TAG}")

    # 3. 分区胶囊标签（Zone Badge）
    zone_letter = seat[0] if seat else "A"
    badge_text = f"ZONE {zone_letter}  ·  SEAT NUMBER"
    badge_w = 72 * mm
    badge_h = 8.5 * mm
    badge_x = cx - badge_w / 2.0
    badge_y = header_y - 16 * mm

    c.setFillColorRGB(1, 1, 1)
    c.setStrokeColorRGB(0, 0, 0)
    c.setLineWidth(1.3)
    c.roundRect(badge_x, badge_y, badge_w, badge_h, badge_h / 2.0, fill=1, stroke=1)

    c.setFillColorRGB(0, 0, 0)
    c.setFont(en_font, 10.5)
    c.drawCentredString(cx, badge_y + 2.5 * mm, badge_text)

    # 4. 核心视觉焦点：超大座位号（干净居中，无左右括号）
    seat_cy = card_y + card_h * 0.50
    seat_font_size = 156
    c.setFont(en_font, seat_font_size)
    c.setFillColorRGB(0.05, 0.05, 0.05)
    c.drawCentredString(cx, seat_cy - 50, seat)

    # 5. 底部选手信息卡片（圆角浅灰底框 + 左侧纯黑强调条）
    info_box_w = card_w - 36 * mm
    info_box_h = 26 * mm
    info_box_x = cx - info_box_w / 2.0
    info_box_y = card_y + 13 * mm

    if name or major:
        c.setFillColorRGB(0.95, 0.95, 0.95)
        c.setStrokeColorRGB(0.2, 0.2, 0.2)
        c.setLineWidth(1.2)
        c.roundRect(info_box_x, info_box_y, info_box_w, info_box_h, 3 * mm, fill=1, stroke=1)

        # 左侧黑色装饰竖条
        c.saveState()
        clip_info = c.beginPath()
        clip_info.roundRect(info_box_x, info_box_y, info_box_w, info_box_h, 3 * mm)
        c.clipPath(clip_info, stroke=0, fill=0)
        c.setFillColorRGB(0.08, 0.08, 0.08)
        c.rect(info_box_x, info_box_y, 4.5 * mm, info_box_h, fill=1, stroke=0)
        c.restoreState()

        # 组装展示文本并自适应字号
        display_text = f"{name}   |   {major}" if (name and major) else (name or major)
        font_size = 26
        max_text_w = info_box_w - 20 * mm
        while pdfmetrics.stringWidth(display_text, ch_font, font_size) > max_text_w and font_size > 16:
            font_size -= 1

        c.setFillColorRGB(0.05, 0.05, 0.05)
        c.setFont(ch_font, font_size)
        c.drawCentredString(cx + 1.5 * mm, info_box_y + (info_box_h - font_size * 0.78) / 2.0, display_text)
    else:
        # 空座位：虚线圆角框 + 备用席提示
        c.setFillColorRGB(0.98, 0.98, 0.98)
        c.setStrokeColorRGB(0.55, 0.55, 0.55)
        c.setLineWidth(1.0)
        c.setDash(5, 4)
        c.roundRect(info_box_x, info_box_y, info_box_w, info_box_h, 3 * mm, fill=1, stroke=1)
        c.setDash()

        c.setFillColorRGB(0.5, 0.5, 0.5)
        c.setFont(ch_font, 15)
        c.drawCentredString(cx, info_box_y + 9 * mm, "备用 / 现场签到席位（请正楷填写姓名与专业）")

    # 6. 底部极小角标（页脚防伪/编号）
    c.setFillColorRGB(0.45, 0.45, 0.45)
    c.setFont(en_font, 7.5)
    c.drawString(card_x + 6 * mm, card_y + 3.5 * mm, f"ID: USTS-PC13-{seat}")
    c.drawRightString(card_x + card_w - 6 * mm, card_y + 3.5 * mm, "GOOD LUCK & HAVE FUN  //  0x00")


def generate_pdf(csv_path, output_path, ch_font, en_font):
    pw, ph = landscape(A4)
    c = canvas.Canvas(output_path, pagesize=landscape(A4))
    c.setTitle(CONTEST_TITLE + " — 座位牌")
    c.setAuthor("苏州科技大学")

    count = 0
    with open(csv_path, "r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            seat = row["座位号"].strip()
            name = row.get("姓名", "").strip()
            major = row.get("专业", "").strip()
            if not seat:
                continue
            draw_card(c, pw, ph, seat, name, major, ch_font, en_font)
            c.showPage()
            count += 1

    c.save()
    return count


# ============================================================
#  主函数
# ============================================================
def main():
    print(f"{'=' * 52}")
    print(f"  {CONTEST_TITLE}")
    print(f"  座位牌批量生成工具（极客美化版）")
    print(f"{'=' * 52}")

    ch_font, en_font = register_fonts()

    if os.path.exists(XLSX_FILE):
        if os.path.exists(CSV_FILE):
            os.remove(CSV_FILE)
        print("\n[1/2] 从 Excel 生成选手数据...")
        generate_csv_from_xlsx()
    elif os.path.exists(CSV_FILE):
        print(f"\n[1/2] 未找到 {os.path.basename(XLSX_FILE)}，直接读取现有 {os.path.basename(CSV_FILE)}...")
    else:
        print(f"\n错误：请先准备 {os.path.basename(XLSX_FILE)} 或 {os.path.basename(CSV_FILE)}（可参考 participants.example.csv）")
        sys.exit(1)

    print("[2/2] 生成座位牌 PDF...")
    count = generate_pdf(CSV_FILE, OUTPUT_PDF, ch_font, en_font)

    print(f"\n  ✓ 完成！共 {count} 张座位牌")
    print(f"  输出: {OUTPUT_PDF}")
    print(f"\n  打印建议: A4 横向 · 黑白激光打印 · 缩放 100%（实际大小）")
    print(f"{'=' * 52}")


if __name__ == "__main__":
    main()