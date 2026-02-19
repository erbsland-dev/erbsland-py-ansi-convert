# Overall Design

## class ScreenBuffer = a virtual screen and a back-buffer.
- Is a configurable screen width and height.
- Is a back-buffer with the same with and a configurable height.
- Supports scrolling, etc. what's required for ANSI terminal emulation.

## class Character = a single character on the screen.
- Each character on the screen and in the back-buffer:
  - is one visual Unicode character (combined characters possible?)
  - Has an ANSI background and foreground color
  - Has all visual ANSI attributes (see code snippet below)

## class Cursor = the cursor on the screen.
- Has an x and y position on the screen.
- Can be moved to any position on the screen.
- Has all ANSI states.

## class ANSIParser = parses ANSI escape sequences and applies them to the cursor, screen, back-buffer.
- Supports all ANSI escape sequences as specified below.
- Ignores unknown escape sequences, or reports them as warnings.

## class Terminal = the terminal emulator.
- Has a Screen (ScreenBuffer) and a Cursor, default 120x40.
- Has a back-buffer (ScreenBuffer), default 120x2000.
- Has an ANSIParser.

## class Converter = Base class for converting the current terminal state and back-buffer to a given format.

## class AnsiConverter = converts the current terminal state and back-buffer to Text with ANSI escape sequences.
- Option to replace the ESC character with a custom character, e.g. `␛`
- Producing a compact static output with redundancies removed.

## class HtmlConverter = converts the current terminal state and back-buffer to HTML.
- Convert the screen and back-buffer to HTML.
- Customizable CSS class prefix, default `erbsland-ansi`.
- Encloses the output in `<div class="{prefix}-block"><pre>...</pre></div>` elements.
- Uses `<span class="{prefix}-{color/formatting}">` elements for the ansi colors and formatting.
- Produces a compact static output with redundancies removed.
  - Only starts a new span when attributes of the text changes.
  - Avoids nested spans to allow for easy styling.

## class TextConverter = converts the current terminal state and back-buffer to plain text.
- Produces a compact static output with redundancies removed and no ANSI formatting.

# Library Usage
## API

```python
from erbsland.ansi_convert import Terminal
from pathlib import Path
terminal = Terminal(120, 40)
terminal.write(Path("path/to/file.txt").read_text())
output = Path("path/to/output.txt")
output.write_text(terminal.to_ansi())
# or
output.write_text(terminal.to_ansi(esc_char='␛'))
# or
output.write_text(terminal.to_html(class_prefix="my-custom-prefix"))
# or
output.write_text(terminal.to_text())
```

# Required Terminal Emulation Support

Requires Python `str` with Unicode - character conversion is in the responsibility of the user.

## General ASCII Codes

| Name  | decimal | octal | hex  | C-escape | Ctrl-Key | Description                    |
| ----- | ------- | ----- | ---- | -------- | -------- | ------------------------------ |
| `BEL` | 7       | 007   | 0x07 | `\a`     | `^G`     | Terminal bell                  |
| `BS`  | 8       | 010   | 0x08 | `\b`     | `^H`     | Backspace                      |
| `HT`  | 9       | 011   | 0x09 | `\t`     | `^I`     | Horizontal TAB                 |
| `LF`  | 10      | 012   | 0x0A | `\n`     | `^J`     | Linefeed (newline)             |
| `VT`  | 11      | 013   | 0x0B | `\v`     | `^K`     | Vertical TAB                   |
| `FF`  | 12      | 014   | 0x0C | `\f`     | `^L`     | Formfeed (also: New page `NP`) |
| `CR`  | 13      | 015   | 0x0D | `\r`     | `^M`     | Carriage return                |
| `DEL` | 127     | 177   | 0x7F | `<none>` | `<none>` | Delete character               |

## Supported ANSI Escape Sequences
Focus on ANSI Control Sequences (CSI) `ESC [`

### Cursor Controls

| ESC Code Sequence                                  | Description                                              |
| :------------------------------------------------- | :------------------------------------------------------- |
| `ESC[H`                                            | moves cursor to home position (0, 0)                     |
| `ESC[{line};{column}H` <br> `ESC[{line};{column}f` | moves cursor to line #, column #                         |
| `ESC[#A`                                           | moves cursor up # lines                                  |
| `ESC[#B`                                           | moves cursor down # lines                                |
| `ESC[#C`                                           | moves cursor right # columns                             |
| `ESC[#D`                                           | moves cursor left # columns                              |
| `ESC[#E`                                           | moves cursor to beginning of next line, # lines down     |
| `ESC[#F`                                           | moves cursor to beginning of previous line, # lines up   |
| `ESC[#G`                                           | moves cursor to column #                                 |
| `ESC[6n`                                           | request cursor position (reports as `ESC[#;#R`)          |
| `ESC M`                                            | moves cursor one line up, scrolling if needed            |
| `ESC 7`                                            | save cursor position (DEC)                               |
| `ESC 8`                                            | restores the cursor to the last saved position (DEC)     |
| `ESC[s`                                            | save cursor position (SCO)                               |
| `ESC[u`                                            | restores the cursor to the last saved position (SCO)     |

