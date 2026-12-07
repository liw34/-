"""用 NumPy 统计体测成绩，用 pandas 生成并导出成绩报表。

学生任务：补全本文件中标注 TODO 的函数，其余代码已提供。
"""

import numpy as np
import pandas as pd

FITNESS_ITEMS = ("50米", "立定跳远", "坐位体前屈", "一分钟跳绳")
# 学校统一加分：50米快 0.2 秒，立定跳远多 5 厘米，坐位体前屈多 1 厘米，跳绳多 10 个。
FITNESS_BONUS = np.array([-0.2, 5.0, 1.0, 10.0])
# 达标线：50米不超过 9.0 秒，其余三项不低于对应数值。
FITNESS_LIMITS = (9.0, 150.0, 5.0, 100.0)


def load_fitness_frame(path):
    """读取体测成绩并清洗，返回只含完整数值记录的 DataFrame。

    完全重复的行只保留一条；四项成绩中任意一项无法转换成数字时整行排除。

    提示：pd.read_csv(path, dtype={"学号": "string"}, encoding="utf-8-sig")；
    用 drop_duplicates() 去重；逐列用 pd.to_numeric(..., errors="coerce") 转换；
    用 dropna(subset=[四项列名]) 排除不完整的行。
    """
    # TODO 24
    raise NotImplementedError("TODO 24：load_fitness_frame 尚未实现")


def fitness_report(frame):
    """用 NumPy 统计体测成绩。

    成绩先按项目统一加分，再与达标线比较。返回字典：
    {"项目统计": [各项目统计行, ...], "总人数": n, "全部达标人数": m}。
    每个统计行包含项目、平均成绩、最好成绩、达标人数和达标率。

    提示：frame[list(FITNESS_ITEMS)].to_numpy(dtype=float) 得到二维数组。
    广播：scores + FITNESS_BONUS。按列切片 adjusted[:, 0] 取 50 米。
    平均成绩用 mean(axis=0)；50 米取最小值，其余取最大值。
    达标判断得到四个布尔数组，用 & 组合后求和即全部达标人数。
    """
    # TODO 25
    raise NotImplementedError("TODO 25：fitness_report 尚未实现")


def build_detail_frame(rows):
    """把明细行转换成 DataFrame。"""
    return pd.DataFrame(rows)


def class_summary(frame):
    """按班级汇总参赛人数、有效成绩数、积分和冠军数，按积分降序排列。

    提示：frame.groupby("班级", as_index=False).agg(
        参赛人数=("学号", "nunique"), 有效成绩数=("学号", "count"),
        积分=("积分", "sum"), 冠军数=("名次", lambda ranks: (ranks == 1).sum()),
    )，再用 sort_values("积分", ascending=False) 排序。
    """
    # TODO 26
    raise NotImplementedError("TODO 26：class_summary 尚未实现")


def export_reports(output_dir, detail, summary, issue_rows, fitness):
    """把成绩明细、班级汇总、异常清单和体测统计导出为 CSV。

    文件名依次为 成绩明细.csv、班级汇总.csv、异常清单.csv 和 体测统计.csv。

    提示：DataFrame.to_csv(路径, index=False, encoding="utf-8-sig")。
    异常清单和体测统计先用 pd.DataFrame(字典列表, columns=[列名]) 建表；
    异常清单为空时也要保留表头。
    """
    # TODO 27
    raise NotImplementedError("TODO 27：export_reports 尚未实现")


def event_pivot(detail):
    """选做：生成「班级 × 项目」的积分透视表。

    提示：detail.pivot_table(index="班级", columns="项目", values="积分",
    aggfunc="sum", fill_value=0)。
    """
    # 选做
    raise NotImplementedError("选做：event_pivot 尚未实现")


def export_excel(output_dir, detail, summary, pivot):
    """选做：把明细、班级汇总和透视表写入同一个 Excel 工作簿。

    工作表名依次为 成绩明细、班级汇总、项目积分，文件名为 成绩报表.xlsx。

    提示：用 pd.ExcelWriter(路径, engine="openpyxl")，再调用 DataFrame.to_excel()。
    """
    # 选做
    raise NotImplementedError("选做：export_excel 尚未实现")
