"""第 4、12 章：学号校验、成绩换算和正文解析。"""

import pytest

from sports_meet.parsers import (
    is_student_id,
    parse_announcement,
    parse_notice,
    parse_result_text,
    parse_rules,
)


def test_is_student_id_accepts_only_full_ids():
    assert is_student_id("S-2026-001") is True
    assert is_student_id(" S-2026-036 ") is True
    for value in ("S-2026-01", "S-2026-001A", "XS-2026-001", "2026-001", "S-2026-００１"):
        assert is_student_id(value) is False


def test_parse_result_text_accepts_four_formats():
    assert parse_result_text("11.32") == 11.32
    assert parse_result_text(" 2:05.30 ") == 125.30
    assert parse_result_text("2:05.3") == 125.3
    assert parse_result_text("2:05") == 125.0
    assert parse_result_text("11秒32") == 11.32
    assert parse_result_text("11秒8") == 11.8
    assert parse_result_text("2分05秒30") == 125.30
    assert parse_result_text("6米42") == 6.42
    assert parse_result_text("5米7") == 5.7


def test_parse_result_text_rejects_invalid_values():
    for value in ("11秒832", "5米725", "abc", "", "2:5.30", "11.325", "-1", "0"):
        with pytest.raises(ValueError):
            parse_result_text(value)


def test_parse_rules_reads_date_and_points():
    text = "比赛日期：2026-04-18\n积分规则：第 1 名 5 分，第 2 名 3 分，第 3 名 1 分。"
    assert parse_rules(text) == {
        "比赛日期": "2026-04-18",
        "积分": {1: 5, 2: 3, 3: 1},
    }


def test_parse_rules_rejects_missing_or_impossible_values():
    with pytest.raises(ValueError, match="缺少比赛日期"):
        parse_rules("积分规则：第 1 名 5 分。")
    with pytest.raises(ValueError, match="比赛日期不存在"):
        parse_rules("比赛日期：2026-02-30\n积分规则：第 1 名 5 分。")
    with pytest.raises(ValueError, match="缺少积分规则"):
        parse_rules("比赛日期：2026-04-18")


def test_parse_announcement_reads_event_and_result_lines():
    text = (
        "2026年春季运动会 成绩公告\n"
        "项目：男子100米\n"
        "学号  姓名  班级  成绩\n"
        "S-2026-001\u00a0张伟  一班  11.32\n"
        "S-2026-013  赵磊  二班  11.45\n"
        "裁判长：林老师"
    )
    report = parse_announcement(text)
    assert report["event"] == "男子100米"
    assert report["results"] == [
        {
            "student_id": "S-2026-001", "name": "张伟", "class_name": "一班",
            "result": "11.32", "line": 4,
        },
        {
            "student_id": "S-2026-013", "name": "赵磊", "class_name": "二班",
            "result": "11.45", "line": 5,
        },
    ]


def test_parse_announcement_requires_event_line():
    with pytest.raises(ValueError, match="缺少项目名称"):
        parse_announcement("S-2026-001 张伟 一班 11.32")


def test_parse_notice_reads_correction_lines():
    text = (
        "关于更正比赛成绩的通知\n"
        "\n"
        "S-2026-005 男子100米 成绩由 11.90 更正为 11.50\n"
        "以上更正自公告之日起生效。\n"
    )
    assert parse_notice(text) == [
        {
            "student_id": "S-2026-005", "event": "男子100米",
            "old": "11.90", "new": "11.50", "line": 3,
        },
    ]
