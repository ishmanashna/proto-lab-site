#!/usr/bin/env python3
"""Refresh the static gallery from the lab's latest good browser builds."""

import argparse
from html import escape
from io import BytesIO
import json
from pathlib import Path
import re
from shutil import copyfile
from string import Template
from tempfile import TemporaryDirectory


SITE = Path(__file__).resolve().parent
DEFAULT_LAB = SITE.parent / "proto-burn"
OLD_BRAND = re.compile(rb"impe" rb"ri[uv]m", re.IGNORECASE)
BARLOW_LICENSE = Path("protos/deep-space/game/src/assets/type/OFL.txt")

# Opening actions in the current builds. Games that open in play need no action.
OPENING_BUTTONS = {
    "blake-jrpg": "Begin battle",
    "deadpan-football": "Kick off",
    "deep-space": "Begin survey",
    "gates-runner": "Start marching",
    "ghosting": "Raise the curtain",
    "god-game": "Answer the prayer",
    "great-battles": "The Cinder Strait",
    "guilt-horror": "Begin shift",
}

PAGE = Template("""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="$description">
  <meta name="theme-color" content="#f3f0e8">
  <title>The Prototype Lab</title>
  <link rel="stylesheet" href="gallery.css">
</head>
<body id="top">
  <header class="masthead wrap">
    <span class="wordmark"><span class="mark" aria-hidden="true"></span>The Prototype Lab</span>
    <a class="jump" href="#games">Browse all $total games</a>
  </header>
  <main class="wrap">
    <section class="hero" aria-labelledby="gallery-title">
      <div>
        <h1 id="gallery-title"><span>Play</span> the lab.</h1>
        <p class="eyebrow">DONT WORK / BROWSER PROTOTYPES</p>
        <p class="lede">$description</p>
      </div>
      <div class="headliner">
$feature
        <button id="shuffle-headliner" class="shuffle" type="button" aria-controls="headliner-game" hidden><span aria-hidden="true">⤨</span> Shuffle headliner</button>
        <span id="headliner-status" class="visually-hidden" role="status"></span>
      </div>
    </section>
$shelves
  </main>
  <footer class="footer wrap">
    <a class="jump" href="#top">Back to top</a>
  </footer>
  <script src="headliner.js" defer></script>
</body>
</html>
""")


def load_games():
    games = json.loads((SITE / "games.json").read_text(encoding="utf-8"))
    slugs = set()
    for game in games:
        slug = game["slug"]
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) or slug in slugs:
            raise ValueError(f"Invalid or duplicate game slug: {slug}")
        slugs.add(slug)
        for key in ("title", "genre", "pitch"):
            if not game[key].strip():
                raise ValueError(f"{slug} is missing its {key}")
    if len(games) < 2:
        raise ValueError("List at least two games in games.json")
    return games


def game_card(game, featured=False):
    slug = game["slug"]
    title = escape(game["title"])
    genre = escape(game["genre"])
    pitch = escape(game["pitch"])
    style = "game game--feature" if featured else "game"
    heading = "h2" if featured else "h3"
    image_loading = 'fetchpriority="high"' if featured else 'loading="lazy"'
    play_label = "Play" if featured else ""
    link_label = f"Featured: {title}" if featured else f"Play {title}"
    indent = "      " if featured else "        "
    feature_id = ' id="headliner-game"' if featured else ""
    markup = f"""<a{feature_id} class="{style}" href="games/{slug}.html" aria-label="{link_label}">
  <img src="shots/{slug}.webp" width="960" height="540" alt="" {image_loading}>
  <div class="game__body">
    <div>
      <p class="genre">{genre}</p>
      <{heading}>{title}</{heading}>
      <p class="pitch">{pitch}</p>
    </div>
    <span class="play" aria-hidden="true">{play_label}</span>
  </div>
</a>"""
    return "\n".join(indent + line for line in markup.splitlines())


def load_groups():
    """Shelf headings and their one-line notes, in page order (groups.json). Games without a group go on the first."""
    path = SITE / "groups.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else [{"name": "More games", "note": ""}]


