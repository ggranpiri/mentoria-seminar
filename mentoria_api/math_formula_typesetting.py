"""Independently typeset unambiguous spoken mathematical expressions.

The input is text, never SVG paths or pixels. Unsupported/ambiguous legacy
descriptions raise ValueError so the original formula is retained for review.
"""

from __future__ import annotations

import html
import re


PHRASES = {
    "дробь: числитель:": "FRAC",
    ", знаменатель:": "DEN",
    "конец дроби": "END_FRAC",
    "корень из: начало аргумента:": "SQRT",
    "конец аргумента": "END_ROOT",
    "левая круглая скобка": "(",
    "правая круглая скобка": ")",
    "левая квадратная скобка": "[",
    "правая квадратная скобка": "]",
    "левая фигурная скобка": "{",
    "правая фигурная скобка": "}",
    "в квадрате": "SQUARE",
    "в кубе": "CUBE",
    "в степени": "POWER",
    "умножить на": "·",
    "меньше или равно": "≤",
    "больше или равно": "≥",
    "не равно": "≠",
    "меньше": "<",
    "больше": ">",
    "равносильно": "⇔",
    "плюс": "+",
    "минус": "−",
    "градусов": "DEGREE",
    "Пи": "π",
    "альфа": "α",
    "бета": "β",
    "гамма": "γ",
    "бесконечность": "∞",
    "принадлежит": "∈",
    "арксинус": "arcsin",
    "арккосинус": "arccos",
    "косинус": "cos",
    "синус": "sin",
    "тангенс": "tan",
    "логарифм по основанию": "LOGBASE",
    "логарифм натуральный": "ln",
    "натуральный логарифм": "ln",
    "система выражений": "SYSTEM",
    "конец системы": "END_SYSTEM",
    "совокупность выражений": "UNION",
    "конец совокупности": "END_UNION",
    "новая строка": "ROW",
    "корень из": "SIMPLE_ROOT",
}
COMMANDS = {
    "angle": "∠",
    "circ": "DEGREE",
    "pm": "±",
    "cup": "∪",
    "sigma": "σ",
    "varphi": "φ",
    "tau": "τ",
    "nu": "ν",
    "eta": "η",
    "theta": "θ",
    "omega": "ω",
    "Delta": "Δ",
    "ldots": "…",
    "dots": "…",
    "prime": "′",
    "perp": "⊥",
    "approx": "≈",
    "equiv": "≡",
    "Rightarrow": "⇒",
    "mapsto": "↦",
    "leqslant": "≤",
    "geqslant": "≥",
    "ctg": "cot",
    "quad": "",
    "qquad": "",
    "uspilon": "υ",
    "times": "×",
    "max": "max",
}
OPERATORS = set("+-−×·÷=<>≤≥≠⇔∈∪±∞∠°…′⊥≈≡⇒↦π:;,|/!%*?")
UNITS = {
    "м",
    "с",
    "ч",
    "км",
    "Ом",
    "Ф",
    "В",
    "А",
    "Вт",
    "кВ",
    "кг",
    "МГц",
    "руб",
    "млн",
    "мин",
    "л",
    "Дж",
    "моль",
    "трап",
    "осн",
    "пир",
    "шар",
    "цил",
    "кон",
    "п",
    "пар",
    "бок",
    "верш",
    "благопр",
    "общ",
    "К",
    "С",
    "х",
    "у",
    "к",
    "в",
    "при",
    "если",
    "тысяч",
    "рублей",
}
FUNCTIONS = {"sin", "cos", "tan", "cot", "arcsin", "arccos", "ln", "max"}


def element(tag: str, value: str, **attributes) -> str:
    attrs = "".join(
        f' {key}="{html.escape(str(val), quote=True)}"'
        for key, val in attributes.items()
    )
    return f"<{tag}{attrs}>{value}</{tag}>"


