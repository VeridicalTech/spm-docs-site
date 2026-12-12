#!/usr/bin/env python3
"""Build the SPM documentation site (static, no JS framework).

    docs-site/.venv/bin/python docs-site/build.py

Reads content/*.md (+ front-matter title), renders with the shared page
shell into dist/. Copy-only assets live in assets/; brand assets are copied
into the flat dist/assets path used by the shared page template.
"""

from __future__ import annotations

import hashlib
import html
import json
import re
import shutil
import sys
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

try:
    import markdown
except ImportError:
    sys.exit(
        "markdown package missing. Create the venv: python3 -m venv docs-site/.venv "
        "&& docs-site/.venv/bin/pip install markdown pymdown-extensions"
    )

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
TEMPLATE = (ROOT / "templates" / "page.html").read_text(encoding="utf-8")
NOT_FOUND_TEMPLATE = (ROOT / "templates" / "404.html").read_text(encoding="utf-8")
DIST = ROOT / "dist"
SITE_URL = "https://docs.spmos.ai"
SITE_NAME = "SPM Documentation"
SYSTEM_NAME = "StellarPath Memory Operating System"
PRODUCT_NAME = "SPM"
PRODUCT_VERSION = ""
PRODUCT_RELEASE = PRODUCT_NAME
SOCIAL_IMAGE = "https://docs.spmos.ai/assets/orbit-light-transparent.png"
# Brand images are vendored here so the docs site builds without the console
# checkout next to it.
WEB_PUBLIC = ROOT / "assets" / "logo"

# Page inventory and sidebar order. Every published page is navigable: a page
# that a reader can reach but cannot find again is a documentation dead end.
# (slug, section, title)
PAGES = [
    ("index", "Start", "Overview"),
    ("quickstart", "Start", "Quickstart"),
    ("integrations", "Start", "Choose an integration"),
    ("authentication", "Start", "Authentication & API keys"),
    ("plans", "Start", "Plans & quotas"),
    ("self-host", "Start", "Self-host SPM Personal"),
    ("memory", "Guides", "Your memory"),
    ("memory-lifecycle", "Guides", "Correct, rate and promote memory"),
    ("teams", "Guides", "Teams, presence and hand-off"),
    ("mcp", "Guides", "MCP server"),
    ("mcp-tools", "Guides", "MCP tool reference"),
    ("python-sdk", "Guides", "Python SDK"),
    ("typescript-sdk", "Guides", "TypeScript client"),
    ("langchain", "Guides", "LangChain adapter"),
    ("connector", "Guides", "Evidence connector"),
    ("events", "Guides", "Lifecycle webhooks"),
    ("harnesses", "Guides", "Personal-agent harnesses"),
    ("verdicts", "Guides", "Recall verdicts"),
    ("data-plane", "Guides", "Data plane API"),
    ("transcripts", "Guides", "Capture local transcripts"),
    ("providers", "Guides", "Bring your own provider"),
    ("local-proxy", "Guides", "Local Proxy"),
    ("proxy-api", "Guides", "Provider proxy API"),
    ("proxy-behavior", "Guides", "Proxy behavior & safety"),
    ("best-practices", "Guides", "Best practices"),
    ("architecture", "Reference", "How SPM works"),
    ("security", "Reference", "Security"),
    ("faq", "Reference", "FAQ"),
    ("changelog", "Reference", "Changelog"),
    ("privacy", "Legal", "Privacy Policy"),
    ("terms", "Legal", "Terms of Service"),
]

MD_EXTENSIONS = ["fenced_code", "tables", "toc", "attr_list", "sane_lists"]
VERSIONED_SCOPED_PACKAGE = re.compile(
    r"(?<![A-Za-z0-9_.-])(@[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+@[A-Za-z0-9_.+-]+)"
)
INTERNAL_HTML_LINK = re.compile(
    r'href="(?P<slug>[a-z0-9-]+)\.html(?P<suffix>(?:[?#][^"]*)?)"'
)
FAQ_SECTION = re.compile(
    r"<h([23])(?:\s+[^>]*)?>(?P<question>.*?)</h\1>\s*<p>(?P<answer>.*?)</p>",
    re.IGNORECASE | re.DOTALL,
)

