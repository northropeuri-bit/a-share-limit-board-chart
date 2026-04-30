import pandas as pd
import matplotlib.pyplot as plt
import re
from pathlib import Path

# =========================
# 1. 基础配置
# =========================

input_file = "2025年1-5月主板最高连板统计.xlsx"
output_file = "2025年1-5月A股主板最高连板高度变化图.png"

# Windows 常用中文字体
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Arial Unicode MS"]
plt.rcParams["axes.unicode_minus"] = False

# =========================
# 2. 读取 Excel
# =========================

df = pd.read_excel(input_file)

# 去掉表头可能存在的空格
df.columns = [str(c).strip() for c in df.columns]

# 统一字段名
date_col = "交易日期"
height_col = "当日主板最高连板数"
stock_col = "最高板股票（及代码）"

df[date_col] = pd.to_datetime(df[date_col])
df = df.sort_values(date_col).reset_index(drop=True)

# 转换数值
df[height_col] = pd.to_numeric(df[height_col], errors="coerce")

# 横轴使用序号，比直接用日期更好控制标签密度
x = range(len(df))
y = df[height_col]

# =========================
# 3. 文本处理函数
# =========================

def extract_stock_name(text):
    """
    从“股票简称（代码）”中提取股票简称。
    例如：中百集团（000759） -> 中百集团
    """
    if pd.isna(text):
        return ""
    text = str(text)
    text = re.sub(r"[（(].*?[）)]", "", text)
    return text.strip()

def vertical_text(text):
    """
    将中文股票名转为竖排。
    例如：中百集团 -> 中\n百\n集\n团
    """
    if not text:
        return ""
    return "\n".join(list(text))

df["股票简称"] = df[stock_col].apply(extract_stock_name)
df["竖排股票名"] = df["股票简称"].apply(vertical_text)

# =========================
# 4. 开始画图
# =========================

fig_width = max(18, len(df) * 0.22)
fig_height = 8

fig, ax = plt.subplots(figsize=(fig_width, fig_height), dpi=200)

main_color = "#B33434"

ax.plot(
    x,
    y,
    color=main_color,
    linewidth=2.5,
    marker="o",
    markersize=3.5
)

# =========================
# 5. 添加连板数和股票名标签
# =========================

for i, row in df.iterrows():
    height = row[height_col]
    stock_label = row["竖排股票名"]

    if pd.isna(height):
        continue

    # 连板数字，放在折线点旁边
    ax.text(
        i,
        height + 0.08,
        str(int(height)),
        color=main_color,
        fontsize=9,
        fontweight="bold",
        ha="center",
        va="bottom"
    )

    # 股票名竖排，放在数字上方
    ax.text(
        i,
        height + 0.45,
        stock_label,
        color=main_color,
        fontsize=9,
        fontweight="bold",
        ha="center",
        va="bottom",
        linespacing=1.05
    )

# =========================
# 6. 坐标轴与网格美化
# =========================

ax.set_title(
    "2025年1-5月A股主板最高连板高度变化",
    fontsize=18,
    fontweight="bold",
    pad=25
)

ax.set_ylabel("当日主板最高连板数", fontsize=12)

# 纵轴范围：根据最高连板数自动留白
max_height = int(df[height_col].max())
ax.set_ylim(0, max_height + 4)

ax.set_yticks(range(0, max_height + 2))

# 横轴日期标签：每隔若干天显示一次，避免太密
tick_step = 5
tick_positions = list(range(0, len(df), tick_step))
tick_labels = df.loc[tick_positions, date_col].dt.strftime("%Y%m%d")

ax.set_xticks(tick_positions)
ax.set_xticklabels(tick_labels, rotation=45, ha="right", fontsize=9)

# 网格
ax.grid(True, which="major", axis="both", linestyle="-", linewidth=0.6, alpha=0.25)

# 去掉上边框和右边框
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

# 左右留白
ax.set_xlim(-1, len(df))

plt.tight_layout()

# =========================
# 7. 导出高清图片
# =========================

plt.savefig(output_file, dpi=300, bbox_inches="tight")
plt.close()

print(f"图片已生成：{Path(output_file).resolve()}")