### Erase Functions

| ESC Code Sequence | Description                               |
| :---------------- | :---------------------------------------- |
| `ESC[J`           | erase in display (same as ESC\[0J)        |
| `ESC[0J`          | erase from cursor until end of screen     |
| `ESC[1J`          | erase from cursor to beginning of screen  |
| `ESC[2J`          | erase entire screen                       |
| `ESC[3J`          | erase saved lines                         |
| `ESC[K`           | erase in line (same as ESC\[0K)           |
| `ESC[0K`          | erase from cursor to end of line          |
| `ESC[1K`          | erase start of line to the cursor         |
| `ESC[2K`          | erase the entire line                     |

> Note: Erasing the line won't move the cursor, meaning that the cursor will stay at the last position it was at before the line was erased.

### Colors / Graphics Mode

| ESC Code Sequence | Reset Sequence | Description                                                |
| :---------------- | :------------- | :--------------------------------------------------------- |
| `ESC[1;34;{...}m` |                | Set graphics modes for cell, separated by semicolon (`;`). |
| `ESC[0m`          |                | reset all modes (styles and colors)                        |
| `ESC[1m`          | `ESC[22m`      | set bold mode.                                             |
| `ESC[2m`          | `ESC[22m`      | set dim/faint mode.                                        |
| `ESC[3m`          | `ESC[23m`      | set italic mode.                                           |
| `ESC[4m`          | `ESC[24m`      | set underline mode.                                        |
| `ESC[5m`          | `ESC[25m`      | set blinking mode                                          |
| `ESC[7m`          | `ESC[27m`      | set inverse/reverse mode                                   |
| `ESC[8m`          | `ESC[28m`      | set hidden/invisible mode                                  |
| `ESC[9m`          | `ESC[29m`      | set strikethrough mode.                                    |

> **Note:** Some terminals may not support some of the graphic mode sequences listed above.

> **Note:** Both dim and bold modes are reset with the `ESC[22m` sequence. The `ESC[21m` sequence is a non-specified sequence for double underline mode and only work in some terminals and is reset with `ESC[24m`.

### Color codes

We only want support for the basic 8 colors with the bright variants.

#### Basic Colors

| Color Name | Foreground Color Code | Background Color Code |
| :--------- | :-------------------- | :-------------------- |
| Black      | `30`                  | `40`                  |
| Red        | `31`                  | `41`                  |
| Green      | `32`                  | `42`                  |
| Yellow     | `33`                  | `43`                  |
| Blue       | `34`                  | `44`                  |
| Magenta    | `35`                  | `45`                  |
| Cyan       | `36`                  | `46`                  |
| White      | `37`                  | `47`                  |
| Default    | `39`                  | `49`                  |
| Reset      | `0`                   | `0`                   |

> **Note:** the _Reset_ color is the reset code that resets _all_ colors and text effects, Use _Default_ color to reset colors only.

#### Bright Colors

Most terminals, apart from the basic set of 8 colors, also support the "bright" or "bold" colors. These have their own set of codes, mirroring the normal colors, but with an additional `;1` in their codes:

Terminals that support the [aixterm specification](https://sites.ualberta.ca/dept/chemeng/AIX-43/share/man/info/C/a_doc_lib/cmds/aixcmds1/aixterm.htm) provides bright versions of the ISO colors, without the need to use the bold modifier:

| Color Name     | Foreground Color Code | Background Color Code |
| :------------- | :-------------------- | :-------------------- |
| Bright Black   | `90`                  | `100`                 |
| Bright Red     | `91`                  | `101`                 |
| Bright Green   | `92`                  | `102`                 |
| Bright Yellow  | `93`                  | `103`                 |
| Bright Blue    | `94`                  | `104`                 |
| Bright Magenta | `95`                  | `105`                 |
| Bright Cyan    | `96`                  | `106`                 |
| Bright White   | `97`                  | `107`                 |

### Common Private Modes

These are some examples of private modes, which are not defined by the specification, but are implemented in most terminals.

| ESC Code Sequence | Description                     |
| :---------------- | :------------------------------ |
| `ESC[?25l`        | make cursor invisible           |
| `ESC[?25h`        | make cursor visible             |
| `ESC[?47l`        | restore screen                  |
| `ESC[?47h`        | save screen                     |
| `ESC[?1049h`      | enables the alternative buffer  |
| `ESC[?1049l`      | disables the alternative buffer |


# Useful Code Snippets

```
class ANSIAttribute(enum.Enum):
    BOLD = enum.auto()
    DIM = enum.auto()
    ITALIC = enum.auto()
    UNDERLINE = enum.auto()
    BLINK = enum.auto()
    REVERSE = enum.auto()
    HIDDEN = enum.auto()
    STRIKE = enum.auto()
    FOREGROUND = enum.auto()
    BACKGROUND = enum.auto()

    def to_class_name(self, value: str) -> str:
        if self == ANSIAttribute.BACKGROUND:
            return f"background-{value}"
        return value

@dataclass
class ANSIAttributeDefinition:
    attribute: Union[ANSIAttribute, list[ANSIAttribute]]
    value: str


ANSI_CODE_TO_COLOR_NAME: dict[int, str] = {
    0: "black",
    1: "red",
    2: "green",
    3: "yellow",
    4: "blue",
    5: "magenta",
    6: "cyan",
    7: "white",
}


CODE_ATTRIBUTE_MAP: dict[int, ANSIAttributeDefinition] = {
    0: ANSIAttributeDefinition(
        [
            ANSIAttribute.BOLD,
            ANSIAttribute.DIM,
            ANSIAttribute.ITALIC,
            ANSIAttribute.UNDERLINE,
            ANSIAttribute.BLINK,
            ANSIAttribute.REVERSE,
            ANSIAttribute.HIDDEN,
            ANSIAttribute.STRIKE,
            ANSIAttribute.FOREGROUND,
            ANSIAttribute.BACKGROUND,
        ],
        "",
    ),
    1: ANSIAttributeDefinition(ANSIAttribute.BOLD, "bold"),
    2: ANSIAttributeDefinition(ANSIAttribute.DIM, "dim"),
    3: ANSIAttributeDefinition(ANSIAttribute.ITALIC, "italic"),
    4: ANSIAttributeDefinition(ANSIAttribute.UNDERLINE, "underline"),
    5: ANSIAttributeDefinition(ANSIAttribute.BLINK, "blink"),
    6: ANSIAttributeDefinition(ANSIAttribute.REVERSE, "reverse"),
    7: ANSIAttributeDefinition(ANSIAttribute.HIDDEN, "hidden"),
    8: ANSIAttributeDefinition(ANSIAttribute.STRIKE, "strike"),
    22: ANSIAttributeDefinition([ANSIAttribute.BOLD, ANSIAttribute.DIM], ""),
    23: ANSIAttributeDefinition(ANSIAttribute.ITALIC, ""),
    24: ANSIAttributeDefinition(ANSIAttribute.UNDERLINE, ""),
    25: ANSIAttributeDefinition(ANSIAttribute.BLINK, ""),
    26: ANSIAttributeDefinition(ANSIAttribute.REVERSE, ""),
    27: ANSIAttributeDefinition(ANSIAttribute.HIDDEN, ""),
    28: ANSIAttributeDefinition(ANSIAttribute.STRIKE, ""),
}


def definition_from_ansi_code(code: int) -> ANSIAttributeDefinition | None:
    if code in CODE_ATTRIBUTE_MAP:
        return CODE_ATTRIBUTE_MAP[code]
    elif 20 <= code <= 29:
        return ANSIAttributeDefinition(ANSIAttribute.ITALIC, ANSI_CODE_TO_COLOR_NAME[code % 10])
    elif 30 <= code <= 37:
        return ANSIAttributeDefinition(ANSIAttribute.FOREGROUND, ANSI_CODE_TO_COLOR_NAME[code % 10])
    elif 40 <= code <= 47:
        return ANSIAttributeDefinition(ANSIAttribute.BACKGROUND, ANSI_CODE_TO_COLOR_NAME[code % 10])
    elif 90 <= code <= 97:
        return ANSIAttributeDefinition(ANSIAttribute.FOREGROUND, f"bright-{ANSI_CODE_TO_COLOR_NAME[code % 10]}")
    elif 100 <= code <= 107:
        return ANSIAttributeDefinition(ANSIAttribute.BACKGROUND, f"bright-{ANSI_CODE_TO_COLOR_NAME[code % 10]}")
    else:
        return None  # Ignore unknown codes.

```