REQUIRED_METADATA = {"title", "description", "published", "updated", "applies_to"}


def protect_versioned_package_names(body_html: str) -> str:
    """Prevent Cloudflare from treating scoped package versions as email addresses."""
    return VERSIONED_SCOPED_PACKAGE.sub(
        r"<!--email_off-->\1<!--/email_off-->", body_html
    )


def canonicalize_internal_links(body_html: str) -> str:
    """Link to the extensionless routes Cloudflare Pages serves canonically."""
    return INTERNAL_HTML_LINK.sub(
        lambda match: f'href="/{match.group("slug")}{match.group("suffix")}"',
        body_html,
    )


def parse_source(md_file: Path) -> tuple[dict[str, str], str]:
    raw = md_file.read_text(encoding="utf-8")
    metadata: dict[str, str] = {}
    if raw.startswith("---"):
        _, front_matter, raw = raw.split("---", 2)
        for line in front_matter.splitlines():
            key, separator, value = line.partition(":")
            if separator:
                metadata[key.strip()] = value.strip()
    missing = sorted(REQUIRED_METADATA - metadata.keys())
    if missing:
        sys.exit(f"{md_file.name}: missing front-matter fields: {', '.join(missing)}")
    return metadata, raw


def canonical_url(slug: str) -> str:
    return f"{SITE_URL}/" if slug == "index" else f"{SITE_URL}/{slug}"


def asset_href(name: str) -> str:
    """Return a content-addressed asset URL.

    HTML and CSS are cached independently by the CDN and by browsers, so a
    stylesheet from the previous release can pair with fresh HTML. That pairing
    renders CSS-hidden affordances (the skip link) as visible page text. A
    content hash in the query string makes each release fetch its own assets
    while old pages keep the assets they were built with.
    """
    digest = hashlib.sha256((ROOT / "assets" / name).read_bytes()).hexdigest()[:12]
    return f"/assets/{name}?v={digest}"


def plain_text(fragment: str) -> str:
    text = html.unescape(re.sub(r"<[^>]+>", "", fragment))
    return " ".join(text.split())


