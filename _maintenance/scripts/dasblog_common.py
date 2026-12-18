"""Shared helpers for reading the original dasBlog export and the current Jekyll posts."""
import html
import re
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

OLD_BLOG = Path(r"C:\Users\SD883979\OneDrive - SD Worx\Documents\old_laptop\blog\oldblog")
REPO = Path(__file__).resolve().parents[2]
POSTS = REPO / "_posts"
IMAGES = REPO / "images"
NS = {"d": "urn:newtelligence-com:dasblog:runtime:data"}
LOCAL_SITE = "http://127.0.0.1:4000"


def load_old_entries():
    """Return {guid(lowercase): entry dict} from every *.dayentry.xml in the old dasBlog folder."""
    entries = {}
    for xml_file in sorted(OLD_BLOG.glob("*.dayentry.xml")):
        root = ET.parse(xml_file).getroot()
        for e in root.findall("d:Entries/d:Entry", NS):
            t = lambda tag: e.findtext(f"d:{tag}", namespaces=NS) or ""
            guid = t("EntryId").lower()
            entries[guid] = {
                "guid": guid,
                "title": t("Title"),
                "created": datetime.fromisoformat(t("Created")),
                # ElementTree already decoded the XML escaping once; a second unescape would turn literal "&lt;" text into real tags.
                "html": t("Content"),
                "categories": t("Categories"),
                "xml_file": xml_file.name,
            }
    return entries


FRONT_RE = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n", re.S)


def split_post(path: Path):
    """Return (front_matter_text, body_text) for a Jekyll post."""
    text = path.read_text(encoding="utf-8")
    m = FRONT_RE.match(text)
    if not m:
        return "", text
    return m.group(1), text[m.end():]


def front_value(front: str, key: str):
    m = re.search(rf'^{key}:\s*"?(.*?)"?\s*$', front, re.M)
    return m.group(1) if m else None


def post_files():
    """All post files: the converted dasBlog posts (.md) and the newer Jekyll-era posts (.markdown)."""
    return sorted(list(POSTS.glob("*.md")) + list(POSTS.glob("*.markdown")))


def load_current_posts():
    """Return {guid(lowercase): path} for current posts that carry a dasBlog guid."""
    result = {}
    for p in sorted(POSTS.glob("*.md")):
        front, _ = split_post(p)
        g = front_value(front, "guid")
        if g:
            result[g.lower()] = p
    return result


ALLOWED_TAGS = {"a", "b", "strong", "i", "em", "u", "br"}


def comment_html(content: str) -> str:
    """Sanitise a dasBlog comment: keep only simple formatting and http(s) links (rel=nofollow), escape everything else."""
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(content.strip(), "html.parser")
    for tag in soup.find_all(True):
        if tag.name not in ALLOWED_TAGS:
            tag.unwrap()
        elif tag.name == "a":
            href = tag.get("href", "")
            label = tag.get_text()
            tag.attrs = {"href": href, "rel": "nofollow ugc noopener"} if href.lower().startswith(("http://", "https://")) else {}
            if not tag.attrs:
                tag.unwrap()
            elif label.rstrip().endswith(("...", "\u2026")):
                tag.string = href  # Disqus shortens the visible link text; show the real address
        else:
            tag.attrs = {}
    out = str(soup).replace("\r\n", "\n")
    return "<br>\n".join(ln.strip() for ln in out.split("\n"))


def comment_plain(content: str) -> str:
    from bs4 import BeautifulSoup
    return BeautifulSoup(content.strip(), "html.parser").get_text().replace("\r\n", "\n").strip()
