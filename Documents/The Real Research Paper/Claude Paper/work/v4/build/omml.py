r"""A small converter from LaTeX-like formulas to Office Math (OMML), enough for the equations of the paper.

Supported: letters, digits and operators; _{...} and ^{...}; \frac{a}{b}; \sqrt{a}; \bar{a}; \text{...};
\left( ... \right) and \left| ... \right|; \sum_{a}^{b}{body}; \cos, \sin; Greek letters and a few symbols.
"""
from xml.sax.saxutils import escape

MATH_FONT = '<w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/>'
CTRL = f"<m:ctrlPr><w:rPr>{MATH_FONT}<w:i/></w:rPr></m:ctrlPr>"

SYMBOLS = {
    "pi": "\u03c0", "Delta": "\u0394", "delta": "\u03b4", "mu": "\u03bc", "sigma": "\u03c3", "omega": "\u03c9",
    "Omega": "\u03a9", "times": "\u00d7", "cdot": "\u00b7", "approx": "\u2248", "le": "\u2264", "ge": "\u2265",
    "pm": "\u00b1", "neq": "\u2260", "ldots": "\u2026", "%": "%", ",": "\u2009", ";": " ", " ": " ", "{": "{", "}": "}",
}
FUNCTIONS = {"cos", "sin", "tan", "log", "ln", "max", "min"}


def run(text, upright=False):
    """One math run. Letters are italic by default, as in Word; upright=True gives ordinary text."""
    if not text:
        return ""
    text = text.replace("-", "\u2212")          # a hyphen in a formula is a minus sign
    style = '<m:rPr><m:sty m:val="p"/></m:rPr>' if upright else ""
    return f'<m:r>{style}<w:rPr>{MATH_FONT}</w:rPr><m:t xml:space="preserve">{escape(text)}</m:t></m:r>'


def text_run(text):
    """Words inside a formula, set upright in the text font."""
    return ('<m:r><m:rPr><m:nor/></m:rPr><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman"/></w:rPr>'
            f'<m:t xml:space="preserve">{escape(text)}</m:t></m:r>')


class Parser:
    def __init__(self, source):
        self.source = source
        self.position = 0

    def peek(self):
        return self.source[self.position] if self.position < len(self.source) else ""

    def take(self):
        character = self.peek()
        self.position += 1
        return character

    def command_name(self):
        """Reads the name after a backslash: letters, or one other character."""
        start = self.position
        if self.peek().isalpha():
            while self.peek().isalpha():
                self.position += 1
            return self.source[start:self.position]
        return self.take()

    def group(self):
        """A braced group {...} or a single atom, returned as OMML."""
        if self.peek() == "{":
            self.take()
            content = self.sequence(until="}")
            self.take()
            return content
        return self.atom()

    def raw_group(self):
        """The text of a braced group, without converting it."""
        assert self.take() == "{"
        depth, start = 1, self.position
        while depth:
            character = self.take()
            if character == "{":
                depth += 1
            elif character == "}":
                depth -= 1
            elif character == "":
                raise ValueError("unclosed brace in formula: " + self.source)
        return self.source[start:self.position - 1]

    def atom(self):
        character = self.take()
        if character == "\\":
            name = self.command_name()
            if name == "frac":
                numerator, denominator = self.group(), self.group()
                return f"<m:f><m:fPr>{CTRL}</m:fPr><m:num>{numerator}</m:num><m:den>{denominator}</m:den></m:f>"
            if name == "sqrt":
                return f'<m:rad><m:radPr><m:degHide m:val="1"/>{CTRL}</m:radPr><m:deg/><m:e>{self.group()}</m:e></m:rad>'
            if name == "bar":
                return f'<m:bar><m:barPr><m:pos m:val="top"/>{CTRL}</m:barPr><m:e>{self.group()}</m:e></m:bar>'
            if name == "text":
                return text_run(self.raw_group())
            if name == "left":
                opening = self.take()
                inner = self.sequence(until="\\right")
                self.position += len("\\right")
                closing = self.take()
                return (f'<m:d><m:dPr><m:begChr m:val="{escape(opening)}"/><m:endChr m:val="{escape(closing)}"/>{CTRL}</m:dPr>'
                        f"<m:e>{inner}</m:e></m:d>")
            if name == "sum":
                lower = upper = ""
                while self.peek() in "_^":
                    which = self.take()
                    if which == "_":
                        lower = self.group()
                    else:
                        upper = self.group()
                body = self.group()
                return ('<m:nary><m:naryPr><m:chr m:val="\u2211"/><m:limLoc m:val="undOvr"/>' + CTRL + "</m:naryPr>"
                        f"<m:sub>{lower}</m:sub><m:sup>{upper}</m:sup><m:e>{body}</m:e></m:nary>")
            if name in FUNCTIONS:
                return run(name, upright=True)
            if name in SYMBOLS:
                return run(SYMBOLS[name], upright=name in {"%", ",", ";", " "})
            raise ValueError(f"unknown command \\{name} in formula: {self.source}")
        if character == "{":
            self.position -= 1
            return self.group()
        return run(character, upright=not character.isalpha())

    def sequence(self, until=None):
        pieces = []
        pending = ""          # plain characters that share the same style are joined into one run
        pending_upright = None

        def flush():
            nonlocal pending, pending_upright
            if pending:
                pieces.append(run(pending, upright=pending_upright))
            pending, pending_upright = "", None

        while self.position < len(self.source):
            if until and self.source.startswith(until, self.position):
                break
            character = self.peek()
            if character in "_^":
                flush()
                base = pieces.pop() if pieces else run("")
                sub = sup = None
                while self.peek() in ("_", "^") and self.peek() != "":
                    which = self.take()
                    if which == "_":
                        sub = self.group()
                    else:
                        sup = self.group()
                if sub is not None and sup is not None:
                    pieces.append(f"<m:sSubSup><m:sSubSupPr>{CTRL}</m:sSubSupPr><m:e>{base}</m:e><m:sub>{sub}</m:sub><m:sup>{sup}</m:sup></m:sSubSup>")
                elif sub is not None:
                    pieces.append(f"<m:sSub><m:sSubPr>{CTRL}</m:sSubPr><m:e>{base}</m:e><m:sub>{sub}</m:sub></m:sSub>")
                else:
                    pieces.append(f"<m:sSup><m:sSupPr>{CTRL}</m:sSupPr><m:e>{base}</m:e><m:sup>{sup}</m:sup></m:sSup>")
                continue
            if character == " ":
                self.take()                      # spaces in the source are not spaces in the formula: use \, or \text
                continue
            if character not in "\\{}" and character != "":
                upright = not character.isalpha()
                # a letter that will carry a subscript or superscript must stay a separate run
                next_character = self.source[self.position + 1] if self.position + 1 < len(self.source) else ""
                if pending and (pending_upright != upright):
                    flush()
                if next_character in "_^" and pending:
                    flush()
                self.take()
                pending += character
                pending_upright = upright
                if next_character in "_^":
                    flush()
                continue
            flush()
            pieces.append(self.atom())
        flush()
        return "".join(pieces)


def to_omml(source):
    """LaTeX-like source to the inside of an <m:oMath> element."""
    parser = Parser(source.strip())
    result = parser.sequence()
    if parser.position != len(parser.source):
        raise ValueError("could not read the whole formula: " + source)
    return result


def inline(source):
    return f"<m:oMath>{to_omml(source)}</m:oMath>"


def display(source):
    return f"<m:oMathPara><m:oMath>{to_omml(source)}</m:oMath></m:oMathPara>"