def structured_data(slug: str, metadata: dict[str, str], body_html: str) -> str:
    url = canonical_url(slug)
    page_type = metadata.get("schema", "TechArticle")
    page = {
        "@type": page_type,
        "@id": f"{url}#page",
        "url": url,
        "name": metadata["title"],
        "headline": metadata["title"],
        "description": metadata["description"],
        "datePublished": metadata["published"],
        "dateModified": metadata["updated"],
        "inLanguage": "en",
        "isPartOf": {"@id": f"{SITE_URL}/#website"},
        "publisher": {"@id": "https://spmos.ai/#organization"},
        "about": metadata["applies_to"],
    }
    if page_type == "TechArticle":
        page["proficiencyLevel"] = "Developer"
    if page_type == "FAQPage":
        questions = [
            {
                "@type": "Question",
                "name": plain_text(match.group("question")),
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": plain_text(match.group("answer")),
                },
            }
            for match in FAQ_SECTION.finditer(body_html)
        ]
        if not questions:
            sys.exit(f"{slug}: FAQPage schema requires question-and-answer sections")
        page["mainEntity"] = questions
    breadcrumbs = [
        {"@type": "ListItem", "position": 1, "name": "SPM Documentation", "item": f"{SITE_URL}/"}
    ]
    if slug != "index":
        breadcrumbs.append(
            {"@type": "ListItem", "position": 2, "name": metadata["title"], "item": url}
        )
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Organization",
                "@id": "https://spmos.ai/#organization",
                "name": "Veridical Tech, Inc.",
                "url": "https://spmos.ai/",
            },
            {
                "@type": "WebSite",
                "@id": f"{SITE_URL}/#website",
                "url": f"{SITE_URL}/",
                "name": SITE_NAME,
                "publisher": {"@id": "https://spmos.ai/#organization"},
                "inLanguage": "en",
            },
            page,
            {
                "@type": "BreadcrumbList",
                "@id": f"{url}#breadcrumb",
                "itemListElement": breadcrumbs,
            },
        ],
    }
    return json.dumps(graph, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


def render_page(slug: str, metadata: dict[str, str], body_html: str, *, toc_tokens: list | None = None) -> str:
    sections: dict[str, list[tuple[str, str]]] = {}
    for s, section, t in PAGES:
        sections.setdefault(section, []).append((s, t))
    nav: list[str] = []
    for section, items in sections.items():
        nav.append(f'<p class="nav-section">{html.escape(section)}</p>')
        nav.append('<ul class="nav-list">')
        for s, t in items:
            href = "/" if s == "index" else f"/{s}"
            if s == slug:
                nav.append(
                    f'<li><a class="nav-link active" href="{href}" aria-current="page">'
                    f"{html.escape(t)}</a></li>"
                )
            else:
                nav.append(f'<li><a class="nav-link" href="{href}">{html.escape(t)}</a></li>')
        nav.append("</ul>")
    title = metadata["title"]
    description = metadata["description"]
    url = canonical_url(slug)
    page_type = "article" if metadata.get("schema", "TechArticle") == "TechArticle" else "website"
    social_image = metadata.get("social_image", SOCIAL_IMAGE)
    breadcrumb = ""
    if slug != "index":
        breadcrumb = (
            '<nav class="breadcrumbs" aria-label="Breadcrumb">'
            '<a href="/">Documentation</a><span aria-hidden="true">/</span>'
            f'<span aria-current="page">{html.escape(title)}</span></nav>'
        )
    toc_html = ""
    flat: list[dict] = []
    for token in toc_tokens or []:
        flat.extend(token.get("children", []) or [token])
    if len(flat) >= 3:
        items = "".join(
            f'<a class="toc-link" href="#{html.escape(item["id"])}">'
            f'{html.escape(item["name"])}</a>'
            for item in flat
        )
        toc_html = (
            '<nav class="page-toc" aria-label="On this page">'
            '<p class="nav-section">On this page</p>'
            + items
            + "</nav>"
        )
    page_meta = (
        '<p class="page-meta">'
        f'Published <time datetime="{html.escape(metadata["published"])}">{html.escape(metadata["published"])}</time>'
        ' <span aria-hidden="true">·</span> '
        f'Last reviewed <time datetime="{html.escape(metadata["updated"])}">{html.escape(metadata["updated"])}</time>'
        ' <span aria-hidden="true">·</span> '
        f'Applies to {html.escape(metadata["applies_to"])}'
        "</p>"
    )
    body_html = body_html.replace("</h1>", f"</h1>{page_meta}", 1)
    return (
        TEMPLATE.replace("{{CSS_HREF}}", html.escape(asset_href("site.css"), quote=True))
        .replace("{{JS_HREF}}", html.escape(asset_href("site.js"), quote=True))
        .replace("{{TITLE}}", html.escape(title))
        .replace("{{DESCRIPTION}}", html.escape(description, quote=True))
        .replace("{{CANONICAL_URL}}", html.escape(url, quote=True))
        .replace("{{OG_TYPE}}", page_type)
        .replace("{{SOCIAL_IMAGE}}", html.escape(social_image, quote=True))
        .replace("{{PUBLISHED}}", html.escape(metadata["published"], quote=True))
        .replace("{{UPDATED}}", html.escape(metadata["updated"], quote=True))
        .replace("{{STRUCTURED_DATA}}", structured_data(slug, metadata, body_html))
        .replace("{{SYSTEM_NAME}}", html.escape(SYSTEM_NAME))
        .replace("{{PRODUCT_NAME}}", html.escape(PRODUCT_NAME))
        .replace("{{PRODUCT_VERSION}}", html.escape(PRODUCT_VERSION))
        .replace("{{PRODUCT_RELEASE}}", html.escape(PRODUCT_RELEASE))
        .replace("{{NAV}}", "\n".join(nav))
        .replace("{{PAGE_TOC}}", toc_html)
        .replace('class="shell"', 'class="shell with-page-toc"' if toc_html else 'class="shell"', 1)
        .replace("{{BREADCRUMB}}", breadcrumb)
        .replace("{{CONTENT}}", body_html)
    )


def english_home(home_html: str) -> str:
    zh_title = "SPMOS 技术文档 — 可信任的自部署 AI"
    en_title = "SPMOS Docs — Trusted Self-Hosted AI"
    zh_desc = "SPMOS 技术文档。一件产品，在客户自己的环境里训练和运行：专属 LoRA、既有知识库、Context Gateway、行为约束和 Harness。数据、权重、规则和记录留在现场。"
    en_desc = "SPMOS documentation. One product, trained and run in the customer's environment: dedicated LoRA, the existing knowledge base, Context Gateway, behavior constraints, and Harness. Data, weights, rules, and the record stay on site."
    zh_answer = "SPMOS 由 Veridical Tech, Inc. 研发，面向需要把专业资料、业务规则与动作权限留在自己边界内的企业、小团队与独立专业人士。训练与运行均在客户提供的环境与服务器中完成。部署之后，模型、资料和记忆留在客户边界内。五部分是一件产品：专属 LoRA、既有知识库、Context Gateway、行为约束、Harness。"
    en_answer = "SPMOS is built by Veridical Tech, Inc. for enterprises, small teams, and independent professionals who keep proprietary workflows, rules, and action authority inside their own boundary. Training and execution run on servers the customer provides. Weights, data, and memory stay inside that boundary. Five parts are one product: dedicated LoRA, the existing knowledge base, Context Gateway, behavior constraints, and Harness."
    en = home_html.replace(
        '<html lang="zh-CN" data-site-lang="zh"',
        '<html lang="en" data-site-lang="en"',
        1,
    )
    en = en.replace(f"<title>{zh_title}</title>", f"<title>{en_title}</title>", 1)
    en = en.replace(f'content="{zh_desc}"', f'content="{en_desc}"')
    en = en.replace(f'content="{zh_title}"', f'content="{en_title}"')
    en = en.replace(
        '<link rel="canonical" href="https://docs.spmos.ai/" />',
        '<link rel="canonical" href="https://docs.spmos.ai/en" />',
        1,
    )
    en = en.replace(
        '<meta property="og:url" content="https://docs.spmos.ai/" />',
        '<meta property="og:url" content="https://docs.spmos.ai/en" />',
        1,
    )
    en = en.replace(
        '<meta property="og:locale" content="zh_CN" />\n  <meta property="og:locale:alternate" content="en_US" />',
        '<meta property="og:locale" content="en_US" />\n  <meta property="og:locale:alternate" content="zh_CN" />',
        1,
    )
    en = en.replace(
        '"@id":"https://docs.spmos.ai/#webpage","url":"https://docs.spmos.ai/","name":"SPMOS 技术文档 — 可信任的自部署 AI","inLanguage":"zh-CN"',
        '"@id":"https://docs.spmos.ai/en#webpage","url":"https://docs.spmos.ai/en","name":"SPMOS Docs — Trusted Self-Hosted AI","inLanguage":"en"',
        1,
    )
    en = en.replace(f'"description":"{zh_desc}"', f'"description":"{en_desc}"', 1)
    en = en.replace(f'<p id="answer-first">{zh_answer}</p>', f'<p id="answer-first">{en_answer}</p>', 1)
    static_ui_pairs = (
        ('<span class="text-spmos-orange">中文</span> / EN', '中文 / <span class="text-spmos-orange">EN</span>'),
        ('<span data-i18n="search_ph">搜索架构、API、Guard YAML、CLI...</span>', '<span data-i18n="search_ph">Search architecture, API, Guard YAML, CLI...</span>'),
        ('<span data-i18n="search_ph">搜索文档...</span>', '<span data-i18n="search_ph">Search architecture, API, Guard YAML, CLI...</span>'),
        ('<span data-i18n="copy_md">复制本页 Markdown</span>', '<span data-i18n="copy_md">Copy page as Markdown</span>'),
        ('data-i18n="on_this_page">本页目录</div>', 'data-i18n="on_this_page">On This Page</div>'),
        ('placeholder="搜索文档（如 LoRA、Guardrails、HMAC、MCP、CLI）..."', 'placeholder="Search docs (e.g. LoRA, Guardrails, HMAC, MCP, CLI, troubleshooting)..."'),
        ('<span data-i18n="s_nav">切换</span>', '<span data-i18n="s_nav">Navigate</span>'),
        ('<span data-i18n="s_open">打开</span>', '<span data-i18n="s_open">Open</span>'),
        ('<span data-i18n="s_close">关闭</span>', '<span data-i18n="s_close">Close</span>'),
        ('data-i18n="llms_desc">将下方索引粘贴给 Claude Code、Cursor 或 Codex，让编程 Agent 直接按 SPMOS 官方架构规范完成部署与接入：</p>', 'data-i18n="llms_desc">Paste this index into Claude Code, Cursor, or Codex so your coding agent can inspect and integrate SPMOS directly:</p>'),
        ('data-i18n="copy_llms_full">复制完整 /llms-full.txt</button>', 'data-i18n="copy_llms_full">Copy Full /llms-full.txt</button>'),
        ('data-i18n="copy_llms">复制 /llms.txt</button>', 'data-i18n="copy_llms">Copy /llms.txt</button>'),
    )
    for zh_str, en_str in static_ui_pairs:
        en = en.replace(zh_str, en_str, 1)
    if '<html lang="en" data-site-lang="en"' not in en or "https://docs.spmos.ai/en" not in en:
        sys.exit("English docs homepage was not derived")
    if zh_answer in en:
        sys.exit("English docs homepage still shows the Chinese answer")
    stripped = re.sub(r"<script\b[^>]*>[\s\S]*?</script>", "", en, flags=re.IGNORECASE)
    stripped = stripped.replace("中文 /", "")
    if re.search(r"[\u4e00-\u9fff]", stripped):
        sys.exit("English docs homepage still contains untranslated Chinese UI copy")
    return en


def write_machine_files(pages: list[tuple[str, dict[str, str]]]) -> None:
    updated = next(metadata["updated"] for slug, metadata in pages if slug == "index")
    alternates = "\n".join(
        [
            '    <xhtml:link rel="alternate" hreflang="zh" href="https://docs.spmos.ai/"/>',
            '    <xhtml:link rel="alternate" hreflang="zh-Hans" href="https://docs.spmos.ai/"/>',
            '    <xhtml:link rel="alternate" hreflang="zh-Hant" href="https://docs.spmos.ai/"/>',
            '    <xhtml:link rel="alternate" hreflang="en" href="https://docs.spmos.ai/en"/>',
            '    <xhtml:link rel="alternate" hreflang="x-default" href="https://docs.spmos.ai/en"/>',
        ]
    )
    sitemap_items = []
    for loc in ("https://docs.spmos.ai/", "https://docs.spmos.ai/en"):
        sitemap_items.append(
            "  <url>\n"
            f"    <loc>{xml_escape(loc)}</loc>\n"
            f"    <lastmod>{xml_escape(updated)}</lastmod>\n"
            f"{alternates}\n"
            "  </url>"
        )
    sitemap_body = "\n".join(sitemap_items)
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        f"{sitemap_body}\n"
        "</urlset>\n"
    )
    (DIST / "sitemap.xml").write_text(sitemap, encoding="utf-8")
    (DIST / "robots.txt").write_text(
        "\n".join(
            [
                "# Ordinary search and AI crawlers may read the public docs.",
                "User-agent: *",
                "Allow: /",
                "",
                "User-agent: GPTBot",
                "Allow: /",
                "",
                "User-agent: OAI-SearchBot",
                "Allow: /",
                "",
                "User-agent: ChatGPT-User",
                "Allow: /",
                "",
                "User-agent: ClaudeBot",
                "Allow: /",
                "",
                "User-agent: Claude-User",
                "Allow: /",
                "",
                "User-agent: PerplexityBot",
                "Allow: /",
                "",
                "User-agent: Google-Extended",
                "Allow: /",
                "",
                "User-agent: Applebot-Extended",
                "Allow: /",
                "",
                "Sitemap: https://docs.spmos.ai/sitemap.xml",
                "",
            ]
        ),
        encoding="utf-8",
    )
    (DIST / "_headers").write_text(
        "/*\n"
        "  Cache-Control: public, max-age=300, stale-while-revalidate=300, stale-if-error=86400\n",
        encoding="utf-8",
    )
    # Pages retired from the navigation are still cited from GitHub, Hugging
    # Face, veridicaltech.com and the claim registry, so they redirect instead
    # of 404ing. Cloudflare Pages reads this file.
    (DIST / "_redirects").write_text(
        "/benchmarks /faq 301\n"
        "/technical-report /architecture 301\n"
        "/official-definitions /architecture 301\n"
        # Browsers ask for these two paths regardless of the declared icon.
        "/favicon.ico /assets/orbit-favicon-64.webp 301\n"
        "/apple-touch-icon.png /assets/orbit-lockup-186.webp 301\n",
        encoding="utf-8",
    )
    for name in ("llms.txt", "llms-full.txt"):
        source = CONTENT / name
        if not source.is_file():
            sys.exit(f"{source.name} is missing")
        text = source.read_text(encoding="utf-8")
        if "StellarPath Memory Operating System" in text or "27B" in text:
            sys.exit(f"{source.name} still uses a retired positioning claim")
        (DIST / name).write_text(text, encoding="utf-8")