def tokens(description: str) -> list[str]:
    text = description.strip()
    # These forms lose grouping in the upstream speech description.
    mixed = r"целая часть:\s*(\d+),\s*дробная часть:\s*числитель:\s*(\d+),\s*знаменатель:\s*(\d+)"
    # In a log expression the first number is its base, not a mixed-number whole.
    text = re.sub(
        r"логарифм по основанию\s*" + mixed,
        r"логарифм по основанию \1 дробь: числитель: \2, знаменатель: \3 конец дроби ",
        text,
    )
    text = re.sub(mixed, r" MIXED \1 \2 \3 ", text)
    text = re.sub(r"\\underset\s*(.*?)\\mathop\s*", r" UNDER \1 END_UNDER ", text)
    text = text.replace("\\mathop", "").replace("\\left", "")
    text = re.sub(
        r"\\overrightarrow\s*([A-Z](?:_\d+)?[A-Z0-9]*)",
        r" LONGVECTOR \1 END_VECTOR ",
        text,
    )
    text = re.sub(r"\\log\b", " LOG ", text)
    text = text.replace("\\ln", " ln ")
    text = text.replace("~", " ")
    text = re.sub(r"\\vec\s*([A-Za-z])", r" VECTOR \1 ", text)
    text = re.sub(r"\\mathcal([A-Za-z])", r" CALLIGRAPHIC \1 ", text)
    for command, replacement in sorted(
        COMMANDS.items(), key=lambda pair: -len(pair[0])
    ):
        text = re.sub(r"\\" + command + r"(?![A-Za-z])", f" {replacement} ", text)
    if "\\" in text:
        raise ValueError("Unsupported TeX in spoken description")
    for phrase, replacement in sorted(PHRASES.items(), key=lambda pair: -len(pair[0])):
        text = text.replace(phrase, f" {replacement} ")
    # Keep structural tokens intact, tokenize identifiers one character at a time.
    pattern = r"END_UNDER|END_VECTOR|LONGVECTOR|UNDER|MIXED|END_SYSTEM|END_UNION|SIMPLE_ROOT|LOGBASE|SYSTEM|UNION|ROW|LOG|END_FRAC|END_ROOT|CALLIGRAPHIC|FRAC|DEN|SQRT|SQUARE|CUBE|POWER|DEGREE|VECTOR|arcsin|arccos|sin|cos|tan|cot|ln|max|\d+(?:[.,]\d+)?|[A-Za-z]|[А-Яа-яЁё]+|[^\s]"
    return re.findall(pattern, text)


