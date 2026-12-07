"""第 13、14 章：完整流程联调，并与预期报表对照。"""

import logging

import pandas as pd
import pytest

from sports_meet.cli import run_pipeline

REPORTS = ("成绩明细.csv", "班级汇总.csv", "异常清单.csv", "体测统计.csv")


@pytest.fixture(autouse=True)
def close_logging():
    """每个测试结束后关闭日志文件，避免临时目录被占用。"""
    yield
    logging.shutdown()


def test_run_pipeline_exports_reports_and_snapshot(tmp_path, data_dir):
    rows, issue_rows = run_pipeline(data_dir, tmp_path)
    assert len(rows) == 40
    assert len(issue_rows) == 16
    assert (tmp_path / "snapshot.json").is_file()
    assert (tmp_path / "run.log").is_file()
    for name in REPORTS:
        assert (tmp_path / name).is_file()


def test_run_pipeline_matches_expected_reports(tmp_path, data_dir):
    run_pipeline(data_dir, tmp_path)
    expected_dir = data_dir.parent / "expected"
    for name in REPORTS:
        actual = pd.read_csv(
            tmp_path / name, encoding="utf-8-sig", dtype={"学号": "string"}
        )
        expected = pd.read_csv(
            expected_dir / name, encoding="utf-8-sig", dtype={"学号": "string"}
        )
        pd.testing.assert_frame_equal(actual, expected, check_dtype=False)
