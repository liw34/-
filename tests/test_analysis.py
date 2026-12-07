"""第 10 章：体测统计和成绩报表。"""

import pandas as pd

from sports_meet.analysis import (
    build_detail_frame,
    class_summary,
    export_reports,
    fitness_report,
    load_fitness_frame,
)


def test_load_fitness_frame_removes_dirty_rows(data_dir):
    frame = load_fitness_frame(data_dir / "体测成绩.csv")
    # 37 行中：1 行重复、1 行漏填 50 米、1 行跳绳缺考，清洗后剩 34 行。
    assert len(frame) == 34
    assert frame["学号"].is_unique
    assert frame.isna().sum().sum() == 0
    # 带空格的数字可以正常转换。
    assert frame.loc[frame["学号"] == "S-2026-014", "立定跳远"].item() == 216


def test_fitness_report_counts_passed_students(data_dir):
    report = fitness_report(load_fitness_frame(data_dir / "体测成绩.csv"))
    assert report["总人数"] == 34
    assert report["全部达标人数"] == 15
    assert [row["项目"] for row in report["项目统计"]] == [
        "50米", "立定跳远", "坐位体前屈", "一分钟跳绳",
    ]
    assert report["项目统计"][0] == {
        "项目": "50米",
        "平均成绩": 8.6,
        "最好成绩": 7.2,
        "达标人数": 22,
        "达标率": 0.6471,
    }


def test_class_summary_matches_detail(ranked_rows):
    frame = build_detail_frame(ranked_rows)
    summary = class_summary(frame)
    assert list(summary.columns) == ["班级", "参赛人数", "有效成绩数", "积分", "冠军数"]
    # 汇总可以与明细对账。
    assert summary["有效成绩数"].sum() == len(frame)
    assert summary["积分"].sum() == frame["积分"].sum()
    assert list(summary["班级"]) == ["一班", "二班", "三班"]
    assert summary.iloc[0].to_dict() == {
        "班级": "一班", "参赛人数": 11, "有效成绩数": 15, "积分": 32, "冠军数": 5,
    }


def test_export_reports_writes_four_csv_files(tmp_path, data_dir, ranked_rows):
    frame = build_detail_frame(ranked_rows)
    summary = class_summary(frame)
    fitness = fitness_report(load_fitness_frame(data_dir / "体测成绩.csv"))
    issue_rows = [{
        "类别": "重复", "来源": "终点记录.csv 第 11 行", "原因": "与已有记录重复",
        "学号": "S-2026-001", "项目": "男子100米",
    }]
    export_reports(tmp_path, frame, summary, issue_rows, fitness)

    for name in ("成绩明细.csv", "班级汇总.csv", "异常清单.csv", "体测统计.csv"):
        assert (tmp_path / name).is_file()
    exported = pd.read_csv(tmp_path / "成绩明细.csv", encoding="utf-8-sig")
    assert len(exported) == 40
    assert list(exported.columns) == list(frame.columns)
    issues = pd.read_csv(tmp_path / "异常清单.csv", encoding="utf-8-sig")
    assert list(issues.columns) == ["类别", "来源", "原因", "学号", "项目"]
    assert len(issues) == 1


def test_export_reports_keeps_headers_for_empty_issues(tmp_path, ranked_rows):
    frame = build_detail_frame(ranked_rows)
    summary = class_summary(frame)
    fitness = {"项目统计": []}
    export_reports(tmp_path, frame, summary, [], fitness)
    assert (tmp_path / "异常清单.csv").read_text(encoding="utf-8-sig").strip() == (
        "类别,来源,原因,学号,项目"
    )