class Parser:
    def __init__(self, parts: list[str]):
        self.parts, self.index = parts, 0

    def pop(self) -> str:
        if self.index >= len(self.parts):
            raise ValueError("Incomplete formula")
        value = self.parts[self.index]
        self.index += 1
        return value

    def peek(self) -> str | None:
        return self.parts[self.index] if self.index < len(self.parts) else None

    def row(self, stop: str | None = None) -> str:
        out = []
        while self.peek() is not None and self.peek() != stop:
            out.append(self.atom())
        if stop is not None and self.pop() != stop:
            raise ValueError("Unbalanced formula")
        if not out:
            raise ValueError("Empty expression")
        return element("mrow", "".join(out))

    def atom(self, *, postfix=True) -> str:
        part = self.pop()
        if part == "FRAC":
            result = element("mfrac", self.row("DEN") + self.row("END_FRAC"))
        elif part == "SQRT":
            result = element("msqrt", self.row("END_ROOT"))
        elif part == "SIMPLE_ROOT":
            result = element("msqrt", self.atom(postfix=False))
        elif part == "MIXED":
            whole = self.atom(postfix=False)
            numerator = self.atom(postfix=False)
            denominator = self.atom(postfix=False)
            result = element("mrow", whole + element("mfrac", numerator + denominator))
        elif part == "UNDER":
            subscript = self.row("END_UNDER")
            operator = self.atom(postfix=False)
            result = element("munder", operator + subscript)
        elif part == "LONGVECTOR":
            result = element(
                "mover", self.row("END_VECTOR") + "<mo>→</mo>", accent="true"
            )
        elif part in {"SYSTEM", "UNION"}:
            end = "END_SYSTEM" if part == "SYSTEM" else "END_UNION"
            rows, row = [], []
            while self.peek() not in {"END_SYSTEM", "END_UNION"}:
                if self.peek() is None:
                    raise ValueError("Incomplete system")
                if self.peek() in {"ROW", ","}:
                    separator = self.pop()
                    if separator == "," and self.peek() in {"при", "если"}:
                        row.append(self.atom())
                        continue
                    if row:
                        rows.append(element("mtr", element("mtd", "".join(row))))
                        row = []
                else:
                    row.append(self.atom())
            self.pop()
            if row:
                rows.append(element("mtr", element("mtd", "".join(row))))
            if not rows:
                raise ValueError("Empty system")
            bracket = "{" if part == "SYSTEM" else "["
            result = element(
                "mrow",
                element("mo", bracket, stretchy="true")
                + element("mtable", "".join(rows), columnalign="left"),
            )
        elif part in {"LOG", "LOGBASE"}:
            result = element("mi", "log", mathvariant="normal")
            if part == "LOGBASE":
                base = self.atom(postfix=False)
                result = element("msub", result + base)
        elif part in {"(", "[", "{"}:
            close = {"(": ")", "[": "]", "{": "}"}[part]
            contents = []
            while self.peek() not in {")", "]", "}"}:
                if self.peek() is None:
                    raise ValueError("Unbalanced formula")
                contents.append(self.atom())
            actual_close = self.pop()
            if part == "{" and actual_close != "}":
                raise ValueError("Unbalanced brace")
            result = element(
                "mrow",
                element("mo", html.escape(part))
                + element("mrow", "".join(contents))
                + element("mo", actual_close),
            )
        elif part in {"VECTOR", "CALLIGRAPHIC"}:
            char = self.pop()
            if not re.fullmatch("[A-Za-z]", char):
                raise ValueError("Missing decorated identifier")
            result = element("mi", char)
            if part == "VECTOR":
                result = element("mover", result + "<mo>→</mo>", accent="true")
            else:
                result = element("mi", char, mathvariant="script")
        elif re.fullmatch(r"\d+(?:[.,]\d+)?", part):
            result = element("mn", part)
        elif part in FUNCTIONS:
            result = element("mi", part, mathvariant="normal")
        elif part in UNITS:
            text = f" {part} " if part in {"при", "если", "тысяч", "рублей"} else part
            result = element("mtext", html.escape(text))
        elif re.fullmatch(r"[A-Za-zαβγσφτνηθωΔυ]", part):
            result = element("mi", part)
        elif part == "DEGREE":
            result = "<mo>°</mo>"
        elif part in OPERATORS or part == ".":
            return element("mo", html.escape(part))
        elif part == "π":
            result = element("mi", part)
        else:
            raise ValueError(f"Unsupported token: {part}")
        if postfix:
            while self.peek() in {"SQUARE", "CUBE", "POWER", "DEGREE", "_", "'"}:
                mode = self.pop()
                if mode in {"SQUARE", "CUBE", "DEGREE", "'"}:
                    exponent = (
                        "<mn>2</mn>"
                        if mode == "SQUARE"
                        else "<mn>3</mn>"
                        if mode == "CUBE"
                        else "<mo>′</mo>"
                        if mode == "'"
                        else "<mo>°</mo>"
                    )
                    result = element("msup", result + exponent)
                elif mode == "POWER":
                    exponent = self.atom(postfix=False)
                    # Speech adds parentheses to delimit an exponent. MathML
                    # already groups it structurally, including a degree sign.
                    if exponent.startswith("<mrow><mo>(</mo>") and exponent.endswith(
                        "<mo>)</mo></mrow>"
                    ):
                        exponent = (
                            "<mrow>"
                            + exponent[
                                len("<mrow><mo>(</mo>") : -len("<mo>)</mo></mrow>")
                            ]
                            + "</mrow>"
                        )
                    result = element("msup", result + exponent)
                else:
                    # Multi-letter geometric labels are one subscript (S_ABC).
                    labels = []
                    while self.peek() and re.fullmatch("[A-Z]", self.peek()):
                        labels.append(element("mi", self.pop()))
                    sub = (
                        element("mrow", "".join(labels))
                        if labels
                        else self.atom(postfix=False)
                    )
                    result = element("msub", result + sub)
        return result


def typeset_spoken_formula(description: str) -> str:
    parts = tokens(description)
    if not parts:
        raise ValueError("Empty formula description")
    body = Parser(parts).row()
    return (
        f'<math xmlns="http://www.w3.org/1998/Math/MathML" display="inline" '
        f'aria-label="{html.escape(description.strip(), quote=True)}">{body}</math>'
    )
