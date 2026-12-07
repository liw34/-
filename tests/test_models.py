"""第 8、9 章：项目、运动员、成绩和异常对象。"""

import pytest

from sports_meet.models import Athlete, Event, FieldEvent, Issue, Result, TrackEvent

POINTS_RULE = {1: 5, 2: 3, 3: 1}


def make_track():
    """创建校纪录为 11.40 秒的男子 100 米项目。"""
    return TrackEvent("E101", "男子100米", "男", "秒", "11.40")


def make_field():
    """创建校纪录为 6.85 米的男子跳远项目。"""
    return FieldEvent("E201", "男子跳远", "男", "米", "6.85")


def test_track_event_sorts_by_time_ascending():
    event = make_track()
    assert event.sort_desc() is False
    assert event.is_better(11.32, 11.45) is True
    assert event.is_better(11.45, 11.32) is False


def test_field_event_sorts_by_distance_descending():
    event = make_field()
    assert event.sort_desc() is True
    assert event.is_better(6.42, 6.18) is True
    assert event.is_better(6.18, 6.42) is False


def test_record_is_read_and_written_through_methods():
    event = make_track()
    assert event.get_record() == 11.40
    event.set_record("11.20")
    assert event.get_record() == 11.2
    event.set_record("")
    assert event.get_record() is None
    # 校纪录是私有属性，类外不能直接访问。
    assert not hasattr(event, "__record")


def test_set_record_rejects_text_and_non_positive_values():
    event = make_track()
    for value in ("abc", 0, -1):
        with pytest.raises(ValueError):
            event.set_record(value)


def test_create_returns_subclass_by_category():
    track = Event.create({
        "项目编号": "E101", "项目名称": "男子100米", "类别": "径赛",
        "性别": "男", "单位": "秒", "校纪录": "11.40",
    })
    field = Event.create({
        "项目编号": "E201", "项目名称": "男子跳远", "类别": "田赛",
        "性别": "男", "单位": "米", "校纪录": "6.85",
    })
    assert isinstance(track, TrackEvent)
    assert isinstance(field, FieldEvent)
    assert track.category == "径赛"
    assert field.get_record() == 6.85


def test_create_rejects_unknown_category():
    row = {
        "项目编号": "E301", "项目名称": "男子游泳", "类别": "水上项目",
        "性别": "男", "单位": "秒", "校纪录": "",
    }
    with pytest.raises(ValueError, match="未知的项目类别"):
        Event.create(row)


def test_points_for_rank_uses_points_rule():
    assert Event.points_for_rank(1, POINTS_RULE) == 5
    assert Event.points_for_rank(3, POINTS_RULE) == 1
    assert Event.points_for_rank(4, POINTS_RULE) == 0


def test_str_shows_attributes():
    assert str(make_track()) == "E101 男子100米（径赛，男，单位：秒）"
    athlete = Athlete("S-2026-001", "张伟", "一班", "男")
    assert str(athlete) == "S-2026-001 张伟（一班，男）"
    result = Result("S-2026-001", "E101", 11.32, "成绩公告.pdf")
    assert str(result) == "S-2026-001 E101 11.32（成绩公告.pdf）"
    issue = Issue("重复", "终点记录.csv 第 11 行", "与已有记录重复")
    assert str(issue) == "【重复】终点记录.csv 第 11 行：与已有记录重复"


def test_issue_to_dict_uses_chinese_keys():
    issue = Issue("成绩异常", "终点记录.csv 第 13 行", "成绩格式错误", "S-2026-018", "男子100米")
    assert issue.to_dict() == {
        "类别": "成绩异常",
        "来源": "终点记录.csv 第 13 行",
        "原因": "成绩格式错误",
        "学号": "S-2026-018",
        "项目": "男子100米",
    }