def render_shelves(games, groups):
    by_name = {group["name"]: {**group, "games": []} for group in groups}
    default_name = "Standalone prototypes" if "Standalone prototypes" in by_name else groups[0]["name"]
    for game in games:
        name = game.get("group") or default_name
        by_name.setdefault(name, {"name": name, "games": []})["games"].append(game)

    used = {"top", "games", "games-1", "gallery-title"}
    shelves, nav = [], []
    for group in by_name.values():
        members = group["games"]
        if not members:
            continue
        name = group["name"]
        stem = re.sub(r"[^a-z0-9]+", "-", group.get("id", name).lower()).strip("-") or "batch"
        anchor = stem
        number = 2
        while anchor in used:
            anchor = f"{stem}-{number}"
            number += 1
        used.add(anchor)
        label = f'<p class="eyebrow">{escape(group["label"])}</p>' if group.get("label") else ""
        note = f'<p class="shelf__note">{escape(group["note"])}</p>' if group.get("note") else ""
        cards = "\n".join(game_card(game) for game in members)
        alias = '<span id="games-1"></span>' if name == "Ten genres, one formula" else ""
        count = len(members)
        nav.append(f'<a href="#{anchor}">{escape(name)} <span>{count}</span></a>')
        shelves.append(f"""    {alias}<section class="shelf" id="{anchor}" aria-labelledby="{anchor}-title">
      <div class="shelf__head">
        {label}
        <h2 id="{anchor}-title">{escape(name)}</h2>
        {note}
      </div>
      <div class="grid">
{cards}
      </div>
    </section>""")
    links = "\n      ".join(nav)
    sections = "\n".join(shelves)
    return f"""    <div id="games">
      <nav class="shelf-nav" aria-label="Prototype collections">
      {links}
      </nav>
{sections}
    </div>"""


def render_index(games):
    feature = next((game for game in games if game["slug"] == "backtrack"), games[0])
    page = PAGE.substitute(
        description="Play small experiments from the Dont Work studio. Pick a collection or jump straight into a game.",
        total=len(games),
        feature=game_card(feature, featured=True),
        shelves=render_shelves(games, load_groups()),
    )
    return page.encode("utf-8")


def gallery_build(source):
    html = source.read_bytes()
    if not html.rstrip().lower().endswith(b"</html>"):
        raise ValueError(f"{source} looks incomplete. Wait for the next good build and retry.")

    if source.stem == "great-battles" and OLD_BRAND.search(html):
        # Compatibility with the earlier build while its author updates the source.
        # Replace all of its save-key prefixes together so reads and writes agree.
        legacy = b"Impe" b"rivm"
        title = b"The Great Battles of Everything"
        html = html.replace(legacy + " IV · ".encode("utf-8") + title, title)
        html = html.replace(legacy + b" IV", title)
        html = html.replace(
            legacy.upper() + b' <b>IV</b></span><span class="brand-sub">' + title,
            b'The Great Battles</span><span class="brand-sub">of Everything',
        )
        html = re.sub(legacy.lower() + rb"(?=[.-])", b"great-battles", html)

    check_brand(html, source.name)
    return html


def check_brand(content, filename):
    if OLD_BRAND.search(content):
        raise ValueError(f"An old game name still appears in {filename}. Refresh was stopped.")


