"""选做挑战：完成对应函数后再运行本文件。"""

import pandas as pd

from sports_meet.analysis import (
    build_detail_frame,
    class_summary,
    event_pivot,
    export_excel,
)
from sports_meet.models import FieldEvent, TrackEvent
from sports_meet.parsers import mask_phone, parse_log


def test_parse_log_counts_failures_and_bad_lines(data_dir):
    assert parse_log(data_dir / "检录日志.log") == {
        "解析成功": 9,
        "异常行": [9, 10],
        "失败次数": {"男子800米": 1, "男子跳远": 1},
    }


def test_mask_phone_keeps_head_and_tail():
    text = "联系人：13800138000，工单编号：113800138000"
    masked, count = mask_phone(text)
    assert masked == "联系人：138****8000，工单编号：113800138000"
    assert count == 1


def test_format_value_shows_minutes_and_seconds():
    assert TrackEvent("E103", "男子800米", "男", "秒").format_value(125.3) == "2分05.30秒"
    assert TrackEvent("E101", "男子100米", "男", "秒").format_value(11.32) == "11.32秒"
    assert FieldEvent("E201", "男子跳远", "男", "米").format_value(6.42) == "6.42 米"


def test_event_pivot_shows_points_by_class_and_event(ranked_rows):
    pivot = event_pivot(build_detail_frame(ranked_rows))
    assert pivot.loc["一班", "男子100米"] == 8
    assert pivot.loc["二班", "女子100米"] == 6
    assert pivot.loc["三班", "男子800米"] == 1
    assert pivot.loc["三班", "女子100米"] == 0


def test_export_excel_writes_three_sheets(tmp_path, ranked_rows):
    detail = build_detail_frame(ranked_rows)
    summary = class_summary(detail)
    export_excel(tmp_path, detail, summary, event_pivot(detail))
    book = pd.read_excel(tmp_path / "成绩报表.xlsx", sheet_name=None)
    assert set(book) == {"成绩明细", "班级汇总", "项目积分"}
    assert len(book["成绩明细"]) == 40
