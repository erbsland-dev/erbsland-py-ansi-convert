from pathlib import Path

from erbsland.ansi_convert import Terminal


def test_plain_text_output() -> None:
    terminal = Terminal(width=10, height=3, back_buffer_height=5)
    terminal.write("hello")
    assert terminal.to_text() == "hello"


def test_carriage_return_overwrite() -> None:
    terminal = Terminal(width=10, height=3, back_buffer_height=5)
    terminal.write("abc\rZ")
    assert terminal.to_text() == "Zbc"


def test_scrollback_is_preserved() -> None:
    terminal = Terminal(width=5, height=2, back_buffer_height=5)
    terminal.write("line1\nline2\nline3")
    assert terminal.to_text() == "line1\nline2\nline3"


def test_sgr_color_and_reset_in_ansi_output() -> None:
    terminal = Terminal(width=20, height=3)
    terminal.write("\x1b[31mred\x1b[0m plain")
    output = terminal.to_ansi(esc_char="^")
    assert output == "^[31mred^[39m plain"


def test_html_output_uses_prefix_classes() -> None:
    terminal = Terminal(width=20, height=3)
    terminal.write("\x1b[1;34mBlue\x1b[0m")
    html = terminal.to_html(class_prefix="demo")
    assert html.startswith('<div class="demo-block"><pre>')
    assert 'class="demo-bold demo-blue"' in html
    assert html.endswith("</pre></div>")


def test_erase_in_line() -> None:
    terminal = Terminal(width=10, height=3)
    terminal.write("abcdef\x1b[3D\x1b[K")
    assert terminal.to_text() == "abc"


def test_erase_saved_lines() -> None:
    terminal = Terminal(width=5, height=2, back_buffer_height=5)
    terminal.write("row1\nrow2\nrow3")
    terminal.write("\x1b[3J")
    assert terminal.to_text() == "row2\nrow3"


def test_save_restore_cursor_dec() -> None:
    terminal = Terminal(width=10, height=3)
    terminal.write("abc\x1b7XY\x1b8Z")
    assert terminal.to_text() == "abcZY"


def test_private_mode_cursor_visibility() -> None:
    terminal = Terminal(width=10, height=3)
    terminal.write("\x1b[?25l")
    assert terminal.cursor.visible is False
    terminal.write("\x1b[?25h")
    assert terminal.cursor.visible is True


def test_private_mode_alternate_buffer_restore() -> None:
    terminal = Terminal(width=10, height=3)
    terminal.write("main")
    terminal.write("\x1b[?1049halt")
    assert terminal.to_text() == "alt"
    terminal.write("\x1b[?1049l")
    assert terminal.to_text() == "main"


def test_cursor_position_report() -> None:
    terminal = Terminal(width=10, height=3)
    terminal.write("AB\x1b[6n")
    assert terminal.responses == ["\x1b[1;3R"]


def test_progress_updates_after_2k_are_collapsed() -> None:
    terminal = Terminal(width=80, height=10)
    terminal.write(
        "header\n" "\x1b[2Kreading... [ 12%]\n" "\x1b[2Kreading... [ 50%]\n" "\x1b[2Kreading... [100%]\n" "footer",
        collapse_capture_updates=True,
    )
    assert terminal.to_text() == "header\nreading... [100%]\nfooter"


def test_first_newline_before_progress_block_is_kept() -> None:
    terminal = Terminal(width=80, height=10)
    terminal.write("line1\n\x1b[2Kprogress\nline3", collapse_capture_updates=True)
    assert terminal.to_text() == "line1\nprogress\nline3"


def test_double_newline_after_2k_progress_collapses_to_single_newline() -> None:
    terminal = Terminal(width=80, height=10)
    terminal.write("head\n\x1b[2Kprogress\n\nnext", collapse_capture_updates=True)
    assert terminal.to_text() == "head\nprogress\nnext"


def test_progress_updates_are_not_collapsed_by_default() -> None:
    terminal = Terminal(width=80, height=10)
    terminal.write(
        "header\n" "\x1b[2Kreading... [ 12%]\n" "\x1b[2Kreading... [ 50%]\n" "\x1b[2Kreading... [100%]\n" "footer"
    )
    assert terminal.to_text() == ("header\nreading... [ 12%]\nreading... [ 50%]\nreading... [100%]\nfooter")


def test_write_file_preserves_carriage_returns_for_non_transcript(
    tmp_path: Path,
) -> None:
    terminal = Terminal(width=80, height=10)
    capture = tmp_path / "capture.txt"
    capture.write_bytes(b"abc\rZ")
    terminal.writeFile(capture)
    assert terminal.to_text() == "Zbc"


def test_write_file_accepts_string_path(tmp_path: Path) -> None:
    terminal = Terminal(width=80, height=10)
    capture = tmp_path / "capture.txt"
    capture.write_bytes(b"abc\rZ")
    terminal.writeFile(str(capture))
    assert terminal.to_text() == "Zbc"


def test_write_file_auto_handles_cr_only_transcript(tmp_path: Path) -> None:
    terminal = Terminal(width=80, height=10)
    capture = tmp_path / "capture.txt"
    capture.write_bytes(b"line1\r\x1b[2Kprogress [ 12%]\r\x1b[2Kprogress [100%]\rfinal")
    terminal.writeFile(capture)
    assert terminal.to_text() == "line1\nprogress [100%]\nfinal"