def capture_shots(staging, games):
    try:
        from PIL import Image
        from playwright.sync_api import sync_playwright
    except ImportError as error:
        raise ValueError("--shots needs Pillow and Playwright. See PUBLISH.md for setup.") from error

    (staging / "shots").mkdir(exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chromium", args=["--mute-audio"])
        try:
            for game in games:
                slug = game["slug"]
                # Fresh saves for each frame, with only one game open at a time.
                context = browser.new_context(viewport={"width": 1280, "height": 720})
                try:
                    page = context.new_page()
                    page_errors = []
                    page.on("pageerror", lambda error: page_errors.append(str(error)))
                    page.goto((staging / "games" / f"{slug}.html").as_uri(), wait_until="load", timeout=20000)
                    if button_text := OPENING_BUTTONS.get(slug):
                        button = page.get_by_role("button", name=button_text).first
                        if button.is_visible() and button.is_enabled():
                            button.click(timeout=5000)
                    page.wait_for_timeout(950)
                    frame = page.screenshot(timeout=10000)
                    if page_errors:
                        raise ValueError(f"{slug} raised a browser error: {page_errors[0]}")
                    with Image.open(BytesIO(frame)) as image:
                        thumbnail = image.convert("RGB").resize((960, 540), Image.Resampling.LANCZOS)
                        thumbnail.save(staging / "shots" / f"{slug}.webp", quality=80, method=4)
                    print(f"Captured {game['title']}", flush=True)
                finally:
                    context.close()
        finally:
            browser.close()


def convert_shots(staging, games):
    """Games that bring their own screenshot (games.json "shot", a path beside the site's folder)."""
    try:
        from PIL import Image
    except ImportError as error:
        raise ValueError("A game's own shot needs Pillow. See PUBLISH.md for setup.") from error
    for game in games:
        with Image.open(SITE.parent / game["shot"]) as image:
            thumbnail = image.convert("RGB").resize((960, 540), Image.Resampling.LANCZOS)
            thumbnail.save(staging / "shots" / f"{game['slug']}.webp", quality=80, method=4)


def refresh(lab, take_shots):
    games = load_games()
    index = render_index(games)
    check_brand(index, "index.html")

    # Stage every input before replacing any working file. Temporary files live
    # beside the site on the same drive so each replacement is atomic.
    with TemporaryDirectory(prefix=".gallery-refresh-", dir=SITE.parent) as temp_dir:
        staging = Path(temp_dir)
        (staging / "games").mkdir()
        (staging / "licenses").mkdir()
        outputs = []
        for game in games:
            slug = game["slug"]
            game_file = Path("games") / f"{slug}.html"
            source = SITE.parent / game["source"] if game.get("source") else lab / "builds" / game_file.name
            if not game.get("source") and not source.is_file() and (SITE / game_file).is_file():
                source = SITE / game_file  # published from elsewhere (publish.py gallery): keep the live copy
            (staging / game_file).write_bytes(gallery_build(source))
            outputs.append(game_file)
            shot_file = Path("shots") / f"{slug}.webp"
            if game.get("shot"):
                outputs.append(shot_file)
            elif take_shots:
                outputs.append(shot_file)
            elif not (SITE / shot_file).is_file():
                raise ValueError(f"{shot_file} is missing. Run refresh.py --shots.")

        license_file = Path("licenses/barlow-OFL.txt")
        copyfile(lab / BARLOW_LICENSE, staging / license_file)
        outputs.extend((license_file, Path("index.html")))
        (staging / "index.html").write_bytes(index)
        (staging / "shots").mkdir(exist_ok=True)
        given = [game for game in games if game.get("shot")]
        if given:
            convert_shots(staging, given)
        if take_shots:
            capture_shots(staging, [game for game in games if not game.get("shot")])

        for relative in outputs:
            target = SITE / relative
            target.parent.mkdir(exist_ok=True)
            (staging / relative).replace(target)
    print(f"Refreshed {len(games)} games. Open {SITE / 'index.html'}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lab", type=Path, default=DEFAULT_LAB, help="path to the proto-burn checkout")
    parser.add_argument("--shots", action="store_true", help="recapture game screenshots in Chromium")
    parser.add_argument("--index-only", action="store_true", help="regenerate the catalog without copying builds or shots")
    args = parser.parse_args()
    try:
        if args.index_only:
            index = render_index(load_games())
            check_brand(index, "index.html")
            (SITE / "index.html").write_bytes(index)
        else:
            refresh(args.lab.resolve(), args.shots)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Refresh failed: {error}\n")


if __name__ == "__main__":
    main()
