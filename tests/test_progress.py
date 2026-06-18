from __future__ import annotations

from pathlib import Path

import pytest

from benchmarks._lib import CommandStep, run_steps
from benchtestkit.core.benchmark import RunContext
from benchtestkit.core.progress import ProgressReporter, Verbosity
from benchtestkit.io.progress import make_reporter


class _RecordingReporter(ProgressReporter):
    def __init__(self) -> None:
        self.messages: list[str] = []

    def emit(self, message: str) -> None:
        self.messages.append(message)


def _context(tmp_path: Path, reporter: ProgressReporter) -> RunContext:
    return RunContext(
        run_id="test",
        output_dir=tmp_path,
        config={},
        reporter=reporter,
    )


def test_run_steps_emits_step_progress(tmp_path: Path) -> None:
    reporter = _RecordingReporter()
    run_steps(
        _context(tmp_path, reporter),
        [
            CommandStep(command="echo first"),
            CommandStep(command="echo second"),
        ],
    )
    starts = [m for m in reporter.messages if "step 1/2:" in m]
    assert any("echo first" in m for m in starts)
    assert any("done (exit 0)" in m for m in reporter.messages)


def test_run_steps_default_context_is_silent(tmp_path: Path) -> None:
    context = RunContext(run_id="test", output_dir=tmp_path, config={})
    raw = run_steps(context, [CommandStep(command="echo hello")])
    assert raw.exit_code == 0


def test_make_reporter_silent_drops_messages(
    capsys: pytest.CaptureFixture[str],
) -> None:
    reporter = make_reporter(Verbosity.SILENT)
    reporter.emit("should not appear")
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""


def test_make_reporter_verbose_writes_to_stderr(
    capsys: pytest.CaptureFixture[str],
) -> None:
    reporter = make_reporter(Verbosity.VERBOSE)
    reporter.emit("hello progress")
    captured = capsys.readouterr()
    assert "hello progress" in captured.err
    assert captured.out == ""
