import json
import re

from unidecode import unidecode
from wordcloud import WordCloud


def make_text_json_safe(text: str) -> str:
    return json.loads(json.dumps(unidecode(text)).replace("\n", "\\n"))


def make_slug_from_text(title: str) -> str:
    title = make_text_json_safe(title.lower())
    title = re.sub(r"[^\w\s-]", "", title)
    title = re.sub(r"\s{1,}", "-", title)
    return title.strip("-")


def optimize_text_for_search(text: str) -> str:
    text = make_text_json_safe(text.lower())
    text = re.sub(r"\s{2,}", " ", text)
    text = re.sub(r"[^\w\s-]", "", text)
    return text


def make_fts_query(search: str) -> str | None:
    """Turn free text into a safe FTS5 query (quoted prefix terms joined by AND)."""
    tokens = re.findall(r"\w+", unidecode(search.lower()))
    if not tokens:
        return None
    return " AND ".join(f'"{token}"*' for token in tokens[:12])


def get_word_cloud_svg(text: str) -> str:
    wordcloud = WordCloud(width=600, height=400, background_color="white").generate(
        text
    )
    return wordcloud.to_svg()
