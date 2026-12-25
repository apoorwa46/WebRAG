"""
Function / Component	Purpose
requests.get()	Downloads the webpage HTML
BeautifulSoup()	Parses HTML into a searchable structure
find()	Locates the article title
select_one()	Locates the main article content
decompose()	Removes unwanted HTML elements
"""

import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urljoin
import re


HEADERS = {
    "User-Agent": "WebRAG/1.0 (Educational Research Project)"
}


def validate_wikipedia_url(url: str) -> bool:
    """Validate that the supplied URL belongs to Wikipedia.   Sample URL: https://en.wikipedia.org/wiki/OpenAI"""

    parsed = urlparse(url)

    valid_domain = (
        parsed.hostname == "wikipedia.org"
        or (
            parsed.hostname is not None
            and parsed.hostname.endswith(".wikipedia.org")
        )
    )

    return (
        parsed.scheme == "https"
        and valid_domain
        and parsed.path.startswith("/wiki/")
    )


def scrape_wikipedia(url: str) -> dict:
    """
    Extract structured content from a Wikipedia article.
    """

    if not validate_wikipedia_url(url):
        raise ValueError("Please provide a valid Wikipedia article URL.")

    response = requests.get(
        url,
        headers=HEADERS,
        timeout=20
    )

    response.raise_for_status()

    soup = BeautifulSoup(response.text, "lxml")

    # Extract article title
    title_tag = soup.find("h1", id="firstHeading")

    if not title_tag:
        raise ValueError("Could not find the article title.")

    title = title_tag.get_text(" ", strip=True)

    # Locate article content
    content = soup.select_one("#mw-content-text .mw-parser-output")

    if not content:
        raise ValueError("Could not extract article content.")

    # Remove unnecessary HTML elements
    for element in content.select(
        "script, style, sup, table, figure, "
        ".mw-editsection, .navbox, .metadata, "
        ".ambox, .hatnote, .reference"
    ):
        element.decompose()

    sections = []
    current_heading = "Introduction"
    current_paragraphs = []

    def save_section():
        if current_paragraphs:
            sections.append({
                "heading": current_heading,
                "text": "\n\n".join(current_paragraphs)
            })

    # Extract headings and paragraphs in document order

    # Extract headings, paragraphs and list items
    for element in content.find_all(
        ["h2", "h3", "h4", "p", "li"],
        recursive=True
    ):

        if element.name in ["h2", "h3", "h4"]:

            save_section()

            current_heading = element.get_text(
                " ", strip=True
            )

            current_paragraphs = []

        elif element.name == "p":

            # Avoid duplicating paragraphs inside list items
            if element.find_parent("li") is not None:
                continue

            paragraph = clean_text(
                element.get_text(" ", strip=True)
            )

            if paragraph:
                current_paragraphs.append(paragraph)

        elif element.name == "li":

            # Avoid extracting nested list items twice
            if element.find_parent("li") is not None:
                continue

            item_text = clean_text(
                element.get_text(" ", strip=True)
            )

            if item_text:
                current_paragraphs.append(item_text)

    # for element in content.find_all(
    #     ["h2", "h3", "h4", "p"],
    #     recursive=True
    # ):

    #     if element.name in ["h2", "h3", "h4"]:
    #         save_section()

    #         current_heading = element.get_text(
    #             " ", strip=True
    #         )

    #         current_paragraphs = []

    #     elif element.name == "p":
    #         paragraph = clean_text(
    #             element.get_text(" ", strip=True)
    #         )

    #         if paragraph:
    #             current_paragraphs.append(paragraph)

    save_section()

    # Extract article links
    # links = []

    # for anchor in content.find_all("a", href=True):
    #     href = anchor["href"]

    #     if href.startswith("/wiki/"):
    #         links.append({
    #             "text": anchor.get_text(" ", strip=True),
    #             "url": urljoin(url, href)
    #         })
    # Extract internal Wikipedia links
    links = []
    seen_links = set()

    for anchor in content.find_all("a", href=True):

        href = anchor["href"].strip()

        absolute_url = urljoin(url, href)
        parsed_link = urlparse(absolute_url)

        if (
            parsed_link.hostname == urlparse(url).hostname
            and parsed_link.path.startswith("/wiki/")
        ):

            clean_url = parsed_link._replace(
                query="",
                fragment=""
            ).geturl()

            if clean_url not in seen_links and clean_url != url:

                link_text = clean_text(
                    anchor.get_text(" ", strip=True)
                )

                if link_text:
                    links.append({
                        "text": link_text,
                        "url": clean_url
                    })

                    seen_links.add(clean_url)

    full_text = "\n\n".join(
        section["text"] for section in sections
    )

    if not full_text.strip():
        raise ValueError("No readable article text was found.")

    return {
        "title": title,
        "source_url": url,
        "sections": sections,
        "links": links,
        "full_text": full_text
    }

def clean_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text)

    # Remove unwanted spaces before punctuation
    text = re.sub(r"\s+([,.;:!?%)])", r"\1", text)

    # Remove unwanted spaces after opening brackets
    text = re.sub(r"([(])\s+", r"\1", text)

    return text.strip()