"""第 2、3、5、6 章：报名与成绩的校验、去重、排名和查询。"""

from collections import Counter

from sports_meet.models import Issue, Result
from sports_meet.parsers import parse_notice
from sports_meet.services import (
    apply_corrections,
    check_record,
    class_points,
    normalize_record,
    pick_field,
    rank_all,
    rank_event,
    search_rows,
)


def test_pick_field_returns_first_existing_value():
    record = {"运动员编号": " S-2026-003 ", "项目名称": None}
    assert pick_field(record, ("学号", "运动员编号")) == "S-2026-003"
    assert pick_field(record, ("项目", "项目名称")) == ""
    assert pick_field(record, ("成绩",)) == ""


def test_normalize_record_unifies_field_names():
    raw = {
        "运动员编号": "S-2026-003",
        "项目名称": "男子800米",
        "比赛成绩": "2:05.30",
        "source": "成绩表.pdf 第 1 页 表 1 第 2 行",
    }
    assert normalize_record(raw) == {
        "student_id": "S-2026-003",
        "event": "男子800米",
        "result": "2:05.30",
        "source": "成绩表.pdf 第 1 页 表 1 第 2 行",
    }


def test_build_roster_keeps_valid_rows_and_reports_five_problems(context):
    _events, _rules, athletes, _results, issues = context
    assert len(athletes) == 36
    assert athletes["S-2026-001"].event_ids == ["E101", "E201"]
    # 王强重复报名男子 100 米，项目编号只记录一次。
    assert athletes["S-2026-002"].event_ids == ["E101"]
    # 孙浩报的是女子 100 米，性别不符，报名没有成功。
    assert athletes["S-2026-018"].event_ids == ["E101"]
    reasons = [issue.reason for issue in issues if issue.category == "报名异常"]
    assert reasons == [
        "重复报名", "学号格式错误", "必填项为空：班级", "性别与项目不符", "项目不存在",
    ]


def test_check_record_returns_result_for_valid_record(context):
    events, _rules, athletes, _results, _issues = context
    record = {
        "student_id": "S-2026-007", "event": "女子100米",
        "result": "13.10", "source": "测试",
    }
    outcome = check_record(record, athletes, events)
    assert isinstance(outcome, Result)
    assert outcome.student_id == "S-2026-007"
    assert outcome.event_id == "E102"
    assert outcome.value == 13.10


def test_check_record_reports_each_problem(context):
    events, _rules, athletes, _results, _issues = context
    base = {
        "student_id": "S-2026-007", "event": "女子100米",
        "result": "13.10", "source": "测试",
    }
    cases = [
        ({**base, "student_id": "S-2026-99"}, "学号格式错误"),
        ({**base, "event": "男子200米"}, "项目不存在"),
        ({**base, "result": "abc"}, "成绩格式错误"),
        ({**base, "result": ""}, "成绩为空"),
        ({**base, "student_id": "S-2026-036", "event": "女子800米"}, "未报名"),
    ]
    for record, reason in cases:
        outcome = check_record(record, athletes, events)
        assert isinstance(outcome, Issue)
        assert outcome.category == "成绩异常"
        assert outcome.reason.startswith(reason)


def test_import_results_drops_duplicate_and_conflict(context):
    _events, _rules, _athletes, results, issues = context
    assert len(results) == 40
    # 每个学号每个项目最多一条有效成绩。
    keys = [(result.student_id, result.event_id) for result in results]
    assert len(set(keys)) == 40
    # 赵磊的男子 100 米在公告和 CSV 中成绩不同，两条都进入复核。
    assert all(
        result.student_id != "S-2026-013"
        for result in results if result.event_id == "E101"
    )
    assert Counter(issue.category for issue in issues) == {
        "报名异常": 5, "重复": 1, "冲突": 2, "成绩异常": 6,
    }


