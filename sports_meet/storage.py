"""用 JSON 保存和读取处理结果，用 logging 记录运行情况。

学生任务：补全本文件中标注 TODO 的函数，其余代码已提供。
"""

import json
import logging


def setup_logging(log_path):
    """把日志追加写入指定文件。force=True 保证重复调用时改用新的日志文件。"""
    logging.basicConfig(
        filename=log_path,
        filemode="a",
        encoding="utf-8",
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        force=True,
    )


def save_snapshot(path, rows, issue_rows):
    """把明细行和异常行保存为 JSON 文件。

    提示：数据写成 {"成绩明细": rows, "异常清单": issue_rows}，
    再用 json.dump(数据, 文件, ensure_ascii=False, indent=2)。
    """
    # TODO 28
    raise NotImplementedError("TODO 28：save_snapshot 尚未实现")


def load_snapshot(path):
    """读取 JSON 快照，返回 (明细行列表, 异常行列表)。

    文件不是合法 JSON 或缺少必要的键时抛出 ValueError。

    提示：用 json.load(文件) 读取；用 try/except 捕获 json.JSONDecodeError；
    读到的字典必须同时包含「成绩明细」和「异常清单」。
    """
    # TODO 29
    raise NotImplementedError("TODO 29：load_snapshot 尚未实现")