def main() -> None:
    if DIST.exists():
        shutil.rmtree(DIST)
    (DIST / "assets").mkdir(parents=True)

    for name in ("site.css", "site.js", "social-icons.svg", "mcp-conformance.py", "lucide.min.js", "spmos-docs.css"):
        shutil.copy(ROOT / "assets" / name, DIST / "assets" / name)
    # The media kit tells editors to attach this URL as the post image, so it
    # has to exist at a stable path rather than as a build-time hash.
    for social_img in ("spmos-technical-report-social.png", "spmos-og-card.jpg"):
        shutil.copy(
            ROOT / "assets" / "social" / social_img,
            DIST / "assets" / social_img,
        )
    for name in (
        "orbit-favicon-64.webp",
        "orbit-lockup-186.webp",
        "orbit-light-transparent.png",
    ):
        shutil.copy(WEB_PUBLIC / name, DIST / "assets" / name)
    expected_slugs = [slug for slug, _, _ in PAGES]
    actual_slugs = sorted(path.stem for path in CONTENT.glob("*.md"))
    if sorted(expected_slugs) != actual_slugs:
        missing = sorted(set(expected_slugs) - set(actual_slugs))
        extra = sorted(set(actual_slugs) - set(expected_slugs))
        sys.exit(f"Page inventory mismatch; missing={missing}, extra={extra}")

    pages: list[tuple[str, dict[str, str]]] = []
    published_home = CONTENT / "index.html"
    if not published_home.is_file():
        sys.exit("content/index.html is missing")
    for slug in expected_slugs:
        metadata, raw = parse_source(CONTENT / f"{slug}.md")
        if slug == "index":
            # The published homepage is the supplied page, copied unchanged.
            shutil.copyfile(published_home, DIST / "index.html")
            en_dir = DIST / "en"
            en_dir.mkdir(parents=True, exist_ok=True)
            (en_dir / "index.html").write_text(
                english_home(published_home.read_text(encoding="utf-8")),
                encoding="utf-8",
            )
            pages.append((slug, metadata))
            print("  index.html")
            print("  en/index.html")
            continue
        md = markdown.Markdown(extensions=MD_EXTENSIONS)
        body = canonicalize_internal_links(
            protect_versioned_package_names(md.convert(raw))
        )
        (DIST / f"{slug}.html").write_text(
            render_page(slug, metadata, body, toc_tokens=md.toc_tokens),
            encoding="utf-8",
        )
        pages.append((slug, metadata))
        print(f"  {slug}.html")
    (DIST / "404.html").write_text(
        NOT_FOUND_TEMPLATE.replace("{{CSS_HREF}}", html.escape(asset_href("site.css"), quote=True)).replace(
            "{{JS_HREF}}", html.escape(asset_href("site.js"), quote=True)
        ),
        encoding="utf-8",
    )
    write_machine_files(pages)
    print(f"Built {len(pages)} pages and machine files -> {DIST}")


if __name__ == "__main__":
    main()