def test_apply_corrections_updates_two_and_reports_two_problems(context, data_dir):
    events, _rules, _athletes, results, _issues = context
    corrections = parse_notice((data_dir / "更正通知.txt").read_text(encoding="utf-8"))
    problems = apply_corrections(results, corrections, events)
    by_key = {(result.student_id, result.event_id): result for result in results}
    corrected = by_key[("S-2026-005", "E101")]
    assert corrected.value == 11.50
    assert corrected.source == "成绩公告.pdf 第 1 页 第 9 行（已更正）"
    assert by_key[("S-2026-020", "E102")].value == 13.05
    assert [issue.reason for issue in problems] == [
        "原成绩不符，当前成绩为 2.38", "更正对象不存在",
    ]
    assert all(issue.category == "更正异常" for issue in problems)


def test_rank_event_handles_tie_and_direction(context):
    events, rules, _athletes, results, _issues = context
    long_jump = [result for result in results if result.event_id == "E201"]
    rows = rank_event(long_jump, events["E201"], rules["积分"])
    # 张伟和赵磊同为 6.42 米，并列第一；下一名是第三名。
    assert [row["名次"] for row in rows] == [1, 1, 3, 4, 5, 6]
    assert [row["积分"] for row in rows] == [5, 5, 1, 0, 0, 0]
    assert [row["成绩"] for row in rows] == [6.42, 6.42, 6.18, 5.96, 5.84, 5.72]

    sprint = [result for result in results if result.event_id == "E101"]
    rows = rank_event(sprint, events["E101"], rules["积分"])
    # 这里的成绩尚未应用更正通知，陈杰的 11.90 秒排第四。
    assert [row["学号"] for row in rows] == [
        "S-2026-001", "S-2026-025", "S-2026-002", "S-2026-005",
        "S-2026-030", "S-2026-014", "S-2026-027",
    ]
    assert rows[0]["破纪录"] is True
    assert rows[1]["破纪录"] is False


def test_rank_all_fills_names_and_marks_records(ranked_rows):
    assert len(ranked_rows) == 40
    assert ranked_rows[0] == {
        "学号": "S-2026-001",
        "姓名": "张伟",
        "班级": "一班",
        "项目": "男子100米",
        "成绩": 11.32,
        "名次": 1,
        "积分": 5,
        "破纪录": True,
        "来源": "成绩公告.pdf 第 1 页 第 5 行",
    }
    assert [row["学号"] for row in ranked_rows if row["破纪录"]] == [
        "S-2026-001", "S-2026-007",
    ]


def test_correction_changes_ranking(ranked_rows):
    # 更正后陈杰的 11.50 秒超过马骏的 11.58 秒，升至第二名。
    sprint = [row for row in ranked_rows if row["项目"] == "男子100米"]
    assert [(row["学号"], row["名次"]) for row in sprint[:3]] == [
        ("S-2026-001", 1), ("S-2026-005", 2), ("S-2026-025", 3),
    ]


def test_class_points_totals_by_class(ranked_rows):
    assert class_points(ranked_rows) == [
        {"班级": "一班", "积分": 32, "冠军数": 5},
        {"班级": "二班", "积分": 20, "冠军数": 2},
        {"班级": "三班", "积分": 4, "冠军数": 0},
    ]


def test_search_rows_matches_id_suffix_or_name(ranked_rows):
    assert [row["学号"] for row in search_rows(ranked_rows, "005")] == ["S-2026-005"]
    assert [row["学号"] for row in search_rows(ranked_rows, "s-2026-005")] == [
        "S-2026-005",
    ]
    # 张伟参加男子 100 米和男子跳远，有两条明细。
    assert [row["项目"] for row in search_rows(ranked_rows, "张伟")] == ["男子100米", "男子跳远"]
    assert search_rows(ranked_rows, "   ") == []
    assert search_rows(ranked_rows, "S-2026-099") == []


def test_rank_all_without_results_returns_empty_list(context):
    events, rules, athletes, _results, _issues = context
    assert rank_all([], athletes, events, rules["积分"]) == []
