"""Turn the messy code markup of old dasBlog / Windows Live Writer posts into clean fenced code blocks.

Handled sources:
  * <pre> blocks (dasBlog editor, Live Writer 'Insert Code' plugins with lnum line numbers)
  * Visual Studio 'Copy as HTML' blocks: <div style="font-family: Consolas"> with one <p> per line
  * multi-line <font face="Consolas|Courier New"> blocks
Blocks are replaced by a placeholder paragraph before the HTML->Markdown conversion and
re-inserted afterwards, so whitespace/indentation inside code is never touched.
"""
import re

from bs4 import BeautifulSoup, NavigableString

MONO = re.compile(r"courier|consolas|monospace|lucida console|monaco|menlo", re.I)
TOKEN = "ZZCODEBLOCKZZ{:04d}ZZ"
TOKEN_RE = re.compile(r"ZZCODEBLOCKZZ(\d{4})ZZ")


def is_mono(tag) -> bool:
    if tag.name == "pre":
        return True
    fam = re.search(r"font-family\s*:\s*([^;]+)", tag.get("style", ""), re.I)
    return bool((fam and MONO.search(fam.group(1))) or MONO.search(tag.get("face", "")))


def _clean(text: str) -> str:
    return text.replace("\u00a0", " ").replace("\u200b", "").replace("\r\n", "\n").replace("\r", "\n")


def _strip_line_numbers(lines):
    """Remove 'Copy as HTML' / Live Writer line numbers when every non-empty line carries one."""
    pat = re.compile(r"^\s*(\d+)\s?:?\s?")
    nums = []
    for ln in lines:
        if ln.strip():
            m = pat.match(ln)
            if not m:
                return lines
            nums.append(int(m.group(1)))
    if len(nums) >= 2 and all(b - a == 1 for a, b in zip(nums, nums[1:])):
        return [pat.sub("", ln, count=1) if ln.strip() else ln for ln in lines]
    return lines


def block_lines(el) -> list:
    for br in el.find_all("br"):
        br.replace_with("\n")
    for span in el.find_all("span", class_=re.compile(r"\blnum\b")):
        span.decompose()
    ps = el.find_all("p")
    if ps:
        lines = [_clean(p.get_text()) for p in ps]
    else:
        lines = _clean(el.get_text()).split("\n")
    return [ln.rstrip() for ln in lines]


def finish_lines(lines: list) -> str:
    lines = _strip_line_numbers(lines)
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    return "\n".join(lines)


def block_text(el) -> str:
    return finish_lines(block_lines(el))



def guess_language(code: str) -> str:
    c = code
    if re.search(r"<%@|<asp:|runat\s*=\s*[\"']server|<%=|<%#", c):
        return "html"
    if re.search(r"<\?xml|<configuration|<connectionStrings|<system\.web|<appSettings|^\s*<[\w:.-]+[^>]*>.*</[\w:.-]+>\s*$", c, re.M):
        return "xml"
    if re.search(r"^\s*(SELECT|INSERT INTO|UPDATE|DELETE FROM|CREATE (TABLE|FUNCTION|PROCEDURE|PROC|DATABASE|VIEW)|ALTER |DECLARE @|EXEC |IF EXISTS|USE \w+)\b", c, re.I | re.M):
        return "sql"
    if re.search(r"\b(Dim |End (Sub|Function|If|Class)|Imports |Handles |ByVal |Private Sub|Protected Sub|Public Sub|Then$|Next$)", c, re.M):
        return "vbnet"
    if re.search(r"^\s*(PM>|PS [A-Z]:|PS>|npm |dotnet |gulp |nuget |git |cd |aspnet_\w+|sqlcmd|msbuild)", c, re.M):
        return "powershell" if re.search(r"^\s*(PM>|PS)", c, re.M) else "bash"
    if re.search(r"\bfunction\s*\(|\brequire\(|console\.log|\bdocument\.|\$\(|\bprocess\.\w+|\.listen\(", c) and not re.search(r"\b(using System|namespace |public (class|static|void))", c):
        return "javascript"
    if re.search(r"\b(using System|namespace |public (static |partial |class |void |string |int |bool )|private (static |void |string |int )|protected (override |void )|\bvar \w+ =|=>|foreach \(|string\[\]|\bnew \w+\(|return )", c):
        return "csharp"
    if re.search(r"\bvar \w+\s*=", c):
        return "javascript"
    if re.search(r"^\s*[\w.#\[\]:>-]+\s*\{[^}]*:[^}]*\}?", c, re.M):
        return "css"
    return "text"


def extract_code_blocks(soup: BeautifulSoup, blocks: list) -> None:
    """Replace code elements in `soup` by placeholder paragraphs; fill `blocks` with (lang, code, source)."""
    replaced = set()
    for el in list(soup.find_all(True)):
        if el.attrs is None or not is_mono(el) or any(id(p) in replaced for p in el.parents):
            continue
        block_like = el.name in ("pre", "div", "table", "blockquote", "p") or el.find("br") or len(el.find_all("p")) > 1
        if not block_like or not _clean(el.get_text()).strip():
            continue
        lines = block_lines(el)
        # Live Writer code plugins sometimes emit one <pre> per line: merge consecutive sibling <pre> elements.
        merged = []
        if el.name == "pre":
            nxt = el.next_sibling
            while True:
                while isinstance(nxt, NavigableString) and not nxt.strip():
                    nxt = nxt.next_sibling
                if getattr(nxt, "name", None) != "pre":
                    break
                lines += block_lines(nxt)
                merged.append(nxt)
                nxt = nxt.next_sibling
        code = finish_lines(lines)
        if not code.strip():
            continue
        # a lone short monospace <div>/<p> without newlines is inline-ish: leave it to the normal conversion
        if "\n" not in code and el.name != "pre" and len(code) < 80:
            continue
        idx = len(blocks)
        blocks.append({"lang": guess_language(code), "code": code, "source": el.name})
        placeholder = soup.new_tag("p")
        placeholder.string = TOKEN.format(idx)
        replaced.add(id(el))
        for s in merged:
            replaced.add(id(s))
            s.decompose()
        el.replace_with(placeholder)


def restore_code_blocks(markdown: str, blocks: list) -> str:
    def repl(m):
        b = blocks[int(m.group(1))]
        fence = "```"
        while fence in b["code"]:
            fence += "`"
        block = f"{fence}{b['lang'] if b['lang'] != 'text' else ''}\n{b['code']}\n{fence}"
        # Liquid would try to evaluate {{ }} and {% %} inside code samples
        if "{{" in b["code"] or "{%" in b["code"] or "{#" in b["code"]:
            block = "{% raw %}\n" + block + "\n{% endraw %}"
        return block

    return TOKEN_RE.sub(repl, markdown)
