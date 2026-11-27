import re
from markupsafe import Markup, escape

_BULLET = re.compile(r"^\s*(?:[•●▪◦\-–—*]|\d+[.)]|[٠-٩]+[.)])\s+(.*)$")


def rich_text(value):
    """Turn plain announcement text into safe HTML.

    - a blank line starts a new paragraph
    - lines starting with -, •, * or 1. become a bullet list
    - everything is HTML-escaped first, so admins can't inject markup
    """
    if not value:
        return ""
    text = str(value).replace("\r\n", "\n").replace("\r", "\n")
    # bullets pasted inline ("... : • one • two") get their own line
    text = re.sub(r"[ \t]*•[ \t]*", "\n• ", text)

    out, para, items = [], [], []

    def flush_para():
        if para:
            out.append("<p>" + "<br>".join(para) + "</p>")
            para.clear()

    def flush_list():
        if items:
            out.append("<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>")
            items.clear()

    for raw in text.split("\n"):
        line = raw.strip()
        if not line:
            flush_para()
            flush_list()
            continue
        m = _BULLET.match(line)
        if m:
            flush_para()
            items.append(str(escape(m.group(1))))
        else:
            flush_list()
            para.append(str(escape(line)))

    flush_para()
    flush_list()
    return Markup("".join(out))
