import io
from pathlib import Path

import pytest

from erbsland.ansi_convert._cli import main


def test_requires_positional_input_argument() -> None:
    with pytest.raises(SystemExit) as exc_info:
        main([])
    assert exc_info.value.code == 2


def test_reads_from_file_and_writes_text_to_stdout(
    capsys: pytest.CaptureFixture[str], tmp_path: Path
) -> None:
    input_file = tmp_path / "input.txt"
    input_file.write_text("a\x1b[31mb\x1b[0m", encoding="utf-8")
    exit_code = main(["--format", "text", str(input_file)])
    assert exit_code == 0
    assert capsys.readouterr().out == "ab"


def test_writes_to_output_file(tmp_path: Path) -> None:
    input_file = tmp_path / "input.txt"
    output_file = tmp_path / "output.txt"
    input_file.write_text("hello", encoding="utf-8")
    exit_code = main(
        ["--format", "text", "--output", str(output_file), str(input_file)]
    )
    assert exit_code == 0
    assert output_file.read_text(encoding="utf-8") == "hello"


def test_reads_from_stdin(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr("sys.stdin", io.StringIO("x\x1b[31my\x1b[0m"))
    exit_code = main(["--format", "text", "-"])
    assert exit_code == 0
    assert capsys.readouterr().out == "xy"


def test_collapse_enabled_for_stdin(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(
        "sys.stdin",
        io.StringIO("h\n\x1b[2Kp [1]\n\x1b[2Kp [2]\n"),
    )
    exit_code = main(["--format", "text", "--collapse", "-"])
    assert exit_code == 0
    assert capsys.readouterr().out == "h\np [2]"


def test_no_collapse_for_stdin(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(
        "sys.stdin",
        io.StringIO("h\n\x1b[2Kp [1]\n\x1b[2Kp [2]\n"),
    )
    exit_code = main(["--format", "text", "--no-collapse", "-"])
    assert exit_code == 0
    assert capsys.readouterr().out == "h\np [1]\np [2]"
