# 校赛座位牌批量生成工具

本目录保留了第十三届校赛现场座位牌批量生成脚本 `generate_seat_cards.py`（基于 ReportLab 生成 A4 横向黑白激光打印友好 PDF）。

> **隐私说明**：所有真实选手报名表、学号、姓名、手机号、座位表与已生成的座位牌 PDF 均已脱敏移除，不包含在本仓库中。

## 使用方法

1. 安装依赖：
   ```powershell
   pip install reportlab openpyxl
   ```
2. 准备数据文件（二选一）：
   - 将报名表命名为 `校赛报名.xlsx` 放在本目录下（需包含 `姓名`、`专业班级`、`座位` 列，可选 `退赛` 列）；
   - 或直接复制 `participants.example.csv` 为 `participants.csv` 并填入脱敏/现场数据。
3. 生成座位牌 PDF：
   ```powershell
   python generate_seat_cards.py
   ```
   将在当前目录生成 `seat_cards.pdf`。
