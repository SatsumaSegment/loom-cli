import html
import re
import shutil
import time

# TODO: Actually review this code - I got AI to generate most of it.

# ANSI Escape Codes (using specific off-codes so nested styles don't cancel each other)
RESET = "\033[0m"
BOLD = "\033[1m"
BOLD_OFF = "\033[22m"
DIM = "\033[2m"
DIM_OFF = "\033[22m"
ITALIC = "\033[3m"
ITALIC_OFF = "\033[23m"
UNDERLINE = "\033[4m"
UNDERLINE_OFF = "\033[24m"
STRIKE = "\033[9m"
STRIKE_OFF = "\033[29m"

FG_OFF = "\033[39m"
BG_OFF = "\033[49m"

CYAN = "\033[36m"
YELLOW = "\033[33m"
GREEN = "\033[32m"
MAGENTA = "\033[35m"
BLUE = "\033[34m"
RED = "\033[31m"
GRAY = "\033[90m"
WHITE = "\033[97m"

CODE_BG = "\033[48;5;236;37m"
KEY_BG = "\033[48;5;238;97m"

ANSI_ESCAPE = re.compile(r"\033\[[0-9;]*m")
_TERMINAL_WIDTH_CACHE_SECONDS = 1.0


def strip_ansi(text: str) -> str:
    """Removes ANSI escape sequences so visible width calculations stay accurate."""
    return ANSI_ESCAPE.sub("", text)


def wrap_ansi(text: str, width: int, subsequent_indent: str = "") -> list[str]:
    """Wraps text containing ANSI codes while preserving visible column width."""
    if width <= 10 or len(strip_ansi(text)) <= width:
        return [text]

    words = text.split(" ")
    lines: list[str] = []
    current = ""
    current_len = 0
    indent_len = len(strip_ansi(subsequent_indent))

    for word in words:
        word_len = len(strip_ansi(word))
        if not current:
            current = word
            current_len = word_len
        elif current_len + 1 + word_len <= width:
            current += " " + word
            current_len += 1 + word_len
        else:
            lines.append(current)
            current = subsequent_indent + word
            current_len = indent_len + word_len

    if current:
        lines.append(current)
    return lines or [text]


