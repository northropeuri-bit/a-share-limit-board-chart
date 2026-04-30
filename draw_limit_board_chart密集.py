import re
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


# =========================
# 1. 基础配置
# =========================

# Excel 文件名：如果你的文件名不同，只改这一行
input_file = "2025年1-5月主板最高连板统计.xlsx"

# 新输出图片名：避免覆盖已有图片
output_file = "2025年1-5月A股主板最高连板高度变化图_全日期竖虚线增强版.png"
output_pdf = "2025年1-5月A股主板最高连板高度变化图_全日期竖虚线增强版.pdf"

# 中文字体设置
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Arial Unicode MS"]
plt.rcParams["axes.unicode_minus"] = False


# =========================
# 2. 读取 Excel
# =========================

df = pd.read_excel(input_file)

# 去掉表头前后空格，防止“交易日期 ”这种隐藏问题
df.columns = [str(c).strip() for c in df.columns]

date_col = "交易日期"
height_col = "当日主板最高连板数"
stock_col = "最高板股票（及代码）"

# 检查必要列
required_cols = [date_col, height_col, stock_col]
missing_cols = [c for c in required_cols if c not in df.columns]
if missing_cols:
    raise ValueError(f"Excel 缺少必要列：{missing_cols}\n当前表头为：{list(df.columns)}")

# 数据格式处理
df[date_col] = pd.to_datetime(df[date_col])
df[height_col] = pd.to_numeric(df[height_col], errors="coerce")

# 按日期排序
df = df.sort_values(date_col).reset_index(drop=True)

# 横轴用序号，便于精细控制
x = list(range(len(df)))
y = df[height_col]


# =========================
# 3. 文本处理函数
# =========================

def extract_stock_name(text):
    """
    从“股票简称（代码）”中提取股票简称。
    例如：
    美邦股份（605033） -> 美邦股份

    如果当天并列：
    A股（000001）、B股（600000）
    -> A股、B股
    """
    if pd.isna(text):
        return ""

    text = str(text).strip()

    # 删除括号中的代码（支持中英文括号）
    text = re.sub(r"[（(].*?[）)]", "", text)

    # 统一分隔符
    text = text.replace("，", "、").replace(",", "、").replace("/", "、")

    return text.strip()


def vertical_text(text):
    """
    将股票名转成竖排文本。
    如果有多只并列股票，则每只单独竖排，中间空一行。
    """
    if not text:
        return ""

    parts = [p.strip() for p in text.split("、") if p.strip()]
    vertical_parts = []

    for p in parts:
        vertical_parts.append("\n".join(list(p)))

    return "\n\n".join(vertical_parts)


df["股票简称"] = df[stock_col].apply(extract_stock_name)
df["竖排股票名"] = df["股票简称"].apply(vertical_text)


# =========================
# 4. 开始画图
# =========================

# 超宽横图：保证每个交易日日期都能显示
# 如果以后做全年图，可适当继续调大倍数，比如 0.42 或 0.45
fig_width = max(32, len(df) * 0.36)
fig_height = 8.8

fig, ax = plt.subplots(figsize=(fig_width, fig_height), dpi=300)

main_color = "#B33434"


# =========================
# 5. 画每个日期的竖虚线
# =========================

for i, height in enumerate(y):
    if pd.notna(height):
        ax.vlines(
            x=i,
            ymin=0,
            ymax=height,
            color="#C9C9C9",
            linestyle="--",
            linewidth=0.65,
            alpha=0.8,
            zorder=0
        )


# =========================
# 6. 画红色折线
# =========================

ax.plot(
    x,
    y,
    color=main_color,
    linewidth=2.6,
    marker="o",
    markersize=3.8,
    zorder=3
)


# =========================
# 7. 添加连板数和股票名
# =========================

for i, row in df.iterrows():
    height = row[height_col]
    stock_label = row["竖排股票名"]

    if pd.isna(height):
        continue

    # 连板数
    ax.text(
        i,
        height + 0.08,
        str(int(height)),
        color=main_color,
        fontsize=9,
        fontweight="bold",
        ha="center",
        va="bottom",
        zorder=4
    )

    # 股票名竖排
    ax.text(
        i,
        height + 0.45,
        stock_label,
        color=main_color,
        fontsize=9,
        fontweight="bold",
        ha="center",
        va="bottom",
        linespacing=1.05,
        zorder=4
    )


# =========================
# 8. 标题和纵轴
# =========================

ax.set_title(
    "2025年1—5月A股主板最高连板高度变化",
    fontsize=20,
    fontweight="bold",
    pad=28
)

ax.set_ylabel("当日主板最高连板数", fontsize=13)

max_height = int(df[height_col].max())

# 纵轴你说保持现状即可，这里只做适度留白
ax.set_ylim(0, max_height + 3)
ax.set_yticks(range(0, max_height + 2))


# =========================
# 9. 横轴：每天日期都显示
# =========================

tick_positions = list(range(len(df)))
tick_labels = df[date_col].dt.strftime("%Y%m%d")

ax.set_xticks(tick_positions)
ax.set_xticklabels(
    tick_labels,
    rotation=55,
    ha="right",
    fontsize=8
)


# =========================
# 10. 网格与边框美化
# =========================

# 只保留横向网格；纵向阅读主要靠每天的竖虚线
ax.grid(
    True,
    which="major",
    axis="y",
    linestyle="-",
    linewidth=0.6,
    alpha=0.25
)

# 去掉上边框和右边框
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

# 左右留白
ax.set_xlim(-1, len(df))

# 自动紧凑布局
plt.tight_layout()


# =========================
# 11. 导出图片
# =========================

plt.savefig(output_file, dpi=400, bbox_inches="tight")
plt.savefig(output_pdf, bbox_inches="tight")
plt.close()

print("图片已生成：")
print(Path(output_file).resolve())
print("PDF已生成：")
print(Path(output_pdf).resolve())