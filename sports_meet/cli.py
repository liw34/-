"""终端入口：运行处理流程，并提供查询菜单。

学生任务：补全本文件中标注 TODO 的函数，其余代码已提供。
"""

import logging
from pathlib import Path

from .analysis import (
    build_detail_frame,
    class_summary,
    export_reports,
    fitness_report,
    load_fitness_frame,
)
from .parsers import parse_log, parse_notice
from .readers import read_all_results, read_events, read_roster
from .services import (
    apply_corrections,
    build_events,
    build_roster,
    class_points,
    import_results,
    rank_all,
    search_rows,
)
from .storage import load_snapshot, save_snapshot, setup_logging

def find_project_dir():
    """向上查找包含 data 素材目录的项目根目录。"""
    for folder in Path(__file__).resolve().parents:
        if (folder / "data").is_dir():
            return folder
    raise FileNotFoundError("找不到 data 素材目录")


PROJECT_DIR = find_project_dir()
DATA_DIR = PROJECT_DIR / "data"
OUTPUT_DIR = PROJECT_DIR / "output"
SNAPSHOT = OUTPUT_DIR / "snapshot.json"


def pad(text, width):
    """按终端显示宽度补齐空格：汉字和全角符号占两列。"""
    shown = sum(2 if ord(char) > 127 else 1 for char in text)
    return text + " " * max(width - shown, 0)


def show_menu():
    """打印查询菜单。"""
    print("=" * 40)
    print("校园运动会成绩管理系统")
    print("1. 按学号或姓名查询成绩")
    print("2. 按项目查看排名")
    print("3. 按班级查看积分")
    print("4. 查看异常清单")
    # 选做：完成 parse_log() 后，在下面增加一行 print("5. 查看检录日志统计")。
    print("0. 退出")
    print("=" * 40)


def print_rows(rows):
    """按表格形式打印明细行。"""
    if not rows:
        print("没有符合条件的记录。")
        return
    header = pad("学号", 12) + pad("姓名", 8) + pad("班级", 8) + pad("项目", 16)
    print(header + f"{'成绩':>8}{'名次':>6}{'积分':>6}  来源")
    for row in rows:
        line = pad(row["学号"], 12) + pad(row["姓名"], 8) + pad(row["班级"], 8)
        line += pad(row["项目"], 16)
        line += f"{row['成绩']:>8.2f}{row['名次']:>6}{row['积分']:>6}  {row['来源']}"
        print(line)


def show_student(rows, keyword):
    """按学号或姓名查询并打印成绩。"""
    print_rows(search_rows(rows, keyword))


def show_event(rows, event_name):
    """打印指定项目的排名。"""
    print_rows([row for row in rows if row["项目"] == event_name.strip()])


def show_classes(rows):
    """打印各班积分和冠军数。"""
    for item in class_points(rows):
        print(f"{item['班级']}：{item['积分']} 分，冠军 {item['冠军数']} 项")


def show_issues(issue_rows):
    """打印异常清单。"""
    if not issue_rows:
        print("没有异常记录。")
        return
    for row in issue_rows:
        print(f"【{row['类别']}】{row['来源']}：{row['原因']}")


def show_log_stats(log_path):
    """选做：打印检录日志的解析结果。"""
    report = parse_log(log_path)
    print(f"解析成功 {report['解析成功']} 行，异常行 {report['异常行']}")
    for event_name, count in sorted(report["失败次数"].items()):
        print(f"{event_name}：失败 {count} 次")


def run_pipeline(data_dir, output_dir):
    """导入素材、处理成绩、导出报表，返回 (明细行, 异常行)。

    处理顺序：读取秩序册和报名表 → 读取三类成绩 → 校验、去重和冲突复核
    → 应用更正通知 → 排名计分 → 统计体测成绩 → 导出 CSV → 保存快照。

    提示：按顺序调用各模块已完成的函数，用 logging.info() 记录导入概况，
    用 logging.warning() 记录每条异常。异常对象用 to_dict() 转成异常行。
    """
    # TODO 30
    raise NotImplementedError("TODO 30：run_pipeline 尚未实现")


def main():
    """运行流程或读取快照，然后进入查询菜单。"""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    if SNAPSHOT.exists():
        answer = input("检测到上次保存的结果，是否直接读取？(y/n)：").strip().lower()
    else:
        answer = "n"

    if answer == "y":
        try:
            rows, issue_rows = load_snapshot(SNAPSHOT)
        except ValueError as error:
            print(f"{error}。请删除该文件后重新运行。")
            return
        print(f"已读取 {len(rows)} 条成绩和 {len(issue_rows)} 条异常。")
    else:
        rows, issue_rows = run_pipeline(DATA_DIR, OUTPUT_DIR)
        print(f"处理完成：{len(rows)} 条成绩，{len(issue_rows)} 条异常。")

    while True:
        show_menu()
        choice = input("请输入菜单编号：").strip()
        if choice == "1":
            show_student(rows, input("请输入学号或姓名："))
        elif choice == "2":
            show_event(rows, input("请输入项目名称："))
        elif choice == "3":
            show_classes(rows)
        elif choice == "4":
            show_issues(issue_rows)
        # 选做：完成 parse_log() 后，取消下面两行的注释。
        # elif choice == "5":
        #     show_log_stats(DATA_DIR / "检录日志.log")
        elif choice == "0":
            print("已退出。")
            break
        else:
            print("没有这个菜单编号，请重新输入。")


if __name__ == "__main__":
    main()