# Unicode helpers for LaTeX math rendering
SUPERSCRIPTS = str.maketrans("0123456789+-=()nijk", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁿⁱʲᵏ")
SUBSCRIPTS = str.maketrans("0123456789+-=()aeoxijk", "₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎ₐₑₒₓᵢⱼₖ")

LATEX_SYMBOLS = {
    r"\sum": "∑",
    r"\prod": "∏",
    r"\int": "∫",
    r"\infty": "∞",
    r"\cdot": "·",
    r"\times": "×",
    r"\div": "÷",
    r"\pm": "±",
    r"\neq": "≠",
    r"\leq": "≤",
    r"\geq": "≥",
    r"\approx": "≈",
    r"\to": "→",
    r"\rightarrow": "→",
    r"\leftarrow": "←",
    r"\leftrightarrow": "↔",
    r"\alpha": "α",
    r"\beta": "β",
    r"\gamma": "γ",
    r"\delta": "δ",
    r"\epsilon": "ε",
    r"\theta": "θ",
    r"\lambda": "λ",
    r"\mu": "μ",
    r"\pi": "π",
    r"\sigma": "σ",
    r"\phi": "φ",
    r"\omega": "ω",
    r"\Delta": "Δ",
    r"\Sigma": "∑",
    r"\Omega": "Ω",
}


def _extract_group(s: str, start: int) -> tuple[str, int] | None:
    """Given index `start` pointing to '{', returns (inner_text, index_after_closing_brace)."""
    if start >= len(s) or s[start] != "{":
        return None
    depth = 0
    for i in range(start, len(s)):
        if s[i] == "{":
            depth += 1
        elif s[i] == "}":
            depth -= 1
            if depth == 0:
                return s[start + 1 : i], i + 1
    return None


def _replace_fracs(s: str) -> str:
    token = r"\frac"
    i = 0
    out: list[str] = []
    while i < len(s):
        idx = s.find(token, i)
        if idx == -1:
            out.append(s[i:])
            break
        out.append(s[i:idx])
        num_res = _extract_group(s, idx + len(token))
        if not num_res:
            out.append(token)
            i = idx + len(token)
            continue
        num_str, after_num = num_res
        den_res = _extract_group(s, after_num)
        if not den_res:
            out.append(token)
            i = idx + len(token)
            continue
        den_str, after_den = den_res
        out.append(f"({_replace_fracs(num_str)})/({_replace_fracs(den_str)})")
        i = after_den
    return "".join(out)


def render_latex(expr: str) -> str:
    """Converts common LaTeX math constructs into readable Unicode symbols."""
    out = expr.strip()

    # \text{...} -> plain text
    out = re.sub(r"\\text\{([^}]*)\}", r"\1", out)

    # \frac{num}{den} -> (num) / (den)
    out = _replace_fracs(out)

    # Named symbols
    for cmd, sym in LATEX_SYMBOLS.items():
        out = out.replace(cmd, sym)

    # Braced superscripts/subscripts: ^{...}, _{...}
    out = re.sub(
        r"\^\{([^}]+)\}", lambda m: m.group(1).translate(SUPERSCRIPTS), out
    )
    out = re.sub(
        r"_\{([^}]+)\}", lambda m: m.group(1).translate(SUBSCRIPTS), out
    )

    # Single-char superscripts/subscripts: ^2, _i
    out = re.sub(
        r"\^([0-9a-zA-Z+-])", lambda m: m.group(1).translate(SUPERSCRIPTS), out
    )
    out = re.sub(
        r"_([0-9a-zA-Z+-])", lambda m: m.group(1).translate(SUBSCRIPTS), out
    )
    return out


def highlight_code(line: str, lang: str) -> str:
    """Applies lightweight ANSI syntax highlighting for common languages."""
    lang = lang.lower()

    if lang in ("plaintext", "diff", ""):
        if line.startswith("+"):
            return f"{GREEN}{line}{FG_OFF}"
        if line.startswith("-"):
            return f"{RED}{line}{FG_OFF}"
        return line

    tokens: list[str] = []

    def stash(colored: str) -> str:
        idx = len(tokens)
        tokens.append(colored)
        return f"TOKIDX{idx}ENDTOK"

    # Comments (# or //)
    if lang in ("python", "py", "sh", "bash"):
        line = re.sub(
            r"(#.*)$",
            lambda m: stash(f"{GRAY}{ITALIC}{m.group(1)}{ITALIC_OFF}{FG_OFF}"),
            line,
        )
    elif lang in ("typescript", "ts", "javascript", "js"):
        line = re.sub(
            r"(//.*)$",
            lambda m: stash(f"{GRAY}{ITALIC}{m.group(1)}{ITALIC_OFF}{FG_OFF}"),
            line,
        )

    # Quoted strings
    line = re.sub(
        r'("[^"\\]*(?:\\.[^"\\]*)*"|\'[^\'\\]*(?:\\.[^\'\\]*)*\')',
        lambda m: stash(f"{GREEN}{m.group(1)}{FG_OFF}"),
        line,
    )

    # Decorators
    if lang in ("python", "py"):
        line = re.sub(r"(@\w+)", rf"{YELLOW}\1{FG_OFF}", line)

    # Keywords
    kw_map = {
        "python": r"\b(from|import|class|def|if|else|elif|return|raise|for|in|while|with|as|True|False|None)\b",
        "py": r"\b(from|import|class|def|if|else|elif|return|raise|for|in|while|with|as|True|False|None)\b",
        "typescript": r"\b(interface|type|const|let|var|function|return|if|else|export|import|true|false|null|string|number|boolean)\b",
        "ts": r"\b(interface|type|const|let|var|function|return|if|else|export|import|true|false|null|string|number|boolean)\b",
        "sh": r"\b(set|echo|for|in|do|done|if|then|fi|export|local)\b",
        "bash": r"\b(set|echo|for|in|do|done|if|then|fi|export|local)\b",
        "json": r"\b(true|false|null)\b",
    }
    if lang in kw_map:
        line = re.sub(kw_map[lang], rf"{MAGENTA}{BOLD}\1{BOLD_OFF}{FG_OFF}", line)

    # Numbers
    line = re.sub(r"\b(\d+(?:\.\d+)?)\b", rf"{CYAN}\1{FG_OFF}", line)

    # Restore stashed strings & comments
    for idx, val in enumerate(tokens):
        line = line.replace(f"TOKIDX{idx}ENDTOK", val)

    return line



class MarkdownRenderer:
    """Stateful line-by-line Markdown renderer supporting CommonMark, GFM, Math, and HTML."""

    def __init__(self):
        self.in_code_block = False
        self.code_lang = ""
        self.in_math_block = False
        self.math_lines: list[str] = []
        self.table_buffer: list[str] = []
        self.ref_links: dict[str, tuple[str, str]] = {}
        self._terminal_width: int | None = None
        self._terminal_width_checked_at = 0.0

    def _term_width(self) -> int:
        now = time.monotonic()
        if (
            self._terminal_width is None
            or now - self._terminal_width_checked_at >= _TERMINAL_WIDTH_CACHE_SECONDS
        ):
            self._terminal_width = shutil.get_terminal_size().columns
            self._terminal_width_checked_at = now
        return self._terminal_width

    def clear_streamed_line(self, raw_line: str):
        """Clears the current streamed line, accounting for terminal soft-wrapping."""
        width = self._term_width()
        if width is None:
            width = shutil.get_terminal_size().columns
        wrapped_rows = max(1, (len(raw_line) + width - 1) // width) if raw_line else 1
        for i in range(wrapped_rows):
            print("\033[2K\r", end="")
            if i < wrapped_rows - 1:
                print("\033[1A", end="")
        print("", end="", flush=True)

    def parse_inline(self, text: str) -> str:
        """Parses inline Markdown, escapes, entities, math, links, footnotes, and <kbd>."""
        protected: list[str] = []

        def protect(rendered: str) -> str:
            idx = len(protected)
            protected.append(rendered)
            return f"@@INL{idx}@@"

        # 1. Backslash escapes (\*, \`, \#, \\, \[, \], \$, \~, \_)
        text = re.sub(
            r"\\([\\`*_{}\[\]()#+\-.!~$])",
            lambda m: protect(m.group(1)),
            text,
        )

        # 2. Inline code: `code` (protected first so inner symbols aren't parsed)
        text = re.sub(
            r"`([^`]+)`",
            lambda m: protect(f"{CODE_BG} {m.group(1)} {BG_OFF}{FG_OFF}"),
            text,
        )

        # 3. Inline LaTeX math: $...$
        text = re.sub(
            r"(?<!\$)\$(?!\$)(.+?)(?<!\$)\$(?!\$)",
            lambda m: protect(
                f"{MAGENTA}{ITALIC}{render_latex(m.group(1))}{ITALIC_OFF}{FG_OFF}"
            ),
            text,
        )

        # 4. <kbd>...</kbd> tags
        text = re.sub(
            r"<kbd>(.*?)</kbd>",
            lambda m: protect(
                f"{KEY_BG}{BOLD} {html.unescape(m.group(1))} {BOLD_OFF}{BG_OFF}{FG_OFF}"
            ),
            text,
            flags=re.IGNORECASE,
        )

        # 5. Bold + Italic: ***text*** or ___text___
        text = re.sub(
            r"(\*\*\*|___)(.+?)\1",
            rf"{BOLD}{ITALIC}\2{ITALIC_OFF}{BOLD_OFF}",
            text,
        )

        # 6. Bold: **text** or __text__
        text = re.sub(r"(\*\*|__)(.+?)\1", rf"{BOLD}\2{BOLD_OFF}", text)

        # 7. Italic: *text* or _text_
        text = re.sub(r"\*([^\s*](?:.*?[^\s*])?)\*", rf"{ITALIC}\1{ITALIC_OFF}", text)
        text = re.sub(
            r"(?:(?<!\w)_|(?<=\s)_)(.+?)(?:_(?!\w)|_(?=\s))",
            rf"{ITALIC}\1{ITALIC_OFF}",
            text,
        )

        # 8. Strikethrough: ~~text~~
        text = re.sub(r"~~(.+?)~~", rf"{STRIKE}\1{STRIKE_OFF}", text)

        # 9. Inline footnotes: [^1]
        text = re.sub(
            r"\[\^([^\]]+)\]",
            lambda m: protect(f"{CYAN}{BOLD}[^{m.group(1)}]{BOLD_OFF}{FG_OFF}"),
            text,
        )

        # 10. Inline links with optional title: [label](url "title")
        def format_link(match: re.Match) -> str:
            label, url, title = match.groups()
            title_part = f' — "{title}"' if title else ""
            return protect(
                f"{CYAN}{UNDERLINE}{label}{UNDERLINE_OFF}{FG_OFF} {DIM}({url}{title_part}){DIM_OFF}"
            )

        text = re.sub(
            r'\[([^\]]+)\]\(([^)\s]+)(?:\s+"([^"]*)")?\)',
            format_link,
            text,
        )

        # 11. Reference-style links: [label][ref] (negative lookahead avoids matching [^1] footnotes)
        def format_ref_link(match: re.Match) -> str:
            label, ref_id = match.groups()
            key = (ref_id or label).lower()
            if key in self.ref_links:
                url, title = self.ref_links[key]
                title_part = f' — "{title}"' if title else ""
                return protect(
                    f"{CYAN}{UNDERLINE}{label}{UNDERLINE_OFF}{FG_OFF} {DIM}({url}{title_part}){DIM_OFF}"
                )
            return protect(
                f"{CYAN}{UNDERLINE}{label}{UNDERLINE_OFF}{FG_OFF} {DIM}[{key}]{DIM_OFF}"
            )

        text = re.sub(r"\[(?!\^)([^\]]+)\]\[([^\]]*)\]", format_ref_link, text)

        # 12. Autolinks: https://...
        text = re.sub(
            r"(?<![(\"'\[])(https?://[^\s<>()]+)",
            lambda m: protect(f"{CYAN}{UNDERLINE}{m.group(1)}{UNDERLINE_OFF}{FG_OFF}"),
            text,
        )

        # 13. Unescape HTML entities (&amp;, &lt;, &gt;, etc.)
        text = html.unescape(text)

        # 14. Restore protected spans
        for idx, val in enumerate(protected):
            text = text.replace(f"@@INL{idx}@@", val)

        return text


    def _flush_table(self):
        """Renders buffered GFM table lines with column alignment and box-drawing borders."""
        if not self.table_buffer:
            return

        rows = [
            [cell.strip() for cell in row.strip().strip("|").split("|")]
            for row in self.table_buffer
        ]
        self.table_buffer.clear()

        if len(rows) < 2:
            for r in rows:
                print(" | ".join(r), flush=True)
            return

        # Parse alignments from row 1 (:---, :---:, ---:)
        sep_row = rows[1]
        alignments: list[str] = []
        for cell in sep_row:
            c = cell.strip()
            if c.startswith(":") and c.endswith(":"):
                alignments.append("center")
            elif c.endswith(":"):
                alignments.append("right")
            else:
                alignments.append("left")

        data_rows = [rows[0]] + rows[2:]
        num_cols = max(len(r) for r in data_rows)
        while len(alignments) < num_cols:
            alignments.append("left")

        # Parse inline markdown per cell and calculate max visible width per column
        parsed_rows: list[list[str]] = []
        col_widths = [0] * num_cols
        for r in data_rows:
            padded_r = r + [""] * (num_cols - len(r))
            parsed_cells = [self.parse_inline(c) for c in padded_r]
            parsed_rows.append(parsed_cells)
            for i, cell in enumerate(parsed_cells):
                col_widths[i] = max(col_widths[i], len(strip_ansi(cell)))

        def format_cell(cell: str, width: int, align: str, is_header: bool = False) -> str:
            vis_len = len(strip_ansi(cell))
            pad = max(0, width - vis_len)
            if align == "center":
                left = pad // 2
                right = pad - left
                content = f"{' ' * left}{cell}{' ' * right}"
            elif align == "right":
                content = f"{' ' * pad}{cell}"
            else:
                content = f"{cell}{' ' * pad}"
            return f"{BOLD}{CYAN}{content}{FG_OFF}{BOLD_OFF}" if is_header else content

        top_border = f"{GRAY}┌─" + "─┬─".join("─" * w for w in col_widths) + f"─┐{FG_OFF}"
        mid_border = f"{GRAY}├─" + "─┼─".join("─" * w for w in col_widths) + f"─┤{FG_OFF}"
        bot_border = f"{GRAY}└─" + "─┴─".join("─" * w for w in col_widths) + f"─┘{FG_OFF}"

        print(top_border)
        for row_idx, r in enumerate(parsed_rows):
            formatted_cells = [
                format_cell(r[i], col_widths[i], alignments[i], is_header=(row_idx == 0))
                for i in range(num_cols)
            ]
            print(
                f"{GRAY}│{FG_OFF} "
                + f" {GRAY}│{FG_OFF} ".join(formatted_cells)
                + f" {GRAY}│{FG_OFF}"
            )
            if row_idx == 0:
                print(mid_border)
        print(bot_border, flush=True)

    def _flush_math_block(self):
        """Renders buffered $$...$$ display math block."""
        if not self.math_lines:
            return
        width = self._term_width()
        rendered_lines = [render_latex(line) for line in self.math_lines if line.strip()]
        self.math_lines.clear()

        box_inner = min(width - 4, max((len(l) for l in rendered_lines), default=20) + 6)
        box_inner = max(box_inner, 20)
        left_margin = " " * max(0, (width - box_inner - 2) // 2)

        print(f"{left_margin}{GRAY}┌{'─' * box_inner}┐{FG_OFF}")
        for line in rendered_lines:
            pad_total = max(0, box_inner - len(line))
            pad_l = pad_total // 2
            pad_r = pad_total - pad_l
            print(
                f"{left_margin}{GRAY}│{FG_OFF}{' ' * pad_l}"
                f"{MAGENTA}{BOLD}{line}{BOLD_OFF}{FG_OFF}"
                f"{' ' * pad_r}{GRAY}│{FG_OFF}"
            )
        print(f"{left_margin}{GRAY}└{'─' * box_inner}┘{FG_OFF}", flush=True)

    def render_line(self, line: str):
        width = self._term_width()
        stripped = line.strip()

        is_table_line = stripped.startswith("|") and stripped.endswith("|") and len(stripped) > 1

        # 1. Inside Fenced Code Block
        if self.in_code_block:
            if stripped.startswith("```"):
                print(f"{GRAY}└{'─' * max(0, width - 1)}{FG_OFF}", flush=True)
                self.in_code_block = False
                self.code_lang = ""
            else:
                highlighted = highlight_code(line, self.code_lang)
                print(f"{GRAY}│{FG_OFF} {highlighted}", flush=True)
            return

        # 2. Inside Display Math Block ($$ ... $$)
        if self.in_math_block:
            if stripped == "$$":
                self.in_math_block = False
                self._flush_math_block()
                return

            starts_new_block = (
                not stripped
                or is_table_line
                or stripped.startswith("```")
                or re.match(r"^#{1,6}\s+", stripped)
                or re.match(r"^([-*_])\1{2,}$", stripped)
                or re.match(r"^\s*>", line)
                or re.match(r"^\s*(?:[-*+]|\d+\.)\s+", line)
                or stripped.lower() in ("<details>", "</details>")
                or re.match(r"^<summary>.*</summary>$", stripped, re.IGNORECASE)
            )
            if starts_new_block:
                self.in_math_block = False
                self._flush_math_block()
            else:
                self.math_lines.append(line)
                return

        # 3. GFM Table Buffering
        if is_table_line:
            self.table_buffer.append(stripped)
            return
        elif self.table_buffer:
            self._flush_table()

        # 4. Opening Fenced Code Block (```lang)
        if stripped.startswith("```"):
            self.in_code_block = True
            self.code_lang = stripped[3:].strip()
            label = f" {self.code_lang} " if self.code_lang else ""
            print(
                f"{GRAY}┌──{label}{'─' * max(0, width - len(label) - 3)}{FG_OFF}",
                flush=True,
            )
            return

        # 5. Opening Display Math Block ($$)
        if stripped == "$$":
            self.in_math_block = True
            return

        # 6. HTML <details>, <summary>, </details>
        if stripped.lower() == "<details>":
            print(f"{GRAY}┌─ Details {'─' * max(0, width - 11)}{FG_OFF}")
            return

        summary_match = re.match(r"^<summary>(.*?)</summary>$", stripped, re.IGNORECASE)
        if summary_match:
            title = self.parse_inline(summary_match.group(1))
            print(f"{GRAY}│{FG_OFF} {CYAN}▼{FG_OFF} {BOLD}{title}{BOLD_OFF}")
            return

        if stripped.lower() == "</details>":
            print(f"{GRAY}└{'─' * max(0, width - 1)}{FG_OFF}")
            return

        # 7. Horizontal Rules (---, ***, ___)
        if re.match(r"^([-*_])\1{2,}$", stripped):
            print(f"{GRAY}{'─' * width}{FG_OFF}")
            return

        # 8. Headings (# through ######)
        heading_match = re.match(r"^(#{1,6})\s+(.*)", line)
        if heading_match:
            level = len(heading_match.group(1))
            content = self.parse_inline(heading_match.group(2).strip())
            if level == 1:
                vis_len = len(strip_ansi(content))
                padding = " " * max(0, (width - vis_len) // 2)
                print(f"{padding}{BOLD}{UNDERLINE}{CYAN}{content}{FG_OFF}{UNDERLINE_OFF}{BOLD_OFF}")
            elif level == 2:
                print(f"\n{BOLD}{UNDERLINE}{YELLOW}{content}{FG_OFF}{UNDERLINE_OFF}{BOLD_OFF}")
            elif level == 3:
                print(f"{BOLD}{GREEN}{content}{FG_OFF}{BOLD_OFF}")
            elif level == 4:
                print(f"{BOLD}{CYAN}{content}{FG_OFF}{BOLD_OFF}")
            elif level == 5:
                print(f"{BOLD}{ITALIC}{content}{ITALIC_OFF}{BOLD_OFF}")
            else:
                print(f"{DIM}{BOLD}{ITALIC}{content}{ITALIC_OFF}{BOLD_OFF}{DIM_OFF}")
            return

        # 9. Blockquotes & Nested Blockquotes (>, >>, >>>)
        bq_match = re.match(r"^(\s*(?:>\s*)+)(.*)", line)
        if bq_match:
            markers, body = bq_match.groups()
            depth = markers.count(">")
            bars = f"{CYAN}┃{FG_OFF} " * depth
            content = self.parse_inline(body)
            prefix_width = depth * 2
            wrapped = wrap_ansi(content, width - prefix_width)
            for w_line in wrapped:
                print(f"{bars}{ITALIC}{w_line}{ITALIC_OFF}")
            return

        # 10. Task Lists (- [ ] or - [x])
        task_match = re.match(r"^(\s*)[-*+]\s+\[([ xX])\]\s+(.*)", line)
        if task_match:
            indent, state, body = task_match.groups()
            checkbox = f"{GREEN}☑{FG_OFF}" if state.lower() == "x" else f"{GRAY}☐{FG_OFF}"
            prefix = f"{indent}{checkbox} "
            sub_indent = " " * (len(indent) + 2)
            wrapped = wrap_ansi(self.parse_inline(body), width - len(indent) - 2, sub_indent)
            print(f"{prefix}{wrapped[0]}")
            for cont in wrapped[1:]:
                print(cont)
            return

        # 11. Unordered Lists (*, -, +) with depth-based bullets and hanging indent
        ul_match = re.match(r"^(\s*)[-*+]\s+(.*)", line)
        if ul_match:
            indent, body = ul_match.groups()
            bullets = ["•", "◦", "▪"]
            bullet = bullets[(len(indent) // 2) % len(bullets)]
            prefix = f"{indent}{CYAN}{bullet}{FG_OFF} "
            sub_indent = " " * (len(indent) + 2)
            wrapped = wrap_ansi(self.parse_inline(body), width - len(indent) - 2, sub_indent)
            print(f"{prefix}{wrapped[0]}")
            for cont in wrapped[1:]:
                print(cont)
            return

        # 12. Ordered Lists (1. item) with hanging indent
        ol_match = re.match(r"^(\s*)(\d+\.)\s+(.*)", line)
        if ol_match:
            indent, num, body = ol_match.groups()
            prefix = f"{indent}{YELLOW}{num}{FG_OFF} "
            sub_indent = " " * (len(indent) + len(num) + 1)
            wrapped = wrap_ansi(
                self.parse_inline(body), width - len(indent) - len(num) - 1, sub_indent
            )
            print(f"{prefix}{wrapped[0]}")
            for cont in wrapped[1:]:
                print(cont)
            return

        # 13. Footnote Definitions ([^1]: text)
        fn_match = re.match(r"^\[\^([^\]]+)\]:\s*(.*)", line)
        if fn_match:
            fn_id, body = fn_match.groups()
            badge = f"{CYAN}{BOLD}[^{fn_id}]{BOLD_OFF}{FG_OFF}"
            print(f"{badge} {DIM}{self.parse_inline(body)}{DIM_OFF}")
            return

        # 14. Reference Link Definitions ([id]: url "title")
        ref_match = re.match(r'^\[([^\]]+)\]:\s*(\S+)(?:\s+"([^"]*)")?\s*$', line)
        if ref_match:
            ref_id, url, title = ref_match.groups()
            self.ref_links[ref_id.lower()] = (url, title or "")
            title_part = f' "{title}"' if title else ""
            print(f"{DIM}[{ref_id}]: {UNDERLINE}{url}{UNDERLINE_OFF}{title_part}{DIM_OFF}")
            return

        # 15. Standard Paragraph Text (preserving trailing two-space hard breaks)
        if not stripped:
            print("")
            return

        hard_break = line.endswith("  ")
        rendered = self.parse_inline(line.rstrip(" "))
        wrapped = wrap_ansi(rendered, width)
        for w_line in wrapped:
            print(w_line)
        if hard_break:
            # Hard break keeps the next line immediately below without an extra blank line
            pass

    def flush(self):
        """Flushes any open table, math block, or unclosed code block at EOF."""
        if self.table_buffer:
            self._flush_table()
        if self.in_math_block:
            self.in_math_block = False
            self._flush_math_block()
        if self.in_code_block:
            width = self._term_width()
            print(f"{GRAY}└{'─' * max(0, width - 1)}{FG_OFF}", flush=True)
            self.in_code_block = False