#!/usr/bin/env python3
"""Build selfsovereigndating.com: index.html (landing + gallery) and manual.html (User's Guide).

Copies the mockup PNGs (light / dark / night) from ../mockups as resized JPEGs into img/<theme>/.
Usage: python3 gen_site.py [--no-images]
"""
import html, os, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent
# mockups live in the love repository (design/mockups); set LOVE_MOCKUPS to override.
# Without it, look for a love checkout beside this repository or one level up.
_cands = [ROOT.parent / "love/design/mockups", ROOT.parent.parent / "love/design/mockups"]
MOCK = pathlib.Path(os.environ.get("LOVE_MOCKUPS") or next((c for c in _cands if c.is_dir()), _cands[0])).resolve()
ICONS = MOCK / "vendor/lucide/icons"
DOMAIN = "selfsovereigndating.com"
import hashlib
VER = hashlib.sha1((ROOT / "src/style.css").read_bytes() + (ROOT / "src/site.js").read_bytes()).hexdigest()[:8]
THEMES = {"light": "png", "dark": "png-dark", "night": "png-night"}

# ------------------------------------------------------------------ screens
# id, title, caption, group, chapter
S = [
 ("m01-welcome", "Welcome", "Dating without a company in the middle.", "Start", 1),
 ("m02-verify", "Verify", "Tap your ID chip to your phone. Nobody, including us, sees your ID.", "Start", 1),
 ("gm-29-onb-faceid", "Face ID", "Your keys are made inside your phone's secure chip.", "Start", 1),
 ("gm-30-onb-capture", "Short film", "Fifteen seconds, captured in the app, never uploaded raw.", "Start", 1),
 ("gm-31-onb-lookingfor", "Looking for", "Intent and relationship style, said up front.", "Start", 1),
 ("gm-32-onb-safetynet", "Safety net", "Backup first, and you choose who sees your face.", "Start", 1),
 ("gm-33-onb-ready", "Ready", "Verified in about two minutes.", "Start", 1),
 ("w03-web-onboarding", "Web onboarding", "The web is a linked device of your verified phone.", "Start", 1),
 ("w11-web-verify", "Verify from the web", "Your phone reads the chip; the browser mirrors progress.", "Start", 1),
 ("gm-48-dutch-welcome", "In your language", "Every screen is translated, including right-to-left languages.", "Start", 1),

 ("m03-deck", "Today's deck", "A small deck a day, with a reason under every card.", "Deck", 2),
 ("w01-web-deck", "Deck on the web", "Same deck, more room. Why this card? is always visible.", "Deck", 2),
 ("gm-02-preferences", "Preferences", "Mutual filters: you only see people whose filters include you.", "Deck", 2),
 ("gw-02-preferences", "Preferences on the web", "Dealbreakers stay on your device.", "Deck", 2),
 ("gm-05-friends-deck", "Friends deck", "A separate deck for friendship. It never pauses dating.", "Deck", 2),
 ("gw-05-friends-deck", "Friends on the web", "No intent, no style. Just people who want to hang out.", "Deck", 2),
 ("gm-03-deck-end", "End of deck", "That's everyone for today. Go outside.", "Deck", 2),
 ("gw-03-deck-end", "End of deck, web", "No infinite scroll, ever.", "Deck", 2),
 ("gm-08-budget-empty", "Out of likes", "12 likes a day, 40 unlocks, one rose a week. Set by vote, never sold.", "Deck", 2),
 ("gw-08-budget-empty", "Out of likes, web", "Limits are protocol rules, not a paywall.", "Deck", 2),
 ("gm-45-travel", "Travel mode", "Browse a city before you go. Your card stays home unless you move it.", "Deck", 2),
 ("w14-web-travel", "Travel mode, web", "Areas are 36 km² hexagons, never exact points.", "Deck", 2),
 ("gm-39-lookaround", "Look around", "Visitors without ID see blurred previews only.", "Deck", 2),
 ("w08-web-lookaround", "Look around, web", "See who is nearby before you verify.", "Deck", 2),
 ("gm-04-waitlist", "Honest waitlist", "Discovery opens at 500 verified people, in balance.", "Deck", 2),
 ("gw-04-waitlist", "Waitlist, web", "Counted on your device. No server keeps this number.", "Deck", 2),

 ("m04-match", "It's a match", "Both of you liked each other. Nobody saw the likes before.", "Talk", 3),
 ("w09-web-match", "Match, web", "Say something real, or plan a video date.", "Talk", 3),
 ("m05-chat", "Chat", "End-to-end encrypted, device to device.", "Talk", 3),
 ("w02-web-chat", "Chat, web", "The anti-scam coach runs locally and only speaks up when it matters.", "Talk", 3),
 ("m06-call", "Video date", "Peer-to-peer video. Camera starts off.", "Talk", 3),
 ("w04-web-call", "Video date, web", "Blur your background, hang up any time.", "Talk", 3),
 ("gm-28-incoming-call", "Incoming call", "Shows like a normal phone call.", "Talk", 3),
 ("gw-28-incoming-call", "Incoming call, web", "Answer from the browser too.", "Talk", 3),
 ("gm-13-post-call", "How did that feel?", "Only you see your answer. It tunes your own deck.", "Talk", 3),
 ("gw-13-post-call", "After the call, web", "One tap, then on with your evening.", "Talk", 3),
 ("gm-07-focus-full", "Focus", "Seven conversations at a time, so each one gets attention.", "Talk", 3),
 ("gw-07-focus-full", "Focus, web", "Close one to see your new match.", "Talk", 3),
 ("gm-42-notifications", "Notifications", "Content-free push. Nobody sees who liked you first.", "Talk", 3),
 ("w13-web-notifications", "Notifications, web", "The bell, and the system alerts beside it.", "Talk", 3),
 ("gm-34-lockscreen", "Lock screen", "Names and text, if you want them.", "Talk", 3),
 ("gm-35-lockscreen-hidden", "Hidden lock screen", "Or just 'New message'.", "Talk", 3),

 ("gm-10-scam-why", "Scam warning", "Why you're seeing this, in plain words.", "Safety", 4),
 ("gw-10-scam-why", "Scam warning, web", "Checked on your device only.", "Safety", 4),
 ("gm-11-nudity-shield", "Nudity shield", "Explicit images arrive blurred. You decide.", "Safety", 4),
 ("gw-11-nudity-shield", "Nudity shield, web", "Block and report from the image itself.", "Safety", 4),
 ("gm-12-share-date", "Share my date", "Send the plan to a friend, with a check-in timer.", "Safety", 4),
 ("gw-12-share-date", "Share my date, web", "Love never sees the plan.", "Safety", 4),
 ("gm-14-post-date", "Did you meet?", "A private check-in after the date.", "Safety", 4),
 ("gw-14-post-date", "Check-in, web", "The best signal for your next deck.", "Safety", 4),
 ("gm-44-block", "Unmatch or block", "End it cleanly. They aren't told why.", "Safety", 4),
 ("w12-web-block", "Block, web", "Block, unmatch, or report with signed messages.", "Safety", 4),
 ("gm-09-report", "Report", "Pick the messages that show what happened.", "Safety", 4),
 ("gw-09-report", "Report, web", "Signatures prove messages weren't edited.", "Safety", 4),
 ("gm-15-blocked", "Blocked people", "They can't see you, and they aren't told.", "Safety", 4),
 ("gw-15-blocked", "Blocked people, web", "Unblock any time.", "Safety", 4),
 ("gm-16-labelers", "Moderation you choose", "Pick the groups you trust to label cards.", "Safety", 4),
 ("gw-16-labelers", "Labelers, web", "Every label has a reason, an expiry and an appeal.", "Safety", 4),
 ("gm-36-app-lock", "App lock", "Face ID before Love opens.", "Safety", 4),
 ("gm-37-disguised-icon", "Disguised icon", "Love can look like Notes on your home screen.", "Safety", 4),
 ("gm-38-panic-wipe", "Panic wipe", "Erase this phone's copy in one move.", "Safety", 4),

 ("gm-40-profile", "Profile", "Photos and films captured in the app.", "You", 5),
 ("w06-web-profile", "Profile, web", "Edit with a keyboard.", "You", 5),
 ("gm-06-card-preview", "Your card", "Exactly what a verified person nearby sees.", "You", 5),
 ("gm-06b-card-preview-discreet", "Discreet card", "Face shown only after a match.", "You", 5),
 ("gw-06-card-preview", "Card preview, web", "Normal and Discreet side by side.", "You", 5),
 ("gm-41-settings", "Settings", "Devices, privacy, backup. No dark patterns.", "You", 5),
 ("w07-web-settings", "Settings, web", "Everything in one place.", "You", 5),
 ("gm-17-link-device", "Link a device", "Scan a code; the new device gets its own key.", "You", 5),
 ("gw-17-link-device", "Link a device, web", "Remove it any time.", "You", 5),
 ("gm-18-backup", "Backup", "A passkey backup and a printed recovery card.", "You", 5),
 ("gw-18-backup", "Backup, web", "Set up at least two ways back in.", "You", 5),
 ("gm-19-recovery", "Recovery", "Lost your phone? Four ways back.", "You", 5),
 ("gw-19-recovery", "Recovery, web", "A fresh start is the last resort.", "You", 5),
 ("gm-20-export", "Export", "Your data, your copy, encrypted.", "You", 5),
 ("gw-20-export", "Export, web", "Readable JSON or raw CBOR.", "You", 5),
 ("gm-21-delete", "Delete", "Gone from every deck within days.", "You", 5),
 ("gw-21-delete", "Delete, web", "Type DELETE to confirm.", "You", 5),
 ("gm-43-graduation", "Graduation", "You found someone. Pause, or keep looking.", "You", 5),
 ("w10-web-graduation", "Graduation, web", "The only success metric we count.", "You", 5),
 ("gm-22-paused", "Paused", "Welcome back, no questions.", "You", 5),
 ("gw-22-paused", "Paused, web", "Chats stay while you're paused.", "You", 5),
 ("gm-23-partner-link", "Partner link", "Both partners co-sign, or it doesn't show.", "You", 5),
 ("gw-23-partner-link", "Partner link, web", "For open and polyamorous relationships.", "You", 5),

 ("m07-hood", "Under the hood", "Your phone, your home node, and peers. No company server.", "Network", 6),
 ("w05-web-hood", "Under the hood, web", "See every connection Love makes.", "Network", 6),
 ("gm-24-help-network", "Help the network", "Plugged in and on Wi-Fi, relay scrambled data for others.", "Network", 6),
 ("gw-24-help-network", "Help the network, web", "People like you are the network.", "Network", 6),
 ("gm-25-home-node", "Home node", "Pair a laptop, NAS or Raspberry Pi.", "Network", 6),
 ("gw-25-home-node", "Home node, desktop", "Keeps you reachable when your phone sleeps.", "Network", 6),
 ("gm-26-real-app", "Is this the real Love?", "Reproducible builds, signed by maintainers.", "Network", 6),
 ("gw-26-real-app", "Release check, web", "Only builds that pass are the real one.", "Network", 6),
 ("gm-27-offline", "Offline", "Messages wait and send when you're back.", "Network", 6),
 ("gm-51-testnet-identity", "Test identity", "Testnet makes up a person for you. The name can't be edited.", "Network", 6),
 ("gm-52-testnet-network", "Test networks", "Two phones on one Wi-Fi, no ID and no internet needed.", "Network", 6),
 ("gw-27-offline", "Offline, web", "Your home node still answers on your Wi-Fi.", "Network", 6),

 ("gm-49-gov-vote", "Vote on the limits", "One verified person, one vote. At most 5 % a period.", "Gov", 6),
 ("gw-49-gov-vote", "Vote on the limits, web", "The protocol writes the ballot. Approve every option you can live with.", "Gov", 6),
 ("gm-50-gov-results", "Vote results", "Under 60 % turnout, nothing changes.", "Gov", 6),
 ("gw-50-gov-results", "Vote results, web", "Checked on your phone. Recompute it on your home node.", "Gov", 6),

 ("gm-46-dark-deck", "Dark mode", "Every screen, light, dark and night.", "Access", 6),
 ("gm-47-large-text", "Large text", "Layouts hold at 200% text.", "Access", 6),
]
BY = {s[0]: s for s in S}
GROUPS = [("Start", "Getting started"), ("Deck", "Your deck"), ("Talk", "Matches and chats"),
          ("Safety", "Staying safe"), ("You", "You and your data"), ("Network", "Under the hood"), ("Gov", "Governance"), ("Access", "Access")]

def is_web(i): return not (i.startswith("m") or i.startswith("gm"))

def img(i, cls="", alt=None, lazy=True):
    t = BY[i][1] if i in BY else i
    return (f'<img src="img/light/{i}.jpg" data-shot="{i}" alt="{html.escape(alt or t)}" class="{cls}"'
            f'{" loading=lazy" if lazy else ""}>')

def ic(name, size=18):
    svg = (ICONS / f"{name}.svg").read_text()
    svg = re.sub(r"<!--.*?-->", "", svg, flags=re.S).strip()
    return re.sub(r'width="24"\s+height="24"', f'width="{size}" height="{size}"', svg)

def fig(i, cls=""):
    _, t, c, *_ = BY[i]
    return f'<figure class="{cls}" data-id="{i}">{img(i)}<figcaption><b>{t}</b><span>{c}</span></figcaption></figure>'

# ------------------------------------------------------------------ shared chrome
def head(title, desc):
    return f'''<!DOCTYPE html><html lang="en" data-theme="light"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title>
<meta name="description" content="{desc}"><link rel="canonical" href="https://{DOMAIN}/">
<link rel="icon" href="img/favicon-32.png" sizes="32x32" type="image/png"><link rel="icon" href="img/icon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="img/apple-touch-icon.png">
<link rel="stylesheet" href="style.css?v={VER}"><script>document.documentElement.dataset.theme=localStorage.getItem("love-theme")||(matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light")</script></head><body>'''

GLOBAL_NAV = [
    ("Love", [("index.html", "house", "Home"), ("index.html#pilot", "map-pin", "Start a pilot"), ("map.html", "map", "Where it's open")]),
    ("Read more", [("manual.html", "book-open", "User's Guide"), ("queer.html", "rb", "LGBTQ+ at Love"),
                   ("specs.html", "cpu", "Tech specs"), ("news.html", "newspaper", "News"),
                   ("index.html#paper", "file-text", "The paper")]),
]

def bar(page, nav=()):
    """Site menu: this page's sections first, then the site-wide links, then the theme switch."""
    def link(h, i, t, n=""):
        if i == "rb":
            return f'<a class="rb" href="{h}"><i class="ring" aria-hidden="true"></i>{t}<span>{n}</span></a>'
        return f'<a href="{h}">{ic(i, 15)}{t}<span>{n}</span></a>'
    groups = []
    if nav:
        groups.append(f'<div class="bar-label">On this page</div><nav aria-label="On this page">{"".join(link(*x) for x in nav)}</nav>')
    for label, items in GLOBAL_NAV:
        items = [x for x in items if x[0] != page]
        groups.append(f'<div class="bar-label">{label}</div><nav aria-label="{label}">{"".join(link(*x) for x in items)}</nav>')
    return f'''<aside class="bar" aria-label="Site menu"><div class="bar-head">{ic("heart", 16)}Love<button type="button" class="fold" aria-label="Hide the menu" aria-expanded="true">«</button></div>
<div class="bar-body">{"".join(groups)}
<div class="bar-label">Look</div><div class="themes" role="group" aria-label="Theme">
<button data-t="light">{ic("sun", 15)}Light</button><button data-t="dark">{ic("moon", 15)}Dark</button><button data-t="night">{ic("sparkles", 15)}Night</button></div>
<div class="meter"><a href="index.html#pilot">Your area · 312 of 500</a><i><b style="width:62%"></b></i></div></div></aside>'''

SCRIPT = f'''<div class="lb" role="dialog" aria-modal="true" aria-label="Screenshot"><button class="x" aria-label="Close">×</button><button class="nav prev" aria-label="Previous">‹</button><img alt=""><p></p><button class="nav next" aria-label="Next">›</button></div>
<script src="site.js?v={VER}"></script></body></html>'''

def win(id_, tab_icon, tab, menus, h2, lead, body):
    m = "".join(f"<span>{x}</span>" for x in menus)
    return (f'<section class="win" id="{id_}"><div class="tab">{ic(tab_icon, 15)}{tab}</div><div class="win-frame">'
            f'<div class="menubar">{m}</div><div class="win-body"><h2>{h2}</h2><p class="lead">{lead}</p>{body}</div></div></section>')

# ------------------------------------------------------------------ index.html
CARD_NOTES = [
 ("The card", "Photos and a short film, captured in the app. Only verified people appear; the shield means a real person, 18+."),
 ("Looking for", "Intent and relationship style up front, so nobody wastes an evening."),
 ("Why this card?", "Ranking runs on your device and always explains itself. No black box, no paid boosts."),
 ("Rose", "One a week. Likes are 12 a day. Limits are protocol rules, not a paywall."),
 ("Dating and Friends", "Two decks. Friendship never pauses your dating profile."),
 ("The only metric we count", "People who found someone, and how many left together."),
]
HOW = [
 ("scan-face", "Verify in about two minutes", "Hold your passport or ID card to your phone. A zero-knowledge proof says “real, unique adult” and nothing else. Your ID data never leaves the phone."),
 ("user", "Make a card", "Up to six photos and two 15-second films, recorded in the app. Say what you're looking for: a partner, friends, or both, and in which relationship style."),
 ("layers", "Get a small deck each morning", "A handful of verified people nearby, ranked on your phone with a plain reason under each. When it's done, it's done."),
 ("heart", "Like, and match when it's mutual", "Likes are sealed: nobody, not even the network, sees who liked whom until it's mutual. Then you both get the match."),
 ("video", "Talk, then video date", "End-to-end encrypted chat between your devices, and a video date before meeting. Cameras start off."),
 ("heart-handshake", "Meet, and leave together", "Share your date plan with a friend. When it works out, tap “We're together” and pause your profile. That's the goal."),
]
FAQ = [
 ("Is Love free as in “beer” or as in “speech”?", "Both. Free as in beer: it costs nothing, and there is nothing to buy: no subscriptions, no boosts, no paid likes. Free as in speech: the protocol is public domain and the code is open source, so anyone can read it, check it, change it or build their own compatible app. No one can lock you in or take it away. The volunteers who run it are supported by grants, donations and optional “it worked” tips."),
 ("Who can see my profile?", "Only verified adults near you. Visitors who haven't verified see a blurred preview at most, and in Discreet mode not even that. Your exact location is never shared. Why: a profile is personal. Keeping it to real, verified people nearby stops bots, scrapers and strangers far away from collecting faces and details, and makes everyone you see accountable."),
 ("Do you see my ID?", "No. Your phone reads the chip and proves, with zero-knowledge cryptography, that you're a real, unique adult. The ID data never leaves the phone, and the registry can't link your document to your profile. Why: a database of IDs linked to dating profiles would be a target for hackers, blackmailers and governments. The safest data is data nobody collects, so Love proves only what it needs: real, adult and one profile per person."),
 ("What if I lose my phone?", "Install Love on the new phone and pick how to restore: approve it from another linked device, sign in with your passkey backup, or scan your printed recovery card. It takes a minute or two, and your matches and chats come back. As a last resort you can verify again with your ID and start fresh."),
 ("Where is Love available?", "Area by area, wherever about 500 verified people want it. The <a href=\"map.html\">map</a> shows where Love dating pools are open and where they are forming, and you can help start one where you live."),
 ("Is my data sold or used for ads?", "Absolutely not. Now or never. There is no company holding your data, so there is nothing to sell, and no ads to show it to. Your profile, matches and messages live on your devices and are end-to-end encrypted. The licence and the design make it impossible to change later: there is no central database to monetise, even if someone wanted to."),
 ("Can I try Love without an ID?", "Yes, on the test network. Under the hood › Testnet, Love makes up a person for you with a name you can't change, so you can see how matching, chat and video dates work, or demo Love to friends, with no ID at all. Two phones on one Wi-Fi are enough. It's for trying and testing, not for dating: every card says TEST, and everything is wiped every 90 days. <a href=\"manual.html#ch6\">How it works</a>."),
 ("Can I use it on my computer?", "Yes. The web and desktop apps link to your verified phone with a QR code and work as one of your devices."),
 ("Who builds it?", "A community of volunteers. The spec is public domain and the code is open source, with reproducible, signed releases you can check."),
]
DATA = [
 ("smartphone", "Link more devices", "Scan a code to add a laptop or tablet. Each device gets its own key; remove any of them from another."),
 ("key-round", "Back up two ways", "An encrypted passkey backup and a printed recovery card, so losing your phone isn't losing your identity."),
 ("download", "Export everything", "Profile, photos, matches, chats and your ranking model, in one encrypted file made on your device."),
 ("trash-2", "Delete for real", "Your card disappears from every deck, chats are deleted on both sides, and your keys are wiped."),
 ("eye-off", "Discreet mode", "Show your face only after a match, with a wider area and age range on your card."),
 ("pause", "Pause, no questions", "When you find someone, your profile pauses. Come back whenever you like; your chats stay."),
]
CAROUSEL = [("Start", "Getting started"), ("Deck", "Your deck"), ("Talk", "Matches and chats"), ("Safety", "Staying safe"),
            ("You", "You and your data"), ("Network", "Under the hood"), ("Gov", "Governance"), ("lgbtq", "LGBTQ+ safety"), ("Access", "Access")]

def textcards(items, cols=3):
    return f'<div class="cards tc c{cols}">' + "".join(f'<div class="c"><h3>{ic(a)}{b}</h3><p>{c}</p></div>' for a, b, c in items) + "</div>"

def carousel():
    tabs = "".join(f'<button role="tab" data-g="{g}" aria-selected="{"true" if k == 0 else "false"}">{t}</button>' for k, (g, t) in enumerate(CAROUSEL))
    tracks = []
    for k, (g, _) in enumerate(CAROUSEL):
        ids = [i for i, *_r in S if (BY[i][3] == g) or (g == "lgbtq" and i in LGBTQ)]
        slides = "".join(
            f'<figure class="slide {"web" if is_web(i) else "ph"}" data-id="{i}"><figcaption><b>{BY[i][1]}</b> <span>{BY[i][2]}</span></figcaption>'
            f'<div class="tile">{img(i)}</div></figure>' for i in ids)
        tracks.append(f'<div class="track" data-g="{g}" role="tabpanel"{"" if k == 0 else " hidden"}>{slides}</div>')
    return (f'<section class="closer" id="screens"><div class="wrap"><h2>Take a closer look.</h2>'
            f'<p class="lead">{len(S)} screens, phone and web, in light, dark and night. Pick a chapter, swipe or use the arrows, and click any screen to see it large.</p>'
            f'<div class="ctabs" role="tablist">{tabs}</div></div>{"".join(tracks)}'
            f'<div class="wrap cctl"><div class="dots" aria-hidden="true"></div><div class="paddles"><button class="pp" aria-label="Previous screens">{ic("chevron-left", 22)}</button>'
            f'<button class="pn" aria-label="Next screens">{ic("chevron-right", 22)}</button></div></div></section>')

def index():
    out = [head("Love: dating without a company in the middle",
                "Love is a self-sovereign, peer-to-peer dating app. Verified real people, no ads, no paid boosts, no company server."),
           bar("index.html", [("#top", "arrow-up", "Top"), ("#about", "info", "In one minute"), ("#how", "list", "How it works"),
                ("#safety", "shield-check", "Safety"), ("#honest", "heart-handshake", "Honest by design"),
                ("#hood", "network", "No middle"), ("#new", "sparkles", "What's new"), ("#data", "key-round", "Your data"),
                ("#screens", "gallery-horizontal", "Closer look"), ("#faq", "circle-help", "Questions")])]
    out.append(f'''<header class="hero" id="top"><div class="wrap">
<a class="brand" href="#top"><img class="logo" src="img/logo.svg" alt="" style="height:36px;width:auto">Love</a>
<div class="pill"><b>PILOT</b>Opens area by area, wherever enough people want it. iPhone, Android, desktop and web.</div>
<h1>Dating without a company in the middle.</h1>
<p class="lead">Real, verified people near you. Your phone holds your identity, your matches and your messages. No ads, no paid boosts, no server that owns your love life. We hope you leave together.</p>
<div class="buttons"><a class="b primary" href="#pilot">{ic("map-pin", 17)}Start a pilot in your area</a><a class="b" href="#how">{ic("list", 17)}How it works</a><a class="b" href="specs.html">{ic("cpu", 17)}Tech specs</a></div>
<p class="fine">Free and open source. Run by a community of volunteers. Nobody, including us, sees your ID.</p>
<div class="hero-shot">{img("w01-web-deck", lazy=False)}</div></div></header>''')

    out.append(win("about", "info", "In one minute", ["About", "Why", "Go"],
        "A dating app that works for you, not for a company.",
        "Most dating apps make money when you keep swiping. Love is built the other way round: nobody profits from your time, so everything is designed to help you meet someone and leave.",
        '<div class="cols3">'
        f'<div><h3>{ic("heart")} What it is</h3><p>A dating and friendship app for verified adults, on your phone, computer and the web. You see a small daily deck of real people nearby, match when it\'s mutual, chat, video date and meet.</p></div>'
        f'<div><h3>{ic("sparkles")} What\'s different</h3><p>There is no company server. Your phone holds your identity and your data; homes and volunteers keep the network running, and they only ever handle sealed data they can\'t read.</p></div>'
        f'<div><h3>{ic("landmark")} Who runs it</h3><p>A community of volunteers, with a charter that bans engagement tricks. The protocol is public domain and the code is open source, so anyone can check it.</p></div></div>'))

    steps = "".join(f'<li><b class="n">{k+1}</b><div><b>{t}.</b> {d}</div></li>' for k, (_, t, d) in enumerate(HOW))
    notes = "".join(f'<li><div><b>{t}.</b> {d}</div></li>' for t, d in CARD_NOTES)
    out.append(win("how", "list", "How it works", ["Steps", "Card", "Go"],
        "From verifying to leaving together, in six steps.",
        "Love asks for less than other apps, and gives you more control at every step.",
        f'<ol class="notes steps">{steps}</ol><h3 style="margin:34px 0 8px">On every card</h3><ul class="notes plain">{notes}</ul>'))

    out.append(win("safety", "shield-check", "Safety", ["Safety", "Report", "Help"],
        "Safety that works without watching you.",
        "Every protection runs on your phone. Nothing reads your chats on a server, because there is no server. Only verified adults can publish a card, like or chat, so bots and fake profiles have a hard time getting in.",
        textcards([
        ("shield-alert", "Anti-scam coach", "Spots money stories and pressure in your chats, on your device, and explains in plain words why it looks like a scam."),
        ("eye-off", "Nudity shield", "Unexpected explicit images arrive blurred. Tap to see, or block and report."),
        ("map-pin", "Share my date", "A safety net for first dates: send where, when and with whom to a trusted friend. Miss your check-in and they get an alert. Love never sees the plan."),
        ("flag", "Signed reports", "Messages carry their sender's signature, so moderators know they weren't edited."),
        ("users", "Moderation you choose", "A labeler is a moderation team, such as a community group, a safety charity or volunteers, that flags fake or abusive cards. You pick which ones you trust. Every label has a reason, an expiry and an appeal."),
        ("lock", "App lock and panic wipe", "Face ID, a disguised icon, notifications without content, and a wipe you can trigger in one move.")])))

    nums = "".join(f'<div class="c"><div class="big">{n}</div><h3>{t}</h3><p>{d}</p></div>' for n, t, d in [
        ("12", "likes a day", "So each one means something. They can't be bought, only changed by a vote."),
        ("7", "conversations at once", "Close one to open the next. Attention is the point."),
        ("1", "rose a week", "The strongest signal you can send, and it's rare on purpose."),
        ("500", "people before an area opens", "In balance, so nobody joins an empty room."),])
    out.append(win("honest", "heart-handshake", "Honest by design", ["Limits", "Why", "Go"],
        "Built to be deleted, happily.",
        "Dating apps earn more when you stay single. Love has nothing to sell you, so the limits are there to help, the deck ends every day, and the only number we celebrate is people who leave together. The limits aren't ours to set: verified people vote on them, one person one vote, a few percent at a time.",
        f'<div class="cards" style="margin-top:0">{nums}</div>'))

    term = '''<div class="term"><div class="term-h"><i></i><i></i><i></i>&nbsp; home node · raspberry pi</div><pre><span class="p">$</span> love-node status
<span class="d">identity</span>   luca · verified 18+ · 3 devices
<span class="d">reachable</span>  <span class="ok">yes</span> · UPnP port 4242 · relayed fallback ready
<span class="d">mailbox</span>    3 sealed messages held while phone slept
<span class="d">anchors</span>    4 in this area · 2 witnesses agree
<span class="d">server</span>     <span class="ok">none</span>, there isn't one</pre></div>'''
    out.append(win("hood", "network", "Under the hood", ["Network", "Nodes", "Go"],
        "No company in the middle. Just phones, homes and neighbours.",
        "Your phone holds your keys. An optional home node, a laptop, NAS or Raspberry Pi, keeps you reachable when your phone sleeps. Nearby volunteers relay scrambled data they can't read.",
        f'<div class="split"><div><p>When your phone is asleep, messages wait in sealed mailboxes on a few nodes nearby. Phones connect directly when they can and through a relay when they can\'t, and you never configure a port.</p>'
        f'<p style="margin-top:12px">Releases are built reproducibly and signed by several maintainers, so the app can check that it\'s the real one.</p><p style="margin-top:12px">Developers and testers can run all of it on a separate <b>test network</b>, with made-up people instead of ID checks: two phones on one Wi-Fi are a whole network.</p>'
        f'<div class="buttons" style="margin-top:20px"><a class="b" href="specs.html">{ic("cpu", 17)}Full tech specs</a></div></div>{term}</div>'))

    eli = "".join(f'<div class="c"><h3>{ic(a)}{b}</h3><p>{c}</p></div>' for a, b, c in INNOV_ELI5)
    out.append(win("new", "sparkles", "What's new", ["Explain", "Like I'm five", "Go"],
        "Old, trusted parts. A combination nobody has built.",
        "Every building block in Love is already used somewhere else, by governments, browsers, messengers or researchers. Putting them together for dating, with no company in the middle, is the new part. Here it is, explained simply.",
        f'<div class="cards" style="margin-top:0">{eli}</div>'
        f'<div class="buttons" style="margin-top:26px"><a class="b primary" href="manual.html#ch8">{ic("library", 17)}Read the in-depth chapter, with sources</a></div>'))

    out.append(win("paper", "file-text", "The paper", ["Preprint", "PDF", "Go"],
        "The whole design, written up for researchers.",
        "Love is described in a preprint: the problem it solves, how it is built, what it borrows from earlier work, and what it does not yet do. It is written for people who study distributed systems and privacy, and anyone curious can read it.",
        f'<div style="max-width:760px"><p><b>Love: A Sovereign, Sybil-Resistant Peer-to-Peer Protocol for Online Dating.</b> The Love Protocol contributors, December 2026.</p>'
        f'<p style="margin-top:12px">In short: dating apps hold very personal data and earn more the longer you stay single. Love removes the company in the middle. Your account lives on your phone, a passport or ID-card check proves you are one real adult without revealing which profile is yours, photos open only within a small daily allowance, and likes and chats are sealed end to end. The paper also compares Love with earlier work, including an earlier academic design for a decentralized dating app, and reports the first lab measurements.</p>'
        f'<p class="soft" style="margin-top:12px">A preprint is shared before peer review. The parts not yet built or measured are listed in it as limitations.</p>'
        f'<div class="buttons" style="margin-top:20px"><a class="b primary" href="{PAPER_PDF}">{ic("file-text", 17)}Read the preprint (PDF)</a><a class="b" href="{PAPER_SRC}">{ic("code", 17)}LaTeX source</a></div></div>'))

    out.append(win("data", "key-round", "Your data", ["Identity", "Backup", "Go"],
        "Your identity lives on your devices, not in our database.",
        "There is no account on a server to hack, sell or subpoena. You hold the keys, and every way back in is one you set up yourself.",
        textcards(DATA)))

    out.append(carousel())

    reqs = "".join(f'<div class="c"><div class="big">{n}</div><h3>{t}</h3><p>{d}</p></div>' for n, t, d in PILOT_REQS)
    steps = "".join(f'<li><b class="n">{k+1}</b><div>{t}</div></li>' for k, t in enumerate(PILOT_STEPS))
    out.append(win("pilot", "map-pin", "Start a pilot", ["Pilot", "Area", "Help"],
        "Start a pilot in your area.",
        "Love doesn't launch countries. It opens one area at a time, when enough people there want it. The rules are loose on purpose, and every phone checks them by itself: no server decides.",
        f'<div class="cards" style="margin-top:0;grid-template-columns:repeat(auto-fit,minmax(220px,1fr))">{reqs}</div><h3 style="margin:34px 0 4px">How an area opens</h3><ul class="notes">{steps}</ul>'
        f'<p class="soft" style="margin-top:20px">Any town or region can be next. See the <a href="map.html">map</a> for areas that are open or forming.</p>'
        f'<div class="buttons" style="margin-top:20px"><a class="b primary" href="manual.html">{ic("book-open", 17)}Read the User’s Guide</a><a class="b" href="#hood">{ic("server", 17)}Run a home node</a></div>'))

    faq = "".join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in FAQ)
    out.append(win("faq", "circle-help", "Questions", ["FAQ", "Help"],
        "Questions people ask.",
        "Short answers. The User's Guide and the tech specs have the long ones. Still wondering? Write to <a href=\"mailto:info@selfsovereigndating.com\">info@selfsovereigndating.com</a>.",
        f'<div class="faq">{faq}</div>'))

    out.append(FOOTER)
    (ROOT / "index.html").write_text("\n".join(out))

PAPER_PDF = "https://github.com/selfsovereigndating-project/love/blob/main/paper/love.pdf"
PAPER_SRC = "https://github.com/selfsovereigndating-project/love/blob/main/paper/love.tex"

FOOTER = f'''<footer><div class="wrap"><div><b>Love</b> · {DOMAIN}<br>A self-sovereign, peer-to-peer dating protocol and app.</div>
<div><a href="index.html#pilot">Start a pilot</a> · <a href="manual.html">User’s Guide</a> · <a href="specs.html">Tech specs</a> · <a href="news.html">News</a> · <a href="{PAPER_PDF}">Preprint</a> · <a href="map.html">Map</a> · <a href="queer.html">LGBTQ+ at Love</a><br><a href="mailto:info@selfsovereigndating.com">info@selfsovereigndating.com</a><br>Mockups shown are design previews; details may change before release.<br>Icons: Lucide (ISC).</div></div></footer>{SCRIPT}'''


# screens in the User's Guide LGBTQ+ chapter, plus their web counterparts
LGBTQ = {"gm-02-preferences", "gw-02-preferences", "gm-23-partner-link", "gw-23-partner-link", "gm-33-onb-ready",
         "gm-45-travel", "w14-web-travel", "gm-06b-card-preview-discreet", "gw-06-card-preview", "gm-37-disguised-icon",
         "gm-38-panic-wipe", "gm-16-labelers", "gw-16-labelers", "gm-35-lockscreen-hidden"}

PILOT_REQS = [
 ("≈ 500", "verified people nearby", "Within about 25 km of each other. Verified means a real adult with a chipped ID, nothing more."),
 ("≤ 2 : 1", "rough balance", "No group of people looking for the same thing outnumbers the people they're looking for by more than about two to one."),
 ("Everyone", "counts", "Partner and friends modes, every gender and orientation, every age. Smaller communities count toward the same total."),
 ("A few", "volunteer nodes", "Some people leave a laptop, NAS or Raspberry Pi on to keep the area reachable. Helpful, not required."),
]
PILOT_STEPS = [
 "<b>Verify and set up your card.</b> You can do it today, even if your area isn't open. Your card waits, unseen.",
 "<b>Watch the count.</b> Your phone counts verified cards nearby and shows how close the area is: <i>312 of 500</i>.",
 "<b>Invite people you'd trust on a first date.</b> Friends, clubs, choirs, your local LGBTQ+ group. Invite links carry no rewards, so nobody games who joins.",
 "<b>It opens by itself.</b> When the area meets the rules, every phone there sees the first deck the same morning.",
]

def gap(px): return f'<div style="height:{px}px"></div>'

# ------------------------------------------------------------------ what's new: the combination
# ELI5 cards on index.html (#new) and Chapter 8 of the User's Guide (in depth, with references).
INNOV_ELI5 = [
 ("fingerprint", "Prove you're a grown-up without showing your ID",
  "Your passport has a tiny chip that the government signed. Your phone does a clever bit of maths that says “this chip is real and its owner is over 18”, and shows nothing else. It's like proving you know a password without saying it."),
 ("drama", "Verified, but nobody can trace which profile is yours",
  "You put an anonymous ticket in a big jar with everyone else's. Your profile only proves “my ticket is somewhere in the jar”. Even the country that made your passport can't tell which profile is yours."),
 ("ticket", "Photos cost a ticket, and you get a few a day",
  "Every real person gets a small number of tickets each day to open other people's photos. Use too many and the maths gives you away. So a robot can't copy everyone's pictures, and you never pay with money."),
 ("hexagon", "Nobody can find your front door",
  "The map is cut into big hexagons, about 6 km across. People see “less than 10 km”, never your exact spot. Measuring from three places, which is how stalkers find people on other apps, doesn't work."),
 ("house-wifi", "Your phone holds the keys, your home keeps the lights on",
  "Your phone sleeps a lot, so an old laptop at home, or a friendly neighbour's computer, holds your sealed mail until you wake up. They hold locked boxes they can't open."),
 ("message-square-lock", "Chats only the two of you can read, on all your devices",
  "Messages are locked with keys that only your devices and your match's devices have. It uses MLS, the same internet standard big messaging apps are moving to. Calls go straight from phone to phone."),
 ("sliders-horizontal", "The algorithm lives on your phone, and wants you to leave",
  "Who you see is worked out on your own phone, and it tells you why. Nobody earns money when you stay single, so the goal is simple: meet someone good, then delete the app together."),
 ("landmark", "No company, but someone you can hold to account",
  "A small non-profit foundation signs releases and has rules it can't break: no ads, no selling data, no paid boosts. Anyone can rebuild the app and check it's the real one."),
]

REFS = {
 "icao9303": 'International Civil Aviation Organization (2021). <i>Doc 9303: Machine Readable Travel Documents</i>, 8th ed. <a href="https://www.icao.int/publications/doc-series/doc-9303">icao.int</a>',
 "eu2019": 'European Parliament and Council (2019). <i>Regulation (EU) 2019/1157 on strengthening the security of identity cards</i>. <a href="https://eur-lex.europa.eu/eli/reg/2019/1157/oj">eur-lex.europa.eu</a>',
 "bsi03110": 'Bundesamt für Sicherheit in der Informationstechnik. <i>TR-03110: Advanced Security Mechanisms for Machine Readable Travel Documents and eIDAS Token</i>. <a href="https://www.bsi.bund.de/EN/Themen/Unternehmen-und-Organisationen/Standards-und-Zertifizierung/Technische-Richtlinien/TR-nach-Thema-sortiert/tr03110/tr-03110.html">bsi.bund.de</a>',
 "gmr89": 'Goldwasser, S., Micali, S. &amp; Rackoff, C. (1989). The knowledge complexity of interactive proof systems. <i>SIAM Journal on Computing</i>, 18(1), 186–208. <a href="https://doi.org/10.1137/0218012">doi:10.1137/0218012</a>',
 "groth16": 'Groth, J. (2016). On the size of pairing-based non-interactive arguments. <i>EUROCRYPT 2016</i>, LNCS 9666. <a href="https://eprint.iacr.org/2016/260">eprint.iacr.org/2016/260</a>',
 "zkpassport": 'zkPassport and Self Protocol: open-source zero-knowledge proofs over ICAO passport chips. <a href="https://zkpassport.id">zkpassport.id</a>, <a href="https://self.xyz">self.xyz</a>',
 "douceur": 'Douceur, J. R. (2002). The Sybil attack. <i>Peer-to-Peer Systems (IPTPS 2002)</i>, LNCS 2429, 251–260. <a href="https://doi.org/10.1007/3-540-45748-8_24">doi:10.1007/3-540-45748-8_24</a>',
 "pop": 'Borge, M., Kokoris-Kogias, E., Jovanovic, P., Gasser, L., Gailly, N. &amp; Ford, B. (2017). Proof-of-personhood: redemocratizing permissionless cryptocurrencies. <i>IEEE EuroS&amp;P Workshops</i>, 23–26. <a href="https://doi.org/10.1109/EuroSPW.2017.46">doi:10.1109/EuroSPW.2017.46</a>',
 "chaum85": 'Chaum, D. (1985). Security without identification: transaction systems to make big brother obsolete. <i>Communications of the ACM</i>, 28(10), 1030–1044. <a href="https://doi.org/10.1145/4372.4373">doi:10.1145/4372.4373</a>',
 "cl01": 'Camenisch, J. &amp; Lysyanskaya, A. (2001). An efficient system for non-transferable anonymous credentials with optional anonymity revocation. <i>EUROCRYPT 2001</i>, LNCS 2045. <a href="https://eprint.iacr.org/2001/019">eprint.iacr.org/2001/019</a>',
 "semaphore": 'Privacy &amp; Scaling Explorations (Ethereum Foundation). <i>Semaphore: anonymous group membership with zero-knowledge proofs</i>. <a href="https://semaphore.pse.dev">semaphore.pse.dev</a>',
 "shamir": 'Shamir, A. (1979). How to share a secret. <i>Communications of the ACM</i>, 22(11), 612–613. <a href="https://doi.org/10.1145/359168.359176">doi:10.1145/359168.359176</a>',
 "rln": 'Rate-Limiting Nullifier (RLN) documentation and specification. <a href="https://rate-limiting-nullifier.github.io/rln-docs/">rate-limiting-nullifier.github.io</a>',
 "wakurln": 'Taheri-Boshrooyeh, S., Thorén, O., Whitehat, B., Koh, W. J., Kilic, O. &amp; Gurkan, K. (2022). WAKU-RLN-RELAY: privacy-preserving peer-to-peer economic spam protection. <i>IEEE ICDCS Workshops</i>. <a href="https://arxiv.org/abs/2207.00117">arXiv:2207.00117</a>',
 "hoang": 'Hoang, N. P., Asano, Y. &amp; Yoshikawa, M. (2016). Your neighbors are my spies: location and other privacy concerns in GLBT-focused location-based dating applications. <a href="https://arxiv.org/abs/1604.08235">arXiv:1604.08235</a>',
 "h3": 'H3: a hexagonal hierarchical geospatial indexing system (originally Uber Technologies). <a href="https://h3geo.org">h3geo.org</a>',
 "skype": 'Baset, S. A. &amp; Schulzrinne, H. (2006). An analysis of the Skype peer-to-peer Internet telephony protocol. <i>IEEE INFOCOM 2006</i>. <a href="https://arxiv.org/abs/cs/0412017">arXiv:cs/0412017</a>',
 "quic": 'Iyengar, J. &amp; Thomson, M. (eds.) (2021). <i>RFC 9000: QUIC, a UDP-based multiplexed and secure transport</i>. IETF. <a href="https://www.rfc-editor.org/rfc/rfc9000">rfc-editor.org/rfc/rfc9000</a>',
 "ice": 'Keränen, A., Holmberg, C. &amp; Rosenberg, J. (2018). <i>RFC 8445: Interactive Connectivity Establishment (ICE)</i>. IETF. <a href="https://www.rfc-editor.org/rfc/rfc8445">rfc-editor.org/rfc/rfc8445</a>',
 "libp2p": 'libp2p: a modular peer-to-peer networking stack, incl. Circuit Relay v2 and DCUtR hole punching. <a href="https://libp2p.io">libp2p.io</a>; specifications: <a href="https://github.com/libp2p/specs/blob/master/relay/circuit-v2.md">Circuit Relay v2</a>, <a href="https://github.com/libp2p/specs/blob/master/relay/DCUtR.md">DCUtR</a>',
 "holepunch": 'Seemann, M., Inden, M. &amp; Vyzovitis, D. (2022). Decentralized hole punching. <i>IEEE ICDCS Workshops</i>. <a href="https://doi.org/10.1109/ICDCSW56584.2022.00027">doi:10.1109/ICDCSW56584.2022.00027</a>',
 "iroh": 'n0 computer. <i>iroh: peer-to-peer QUIC connections that dial keys, not IPs</i>. <a href="https://iroh.computer">iroh.computer</a>',
 "unifiedpush": 'UnifiedPush: an open, decentralized push notification standard for Android and Linux. <a href="https://unifiedpush.org">unifiedpush.org</a>',
 "keri": 'Smith, S. M. (2019). Key Event Receipt Infrastructure (KERI). <a href="https://arxiv.org/abs/1907.02143">arXiv:1907.02143</a>; Trust over IP Foundation, <i>KERI specification</i>. <a href="https://trustoverip.github.io/kswg-keri-specification/">trustoverip.github.io</a>',
 "mls": 'Barnes, R., Beurdouche, B., Robert, R., Millican, J., Omara, E. &amp; Cohn-Gordon, K. (2023). <i>RFC 9420: The Messaging Layer Security (MLS) Protocol</i>. IETF. <a href="https://www.rfc-editor.org/rfc/rfc9420">rfc-editor.org/rfc/rfc9420</a>',
 "mlsarch": 'Beurdouche, B., Rescorla, E., Omara, E., Inguva, S. &amp; Duric, A. (2025). <i>RFC 9750: The Messaging Layer Security (MLS) Architecture</i>. IETF. <a href="https://www.rfc-editor.org/rfc/rfc9750">rfc-editor.org/rfc/rfc9750</a>',
 "mlkem": 'National Institute of Standards and Technology (2024). <i>FIPS 203: Module-Lattice-Based Key-Encapsulation Mechanism Standard</i>. <a href="https://doi.org/10.6028/NIST.FIPS.203">doi:10.6028/NIST.FIPS.203</a>',
 "webrtc": 'Alvestrand, H. (2021). <i>RFC 8825: Overview: Real-Time Protocols for Browser-Based Applications</i> (WebRTC). IETF. <a href="https://www.rfc-editor.org/rfc/rfc8825">rfc-editor.org/rfc/rfc8825</a>',
 "cbor": 'IETF. <i>RFC 8949: CBOR</i>; <i>RFC 9052: COSE</i>; <i>RFC 8610: CDDL</i>. <a href="https://www.rfc-editor.org/rfc/rfc8949">RFC 8949</a>, <a href="https://www.rfc-editor.org/rfc/rfc9052">RFC 9052</a>, <a href="https://www.rfc-editor.org/rfc/rfc8610">RFC 8610</a>',
 "joel17": 'Joel, S., Eastwick, P. W. &amp; Finkel, E. J. (2017). Is romantic desire predictable? Machine learning applied to initial romantic attraction. <i>Psychological Science</i>, 28(10), 1478–1489. <a href="https://doi.org/10.1177/0956797617714580">doi:10.1177/0956797617714580</a>',
 "joel20": 'Joel, S., Eastwick, P. W., Allison, C. J., et al. (2020). Machine learning uncovers the most robust self-report predictors of relationship quality across 43 longitudinal couples studies. <i>PNAS</i>, 117(32), 19061–19071. <a href="https://doi.org/10.1073/pnas.1917036117">doi:10.1073/pnas.1917036117</a>',
 "finkel12": 'Finkel, E. J., Eastwick, P. W., Karney, B. R., Reis, H. T. &amp; Sprecher, S. (2012). Online dating: a critical analysis from the perspective of psychological science. <i>Psychological Science in the Public Interest</i>, 13(1), 3–66. <a href="https://doi.org/10.1177/1529100612436522">doi:10.1177/1529100612436522</a>',
 "atproto": 'Kleppmann, M., et al. (2024). Bluesky and the AT Protocol: usable decentralized social media. <a href="https://arxiv.org/abs/2402.03239">arXiv:2402.03239</a>; labelers: <a href="https://atproto.com">atproto.com</a>',
 "repro": 'Lamb, C. &amp; Zacchiroli, S. (2022). Reproducible builds: increasing the integrity of software supply chains. <i>IEEE Software</i>, 39(2). <a href="https://arxiv.org/abs/2104.06020">arXiv:2104.06020</a>; <a href="https://reproducible-builds.org">reproducible-builds.org</a>',
 "cc0": 'Creative Commons. <i>CC0 1.0 Universal Public Domain Dedication</i>. <a href="https://creativecommons.org/publicdomain/zero/1.0/">creativecommons.org</a>; Open Source Initiative, <i>Zero-Clause BSD</i>. <a href="https://opensource.org/license/0bsd">opensource.org</a>',
 "apple": 'Apple Inc. <i>App Review Guidelines</i>, §1.2 (user-generated content) and §4.3 (spam, saturated categories). <a href="https://developer.apple.com/app-store/review/guidelines/">developer.apple.com</a>',
}

# Chapter 8 pages: (title, body with [[ref]] markers, "why it's safe" line)
INNOV_BOOK = [
 ("A real adult, proved from your ID chip",
  "<p><b>The problem.</b> A dating network without a company needs another way to keep out bots and fake accounts, the <i>Sybil attack</i> [[douceur]]. Asking for a selfie or an ID scan means someone stores it. Love wants a guarantee that every card belongs to a real, unique adult, without anyone seeing who.</p>"
  "<p><b>How it works.</b> Every modern passport, and many national identity cards, carries a contactless chip whose data the issuing state has signed [[icao9303]] [[eu2019]] [[bsi03110]]. Your phone reads the chip over NFC and checks the signature against the state's public certificate. Then it builds a <i>zero-knowledge proof</i> [[gmr89]], a short piece of maths that convinces anyone that “this signed chip exists, its holder is over 18, and here is a one-way fingerprint of the document”, while revealing nothing else. Love uses succinct proof systems of the Groth16 / PLONK family [[groth16]], following open projects that already do this with passports [[zkpassport]].</p>"
  "<p><b>What nobody learns.</b> Your name, number, nationality, photo and exact birthday never leave the phone. The only output is a yes, plus a document fingerprint that stops the same passport from registering twice. This is a form of <i>proof of personhood</i> [[pop]] without a verification company.</p>",
  "Proven parts: ICAO chip signatures (two decades, billions of documents) and audited proof systems. Young part: passport ZK circuits, in production only since about 2024. Love uses the most audited open library and gets its circuits audited again."),
 ("Verified, but unlinkable",
  "<p><b>The problem.</b> A naive design would store “document fingerprint → profile”. Then the state that issued the passport, which knows every fingerprint, could work out who is behind any profile. For a gay man in a hostile country, that is dangerous.</p>"
  "<p><b>How it works.</b> Love splits verification in two, an idea that goes back to David Chaum's call for <i>security without identification</i> [[chaum85]] and to anonymous credentials [[cl01]].</p>"
  "<p>Step one: the passport proof registers a <i>commitment</i>, a sealed random secret, in a public registry. The registry stores only “this document fingerprint has registered one commitment”.</p>"
  "<p>Step two: your profile proves, again in zero knowledge, “I know the secret behind <i>one of</i> the commitments in the registry”, and shows a separate per-profile fingerprint (a <i>nullifier</i>) that prevents a second profile. This is exactly the group-membership construction of Semaphore [[semaphore]], used in production since 2019.</p>"
  "<p><b>The result.</b> The state can learn that one of its citizens registered, never which profile is theirs. The registry cannot link the two either. The honest cost: a ban follows a person for at least 90 days instead of forever.</p>",
  "Built only from Semaphore-style membership proofs and nullifiers, not from new cryptography. The way the two steps are wired together is Love-specific and will be independently audited before launch."),
 ("Locked photos, anonymous tickets",
  "<p><b>The problem.</b> An open directory of dating profiles invites scraping: download every photo of every woman within 10 km. Rate limits normally need a server that knows who you are.</p>"
  "<p><b>How it works.</b> Love uses the <i>Rate-Limiting Nullifier</i> (RLN) [[rln]]. Each verified person can create a limited number of anonymous tickets per day (40 profile unlocks, 12 likes). A ticket proves “a registered human sent this, within their budget” without saying which human. Inside each ticket is one point on a secret line, using Shamir's secret sharing [[shamir]]: one point reveals nothing, but two points over budget in the same period reveal the line, and so the spender's key. Abuse unmasks itself; honest use stays anonymous. RLN is used for peer-to-peer spam protection in Waku [[wakurln]].</p>"
  "<p><b>Where you are.</b> Researchers showed that location-based dating apps leak positions by <i>trilateration</i>: ask the distance from three fake places and intersect the circles [[hoang]]. Love never handles exact points. The map is cut into hexagons of about 36 km² [[h3]], and distances are shown in buckets. Trilateration has nothing to work with.</p>",
  "Proven parts: Shamir sharing (1979), hexagonal indexing (H3, widely used). Young part: RLN, in production in Waku but not yet on millions of phones. Fallback if proving is too slow on old phones: budgets checked by anchors, which see tickets but never identities."),
 ("Keys on your phone, availability at home",
  "<p><b>The problem.</b> Skype's original peer-to-peer design was brilliant on desktops [[skype]], but phones sleep, sit behind carrier NAT and can't accept connections. Skype eventually moved its supernodes into data centres. Most peer-to-peer social apps fail here.</p>"
  "<p><b>How it works.</b> Love separates <i>who you are</i> from <i>when you're reachable</i>. Your identity is a set of keys on your devices, with pre-rotated next keys so a stolen key can be replaced, an idea from KERI [[keri]]. Being reachable is delegated: to your own optional home node (laptop, NAS, Raspberry Pi), or to <i>anchors</i>, volunteer nodes that store and relay only encrypted data they cannot read.</p>"
  "<p>To connect, every pair of devices climbs a ladder: same Wi-Fi, then direct IPv6, then hole punching, then a relay. The same idea is behind ICE in every video call [[ice]], here over QUIC [[quic]] with libp2p's relay and DCUtR hole punching [[libp2p]] [[holepunch]]; iroh [[iroh]] is the alternative under evaluation. To wake a sleeping phone, a stateless gateway sends a push with no content at all; Android can use UnifiedPush [[unifiedpush]].</p>",
  "Proven parts: QUIC, ICE-style traversal and libp2p run in production at very large scale. Custom part: how anchors get promoted and swapped. The plan's fallback is plainer than KERI if pre-rotation proves too complex: a signed chain of device certificates."),
 ("Private conversations, on every device",
  "<p><b>How it works.</b> Every chat is an encrypted group, even with two people, because each person may have several devices. Love uses <i>Messaging Layer Security</i> (MLS), the IETF standard for end-to-end encrypted group messaging [[mls]] [[mlsarch]]. MLS gives forward secrecy (old messages stay safe if a key leaks later), healing after compromise, and efficient adding and removing of devices.</p>"
  "<p><b>Reports that can be trusted.</b> Every MLS message is signed by its sender's device. When you report someone, you choose the messages; a moderator can check that they were really sent and not edited, without Love ever reading chats on a server.</p>"
  "<p><b>Future-proofing.</b> A post-quantum hybrid, combining classic elliptic curves with NIST's ML-KEM [[mlkem]], protects today's messages against tomorrow's quantum computers. Love ships the classic, widely deployed MLS ciphersuite first and adds the hybrid once it is standardised and tested.</p>"
  "<p><b>Video dates.</b> Calls use WebRTC [[webrtc]], the same technology as browser video calls, straight between phones or relayed by an anchor when they can't connect. Everything on the wire is described in CBOR, COSE and CDDL [[cbor]], so other people can build compatible apps.</p>",
  "Proven parts: MLS (RFC since 2023, being deployed by large messengers), WebRTC (every major browser). Young part: post-quantum MLS suites, which is why they come second."),
 ("An algorithm that wants you to leave",
  "<p><b>What science says.</b> Studies using machine learning found that whether two specific people will click cannot be predicted from their profiles beforehand [[joel17]]; across 43 studies of couples, what predicts a good relationship is mostly how partners experience it together, not traits on a form [[joel20]]. A major review of online dating reached a similar conclusion about “matching algorithms” [[finkel12]].</p>"
  "<p><b>What Love does instead.</b> No “97 % match”. Ranking runs on your own phone, in the open, and explains every card. It favours what does help: clear intent, real dealbreakers, short films that show voice and warmth, and a quick video date. It learns only from your own private feedback after calls and dates.</p>"
  "<p><b>Moderation you choose.</b> Instead of one Trust &amp; Safety team, you subscribe to labelers you trust, an approach pioneered by Bluesky's AT Protocol [[atproto]].</p>"
  "<p><b>The incentive.</b> Because no company earns from your attention, the north star can be relationships both people confirm, and the happy exits that follow. Limits (12 likes a day, 7 open chats) are protocol rules, not a paywall.</p>",
  "Nothing new to break here: on-device ranking is ordinary software. The innovation is the incentive, written into the foundation's bylaws."),
 ("No company, but accountable",
  "<p><b>The problem.</b> Public domain does not mean nobody is responsible. Someone must sign releases, run push gateways, talk to app stores and warn about malicious copies.</p>"
  "<p><b>How it works.</b> A small non-profit foundation has no owners and cannot pay out profits. Its bylaws carry the anti-engagement charter. The specification is CC0 and the code 0BSD [[cc0]], so anyone may fork it, and nobody can lock it up.</p>"
  "<p><b>Is this the real Love?</b> Releases are <i>reproducible</i>: anyone can rebuild the app from the source code and get exactly the same file [[repro]]. Several maintainers must sign each release, and the app checks itself against those signatures.</p>"
  "<p><b>App stores.</b> Apple lists dating among saturated categories and requires filtering, reporting and blocking for user content [[apple]]. Love brings all of that, and also ships outside the stores: F-Droid, direct download, alternative app marketplaces where the law allows them, and the web.</p>",
  "Proven parts: the non-profit foundation is a decades-old legal form; reproducible builds are standard in Debian, Tor and Signal. Risk: funding a volunteer project for the long run, which is why grants are tied to milestones."),
]

INNOV_MATURITY = [
 ("MLS (classic suites), QUIC, WebRTC, CBOR/COSE", "Standardised, in production at scale", "Use as is"),
 ("ICAO chip signatures", "Two decades, billions of documents", "Use as is"),
 ("libp2p relays and hole punching", "In production at large scale", "Use as is; iroh as alternative"),
 ("Semaphore membership proofs", "In production since 2019, audited", "Use as is"),
 ("ZK proofs over passports", "Young, about 2024 onward", "Most audited library, fresh audit"),
 ("Two-step unlinkable binding", "Love-specific wiring of proven parts", "Independent audit before launch"),
 ("RLN tickets", "In production in Waku, not yet mass-mobile", "Fallback: anchor-checked budgets"),
 ("KERI pre-rotation", "Niche deployments", "Fallback: signed device chain"),
 ("Post-quantum MLS", "Drafts", "Ships after classic MLS"),
 ("Anchor promotion", "Custom protocol", "Simulation and staged rollout"),
]

# ------------------------------------------------------------------ manual.html
COLORS = ["#e11d48", "#ea580c", "#ca8a04", "#16a34a", "#2563eb", "#7c3aed", "#732982", "#0d9488"]
CHAPTERS = [
 (1, "First steps", "Install, verify, and set up your safety net.", [
   ("Welcome to Love", "<p>Love is a dating app with no company in the middle. Your phone holds your identity; your matches and messages go device to device. There are no ads and nothing to buy.</p><p>Love opens one area at a time, wherever enough people want it: about 500 verified people within 25 km, roughly in balance. If your area isn't open yet, you'll see an honest count, and you can help start a pilot by inviting people.</p>",
    ["m01-welcome", "gm-04-waitlist"], "If you're curious first, choose <b>Look around</b>. You'll see blurred previews of who's nearby, without making an account."),
   ("Verifying, in about two minutes", "<p>Hold your passport or ID card to the back of your phone. Love reads the chip, proves you're a real person over 18, and throws the ID data away. Nobody, including us, sees it.</p><p>Then you lock Love with Face ID, record a short film, say what you're looking for, and set up a backup.</p>",
    ["m02-verify", "gm-29-onb-faceid", "gm-30-onb-capture"], None),
   ("Your safety net and the web", "<p>Before you start, Love asks how you'd get back in if you lost your phone, and who may see your face. You can change both later.</p><p>To use Love in a browser, open it on your computer and scan the QR code with your phone. The browser becomes a linked device.</p>",
    ["gm-32-onb-safetynet", "w03-web-onboarding"], None)]),
 (2, "Your deck", "Daily cards, preferences, friends and travel.", [
   ("Today's deck", "<p>Each morning you get a small deck. Swipe right or tap the heart to like, left to pass, and send a rose when someone really stands out.</p><p>Every card says <b>Why this card?</b>: the reasons it was picked, worked out on your phone.</p>",
    ["m03-deck", "w01-web-deck"], "You have 12 likes a day, 40 profile unlocks, and 1 rose a week. They reset by themselves and can't be bought."),
   ("Preferences and friends", "<p>Preferences are mutual: you only see people whose preferences include you too. Dealbreakers stay on your device.</p><p>Switch to <b>Friends</b> at the top of the deck for a separate deck without intent or relationship style.</p>",
    ["gm-02-preferences", "gm-05-friends-deck"], None),
   ("End of deck, limits and travel", "<p>When the deck is done, Love says so. That's on purpose. Travel mode lets you browse another city before a trip; your card stays home unless you choose to move it for those days.</p>",
    ["gm-03-deck-end", "gm-08-budget-empty", "gm-45-travel"], None)]),
 (3, "Matches and chats", "Matching, chatting, video dates and focus.", [
   ("It's a match", "<p>Nobody sees who liked them until it's mutual, not even us. When it is, you both see the match screen and can say hello or plan a video date.</p>",
    ["m04-match", "m05-chat"], None),
   ("Video dates", "<p>Calls go straight between your phones. Your camera starts off. Afterwards, Love asks privately how it felt; your answer only tunes your own deck.</p>",
    ["m06-call", "gm-28-incoming-call", "gm-13-post-call"], None),
   ("Focus and notifications", "<p>You can have up to seven conversations open. When you're at seven, close one to see a new match. Notifications can hide names and text on your lock screen.</p>",
    ["gm-07-focus-full", "gm-42-notifications", "gm-35-lockscreen-hidden"], "Turn on <b>Hide names and text</b> in Settings if others see your phone.")]),
 (4, "Staying safe", "Warnings, sharing your date, blocking and reporting.", [
   ("Warnings that explain themselves", "<p>The anti-scam coach reads incoming messages on your phone and warns you about money stories and pressure, saying why. Explicit images from people arrive blurred.</p>",
    ["gm-10-scam-why", "gm-11-nudity-shield"], None),
   ("Before and after a date", "<p><b>Share my date</b> sends where and when to a friend, straight from your phone, with an optional check-in timer. After the date, Love asks privately whether you met and felt safe.</p>",
    ["gm-12-share-date", "gm-14-post-date"], "Meet somewhere public the first time, and tell a friend."),
   ("Block, report, and choose your moderators", "<p>Unmatch or block from any chat. To report, pick the messages that show what happened; each carries its sender's signature. Only the moderators you chose see it.</p>",
    ["gm-44-block", "gm-09-report", "gm-16-labelers"], None)]),
 (5, "You and your data", "Profile, devices, backup, export and goodbye.", [
   ("Your profile and card", "<p>Photos and films are captured in the app. <b>Preview</b> shows your card exactly as others see it. Discreet mode hides your face until a match.</p>",
    ["gm-40-profile", "gm-06-card-preview", "gm-06b-card-preview-discreet"], None),
   ("Devices, backup and recovery", "<p>Link a laptop by scanning a code. Keep a passkey backup and a printed recovery card. If you lose every device, choose one of four ways back.</p>",
    ["gm-17-link-device", "gm-18-backup", "gm-19-recovery"], "Store your recovery card somewhere you'd keep a passport."),
   ("Graduation, export and delete", "<p>When you find someone, tap <b>We're together</b>. Pause your profile, or keep looking if your relationship is open. Export everything at any time, or delete your identity for good.</p>",
    ["gm-43-graduation", "gm-20-export", "gm-21-delete"], None)]),
 (6, "Under the hood", "Home nodes, helping the network, checking your app, voting, and the test network.", [
   ("How Love works without a server", "<p>Your phone holds your keys. A home node keeps you reachable while your phone sleeps. Volunteer anchors nearby store and relay scrambled data they cannot read.</p>",
    ["m07-hood", "gm-25-home-node"], None),
   ("Help the network, and check your app", "<p>Turn on <b>Help the network</b> to relay for others when plugged in and on Wi-Fi. <b>Is this the real Love?</b> checks that your app matches the signed public release.</p>",
    ["gm-24-help-network", "gm-26-real-app", "gm-27-offline"], None),
   ("Vote on the limits", "<p>The limits on likes, profile unlocks, roses, open conversations and reports aren't set by a company. Every verified person gets one vote on each, six times a year, under <b>Settings › Limits and voting</b>.</p><p>Love writes the ballot itself: keep the limit, or change it by 1 to 5 %. Tick every option you can live with. A limit changes only if at least 60 % of verified people vote on it, and the option ticked most wins. Your ballot is anonymous, and nobody can vote for you.</p>",
    ["gm-49-gov-vote", "gm-50-gov-results"], "Small steps add up slowly. Love keeps limits to three decimals and shows you the nearest whole number, so a vote can change nothing you'd notice today."),
   ("Practise on the test network", "<p>Want to try Love without an ID, or show it to friends? Turn on <b>Under the hood › Testnet</b>. Love restarts on a separate test network and makes up a person for you in about a second: no passport, no scan, no selfie. Your real account stays hidden and untouched until you switch back.</p><p>Your test name and last name come from your test key and <b>can't be edited</b>, so nobody can pretend to be a real person there. Everything else is yours to set: birth date (you still have to be 18 or older), where you are, what you're looking for, and photos, or generated avatars if you'd rather not show your face.</p><p>Choose <b>Start a private test network</b> and scan its code with another phone. On the same Wi-Fi, two phones are enough to match, chat and video-date, even without internet. The public test network starts over every 90 days.</p>",
    ["gm-51-testnet-identity", "gm-52-testnet-network"], "Everything on a test network is public test data and every card says TEST. Don't share anything real there.")]),
 (7, "LGBTQ+ safety", "Open genders, verification that can't out you, and protections for high-risk people.", [
   ("Gender and seeking, your way", "<p>Gender and seeking are open: pick a preset or write your own, and change it any time. Filters work both ways, so you're never shown to someone whose seeking doesn't include you.</p><p>Relationship styles are said up front. A partner link shows only when both partners co-sign it, and open relationships can <b>keep looking</b> after a match.</p>",
    ["gm-02-preferences", "gm-23-partner-link"], "Friends mode is a gentle way in if you're new to town or new to the community."),
   ("Verified, not outed", "<p>Your ID proves only that you're a real, unique adult. The registry links your document to an anonymous token, not to your card, so a government can learn that a citizen registered but not which profile is theirs.</p><p>Location is a hexagon of about 36 km² and distances come in buckets, so nobody can pin you down by measuring from several places.</p>",
    ["gm-33-onb-ready", "gm-45-travel"], "In a small area, use the random delay before your card first appears, so its timing can't hint at who you are."),
   ("Discreet mode and your phone", "<p>Discreet mode sends your face only to matches, blanks your preview, widens your area to about 250 km² and widens the age shown. App lock, a disguised icon, content-free notifications and panic wipe protect you if someone picks up your phone.</p>",
    ["gm-06b-card-preview-discreet", "gm-37-disguised-icon", "gm-38-panic-wipe"], None),
   ("Moderation, and what Love can't do", "<p>Choose labelers you trust, including ones run by LGBTQ+ organisations. Every label has a reason, an expiry and an appeal path.</p><p>Love can't stop screenshots, can't hide from your internet provider that you use it, and can't help if you're forced to unlock your phone. If you're in danger, contact emergency services first.</p>",
    ["gm-16-labelers", "gm-35-lockscreen-hidden"], 'Read the full details on <a href="queer.html">LGBTQ+ at Love</a>, or see <a href="index.html#screens-lgbtq">every LGBTQ+ screen</a> in the gallery.')]),
]

def manual():
    pages, n = [], 0
    def page(inner, cls="", folio=True, edge=None):
        nonlocal n
        n += 1
        f = f'<div class="folio"><span>User\'s Guide to Love</span><span>{n}</span></div>' if folio else ""
        e = ""
        if edge:
            c, k = edge
            e = f'<a class="edge" href="#ch{k}" style="background:{COLORS[k-1]};top:{60 + (k-1)*92}px">{k}</a>'
        pages.append(f'<section class="page {cls}" id="p{n}">{inner}{e}{f}</section>')
        return n

    stripes = "".join(f'<i style="background:{c}"></i>' for c in ["#38bdf8", "#818cf8", "#c084fc", "#f472b6", "#fb7185", "#fb923c", "#fbbf24"])
    page(f'''<div class="ed">FIRST EDITION · DECEMBER 2026</div><h1>User's Guide to<span>Love</span></h1>
<div class="sub">Your complete guide to dating without a company in the middle</div>
<div class="stripes">{stripes}</div><div class="seal">Pilot<br>Edition<small>ANY AREA</small></div>
<div class="blurb">Verifying, your deck, chats, staying safe, your data, LGBTQ+ safety and how Love is built, in eight chapters.</div>
<div class="inside"><b>INSIDE</b><br>• Two-minute verification<br>• Your daily deck and its limits<br>• Video dates and staying safe<br>• Backups, devices and home nodes</div>
<div class="mark">Love<small>{DOMAIN}</small></div>''', "cover", folio=False)

    page('''<div class="kicker">About this book</div><h2>Keep this guide near your phone</h2>
<p>This guide is for anyone opening Love for the first time. Eight short chapters follow the order you'll meet things: verifying, your deck, matches and chats, staying safe, your data, how Love works under the hood, and LGBTQ+ safety. Chapter 8 is for the curious: how Love is built, with sources.</p>
<p>Read straight through, or click a coloured chapter tab on the page edge to jump.</p>
<h3>Edition notice</h3><p>First Edition, December 2026, for pilot areas on iPhone, Android and the web. Any area can open once enough people there want it. Every screenshot uses made-up people, places and messages. Love is pre-release, so a few labels may change.</p>
<h3>Light, dark and night</h3><p>Use the bar at the top right to switch looks. Every screenshot in this book follows.</p>''')

    toc_at = len(pages)
    pages.append(None)  # placeholder for contents
    n += 1
    toc_n = n
    chapter_pages = {}
    for k, title, sub, secs in CHAPTERS:
        chapter_pages[k] = n + 1
        shots = "".join(f'<figure class="{"ph" if not is_web(i) else ""}">{img(i)}</figure>' for i in [secs[0][2][0], secs[1][2][0]][:2])
        page(f'<div id="ch{k}"></div><div class="kicker" style="color:{COLORS[k-1]}">Chapter {k}</div><h2 style="font-size:40px">{title}</h2>'
             f'<p style="font-size:18px;opacity:.8">{sub}</p><div class="figs">{shots}</div>'
             + "".join(f"<p>• {s[0]}</p>" for s in secs), edge=(None, k))
        for st, body, ids, tip in secs:
            figs = "".join(f'<figure class="{"ph" if not is_web(i) else ""}">{img(i)}<figcaption>{BY[i][1]}</figcaption></figure>' for i in ids)
            t = f'<div class="tip"><b>Tip.</b> {tip}</div>' if tip else ""
            page(f'<div class="kicker" style="color:{COLORS[k-1]}">{k} · {title}</div><h2>{st}</h2>{body}<div class="figs">{figs}</div>{t}', edge=(None, k))

    # chapter 8: how Love is built (in depth, with references)
    order = []
    def cite(t):
        def r(m):
            k = m.group(1)
            if k not in order: order.append(k)
            return f'<sup class="cite"><a href="#ref-{k}">[{order.index(k) + 1}]</a></sup>'
        return re.sub(r"\[\[(\w+)\]\]", r, t)
    k8, c8 = 8, COLORS[7]
    chapter_pages[k8] = n + 1
    titles = "".join(f"<p>• {t}</p>" for t, *_ in INNOV_BOOK)
    page(f'<div id="ch{k8}"></div><div class="kicker" style="color:{c8}">Chapter {k8}</div><h2 style="font-size:40px">How Love is built</h2>'
         f'<p style="font-size:18px;opacity:.8">For the curious: what is new about Love, and why it is safe to rely on.</p>'
         '<p>Love follows one rule for its parts: <b>boring in the core</b>. Every building block is a published standard, a peer-reviewed construction or software already running at scale. What is new is the <b>combination</b>: no dating app has put self-sovereign identity, anonymous proof of personhood, rate-limited photos, peer-to-peer delivery and an incentive to leave together into one product.</p>'
         '<p>This chapter explains each piece in more depth, says how mature it is, and gives sources: standards bodies, institutions and scientific publications. Numbers in brackets point to the reference list at the end of the chapter.</p>'
         + titles, edge=(None, k8))
    for t, body, safe in INNOV_BOOK:
        page(f'<div class="kicker" style="color:{c8}">{k8} · How Love is built</div><h2>{t}</h2>{cite(body)}'
             f'<div class="tip"><b>How proven is it?</b> {safe}</div>', edge=(None, k8))
    mrows = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in INNOV_MATURITY)
    page(f'<div class="kicker" style="color:{c8}">{k8} · How Love is built</div><h2>Proven parts, honest gaps</h2>'
         '<p>The combination is new; the parts should not be. Where a part is still young, Love has an audit or a plainer fallback ready.</p>'
         f'<table><tr><th>Part</th><th>Maturity</th><th>Plan</th></tr>{mrows}</table>', edge=(None, k8))
    refs = [f'<li id="ref-{k}">{REFS[k]}</li>' for k in order]
    half = (len(refs) + 1) // 2
    page(f'<div class="kicker" style="color:{c8}">{k8} · How Love is built</div><h2>References</h2><ol class="refs">{"".join(refs[:half])}</ol>', edge=(None, k8))
    page(f'<div class="kicker" style="color:{c8}">{k8} · How Love is built</div><h2>References, continued</h2><ol class="refs" start="{half + 1}">{"".join(refs[half:])}</ol>', edge=(None, k8))

    rows = "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in [
        ("Likes", "12 a day"), ("Profile unlocks", "40 a day"), ("Roses", "1 a week"), ("Open conversations", "7 at a time"),
        ("Area opens at", "About 500 verified people within 25 km, roughly balanced (2 : 1 at most)"), ("Area size", "About 36 km² hexagons"),
        ("Profile paused after graduation", "Within 7 days"), ("Verification slot after delete", "Rests 90 days"),
        ("Changing a limit", "By vote: one per verified person, 6 times a year, at most ±5 % each time, 60 % turnout needed")])
    page(f'<div class="kicker">Quick reference</div><h2>Limits at a glance</h2><table><tr><th>What</th><th>Limit</th></tr>{rows}</table>'
         '<h3>If something feels wrong</h3><p>Block first, report second. In an emergency, call your local emergency number. Local victim-support services can help after a crime.</p>'
         f'<h3>More</h3><p>Every screen in light, dark and night: {DOMAIN}/#screens<br>LGBTQ+ safety in detail: <a href="queer.html">{DOMAIN}/queer.html</a><br>LGBTQ+ screens: <a href="index.html#screens-lgbtq">{DOMAIN}/#screens-lgbtq</a></p>')

    toc = "".join(f'<div class="ch"><a href="#p{chapter_pages[k]}"><b style="color:{COLORS[k-1]}">{k}</b>{t}<span class="num">{chapter_pages[k]}</span></a><small>{s}</small></div>' for k, t, s, _ in CHAPTERS + [(8, "How Love is built", "What is new, how proven each part is, and sources.", None)])
    pages[toc_at] = (f'<section class="page" id="p{toc_n}"><div class="kicker">Contents</div><h2>What\'s inside</h2><div class="toc">{toc}'
                     f'<a href="#p{n}"><b>·</b>Quick reference<span class="num">{n}</span></a></div>'
                     f'<div class="folio"><span>User\'s Guide to Love</span><span>{toc_n}</span></div></section>')

    out = [head("User's Guide to Love", "The complete guide to Love, the self-sovereign dating app."),
           bar("manual.html", [(f"#p{toc_n}", "list", "Contents", str(toc_n))] +
               [(f"#p{chapter_pages[k]}", "bookmark", t, str(chapter_pages[k])) for k, t, *_ in CHAPTERS + [(8, "How Love is built")]]),
           f'''<div class="book-top"><b>{ic("heart", 18)}User's Guide to Love</b><nav><a href="index.html">{DOMAIN}</a>
</nav></div>
<main class="book">{"".join(pages)}</main>''',
           SCRIPT]
    (ROOT / "manual.html").write_text("\n".join(out))

# ------------------------------------------------------------------ queer.html
def queer():
    out = [head("LGBTQ+ at Love: built for queer safety from the protocol up",
                "How Love handles gender, orientation, relationship styles and safety for LGBTQ+ people, in the app and in the protocol."),
           bar("queer.html", [("#gender", "users", "Gender and seeking"), ("#outing", "shield-check", "Verified, not outed"),
                ("#location", "map-pin", "Location"), ("#discreet", "eye-off", "Discreet mode"), ("#device", "lock", "On your phone"),
                ("#moderation", "flag", "Moderation"), ("#who", "eye", "Who sees what"), ("#limits", "info", "What we can't do"),
                ("index.html#screens-lgbtq", "layout-grid", "LGBTQ+ screens")])]
    out.append(f'''<header class="hero q" id="top"><div class="wrap">
<a class="brand" href="index.html"><img class="logo" src="img/logo.svg" alt="" style="height:36px;width:auto">Love</a>
<div class="pill"><b>GUIDE</b>LGBTQ+ at Love</div>
<h1>Queer safety, built into the protocol.</h1>
<p class="lead">Mainstream apps learned the hard way that dating data can out people, locate them, and put them at risk. Love was designed around that from the first line of the spec: open genders, mutual filters, verification that can't be traced back to you, and location that can't be pinned down.</p>
<div class="buttons"><a class="b primary" href="#outing">{ic("shield-check", 17)}How verification protects you</a><a class="b" href="#limits">{ic("info", 17)}What we can't protect</a><a class="b" href="index.html#screens-lgbtq">{ic("layout-grid", 17)}See the screens</a></div>
<p class="fine">This page explains features and their limits plainly. If you live somewhere hostile, read the last section first.</p></div></header>''')

    feats = "".join(f'<div class="c"><h3>{ic(a)}{b}</h3><p>{c}</p></div>' for a, b, c in [
        ("users", "Gender is an open set", "Pick from common presets or write your own. Change it whenever you like; your card simply updates."),
        ("heart", "Seeking is open too", "Women, men, non-binary people, everyone, or any combination you write yourself."),
        ("arrow-left-right", "Filters work both ways", "You only see people whose seeking includes you, and they only see you if yours includes them. Nobody is shown to people who'd filter them out."),
        ("smile", "Friends mode", "A separate deck for friendship, useful when you're new in town or new to the community. It never pauses dating."),
        ("heart-handshake", "Relationship styles", "Monogamous, ethically non-monogamous, polyamorous, or open to discuss, said up front."),
        ("link", "Co-signed partner links", "“Partnered with Sam” shows only if Sam's identity signs it too. Either of you can remove it. It turns “are they cheating?” into a verifiable answer."),
        ("refresh-cw", "Keep looking after you match", "For open and polyamorous relationships, graduation doesn't force a pause. Your card stays live if you choose."),
        ("flag", "Mode-mismatch reports", "Someone using friends mode for unwanted advances, or hiding a partner? There's a report reason for exactly that.")])
    out.append(win("gender", "users", "Gender and seeking", ["Profile", "Filters", "Help"],
        "Say who you are and who you're looking for, in your own words.",
        "Gender and orientation are open sets with common presets, never a fixed list. Matching filters run both ways, on your own phone.",
        f'<div class="split">{fig("gw-02-preferences")}<div>{fig("gm-23-partner-link")}</div></div><div class="cards">{feats}</div>'))

    flow = "".join(f'<div><b>{a}</b>{b}</div>' for a, b in [
        ("1 · Tap your ID", "Your phone reads the chip and checks the issuing state's signature."),
        ("2 · Prove, don't send", "A zero-knowledge proof says “a real, unique adult” and nothing else. The ID data never leaves your phone."),
        ("3 · Register anonymously", "The registry stores a document fingerprint linked to an anonymous membership token, not to your profile."),
        ("4 · Publish unlinkably", "Your card proves it belongs to some registered person, with a separate fingerprint only your phone can compute.")])
    out.append(win("outing", "shield-check", "Verified, not outed", ["Verification", "Proofs", "Help"],
        "Verified real people, without a list that links passports to profiles.",
        "Verification by ID keeps out bots, catfish and minors. Done naively, it would also let a government compute which profile belongs to which citizen. For LGBTQ+ people in hostile countries, that can be lethal. Love's verification is built so it can't.",
        f'<div class="flow">{flow}</div><div class="split" style="margin-top:30px"><div>'
        '<h3>What a state can and can\'t learn</h3><table class="tbl"><tr><th>Question</th><th>Answer</th></tr>'
        '<tr><td>Did one of our citizens register with Love?</td><td>It can find that out.</td></tr>'
        '<tr><td>Which profile is theirs?</td><td class="yes">It can\'t compute that.</td></tr>'
        '<tr><td>Their gender or orientation on Love?</td><td class="yes">Not from the registry.</td></tr></table>'
        '<p class="soft small" style="margin-top:12px">The cost, stated openly: a ban survives re-registration for 90 days, not forever. In small areas, the timing of a registration could hint at a profile, so high-risk people can delay their card\'s first appearance at random, by up to 72 hours.</p></div>'
        f'<div>{fig("gm-33-onb-ready")}</div></div>'))

    out.append(win("location", "map-pin", "Location", ["Area", "Distance", "Help"],
        "Nobody can find your door from your card.",
        "Dating apps have been used to locate gay men to within metres by measuring distance from several points. Love makes that impossible by construction.",
        f'<div class="split"><div class="cards" style="grid-template-columns:1fr;margin-top:0">'
        f'<div class="c"><h3>{ic("hexagon")}Coarse areas only</h3><p>Your phone turns its approximate location into a hexagon of about 36 km². Exact coordinates never leave the phone.</p></div>'
        f'<div class="c"><h3>{ic("ruler")}Distance in buckets</h3><p>Cards say “under 10 km” or “under 25 km”, never a number. Measuring from several places tells you nothing new.</p></div>'
        f'<div class="c"><h3>{ic("plane")}Travel mode by hand</h3><p>Set another area yourself before a trip. Your card stays home unless you move it.</p></div></div>{fig("w14-web-travel")}</div>'))

    out.append(win("discreet", "eye-off", "Discreet mode", ["Discreet", "View", "Help"],
        "Your face only for people you've matched with.",
        "Offered to everyone during onboarding, off unless you choose it. It changes what anyone browsing can learn about you.",
        f'<div class="split"><div class="strip">{fig("gm-06-card-preview")}{fig("gm-06b-card-preview-discreet")}</div><div><table class="tbl">'
        '<tr><th></th><th>Normal</th><th>Discreet</th></tr>'
        '<tr><td>Photos and films</td><td>Unlocked one at a time by verified people</td><td>Sent only to matches, inside the chat</td></tr>'
        '<tr><td>Blurred preview</td><td>Shown to look-around visitors</td><td>Blank</td></tr>'
        '<tr><td>Area shown</td><td>≈ 36 km²</td><td>≈ 250 km²</td></tr>'
        '<tr><td>Age shown</td><td>Your age</td><td>A wider range</td></tr></table>'
        '<p class="soft small" style="margin-top:12px">Every photo unlock spends an anonymous daily budget held by a verified person, so scraping faces at scale is expensive even in normal mode.</p></div></div>'))

    dev = "".join(fig(i) for i in ["gm-36-app-lock", "gm-37-disguised-icon", "gm-38-panic-wipe", "gm-35-lockscreen-hidden"])
    out.append(win("device", "lock", "On your phone", ["Device", "Lock", "Help"],
        "If someone picks up your phone.",
        "Being outed often starts with a phone left on a table. Love has quiet protections for that.",
        f'<div class="strip">{dev}</div><div class="cards">'
        f'<div class="c"><h3>{ic("scan-face")}App lock</h3><p>Face ID or fingerprint before Love opens.</p></div>'
        f'<div class="c"><h3>{ic("eye-off")}Disguised icon</h3><p>Love can look like Notes, Weather or a calculator, with a matching name.</p></div>'
        f'<div class="c"><h3>{ic("bell-off")}Content-free notifications</h3><p>“New message”, no names, no text. Push servers never see content either way.</p></div>'
        f'<div class="c"><h3>{ic("trash-2")}Panic wipe</h3><p>Erase this phone\'s copy in one move. Your identity survives in your backup, to restore somewhere safe.</p></div>'
        f'<div class="c"><h3>{ic("smartphone")}Prefer the native app</h3><p>A web page can be changed by whoever serves it. High-risk users are pointed to the signed apps, including F-Droid and direct installs.</p></div></div>'))

    out.append(win("moderation", "flag", "Moderation", ["Labelers", "Reports", "Help"],
        "Moderation you choose, including by your own community.",
        "There's no central trust-and-safety team that can be pressured to hide queer people. Instead, independent labelers mark scam, harassment and fake cards, and you pick which ones you trust.",
        f'<div class="split">{fig("gw-16-labelers")}<div class="cards" style="grid-template-columns:1fr;margin-top:0">'
        f'<div class="c"><h3>{ic("users")}Community labelers</h3><p>Local LGBTQ+ organizations can run a labeler focused on harassment and outing threats. Add or remove any labeler.</p></div>'
        f'<div class="c"><h3>{ic("file-check")}Every label is accountable</h3><p>Signed, with a reason, an expiry and an appeal path. Labels hide cards for you only.</p></div>'
        f'<div class="c"><h3>{ic("flag")}Signed reports</h3><p>Messages carry their sender\'s signature, so a moderator can see they weren\'t edited. The moderators you chose see who reported; the reported person is never told.</p></div></div></div>'))

    rows = [
        ("Your ID data", "no", "no", "no", "no"),
        ("Exact location", "no", "no", "no", "no"),
        ("Area, gender, seeking, intent, age range", "yes (≈ 36 km² area)", "yes, area ≈ 250 km², wider ages", "yes, pseudonymous", "no"),
        ("Photos and films", "verified unlocks", "matches only", "no, encrypted", "no"),
        ("Messages", "your match", "your match", "no, encrypted", "no"),
        ("Who you liked", "no", "no", "no", "no"),
    ]
    tr = "".join(f"<tr><td>{a}</td>" + "".join(f'<td class="{"no" if v.startswith("no") else "yes"}">{v}</td>' for v in r) + "</tr>" for a, *r in rows)
    out.append(win("who", "eye", "Who sees what", ["Data", "Visibility", "Help"],
        "Who can see what, in one table.",
        "Data-protection laws in many places treat sexual orientation as specially protected data. Love keeps it off any server by not having one, and says exactly what is visible to whom.",
        f'<table class="tbl"><tr><th>What</th><th>Other verified people</th><th>In Discreet mode</th><th>Volunteer nodes</th><th>The foundation</th></tr>{tr}</table>'
        '<p class="soft small" style="margin-top:12px">“Pseudonymous” means a card stub with no name, ID or IP address attached. Likes stay hidden until they\'re mutual. The foundation holds no user data, and will publish a transparency report saying so.</p>'))

    lim = "".join(f'<tr><td>{a}</td><td>{b}</td></tr>' for a, b in [
        ("Screenshots", "Anything shown on someone's screen can be photographed. Discreet mode limits what they get to see."),
        ("Someone watching your network", "Your internet provider can tell you use Love, though not what you do in it. Disguised connections come later."),
        ("Small areas", "With few people around, the timing of a new card can hint at who it is. Use the random delay, and Discreet mode."),
        ("A patient attacker", "Someone with several verified identities can still collect cards slowly. Budgets slow them; they don't stop them."),
        ("Being forced to unlock your phone", "No app can stop that. App lock, the disguised icon and panic wipe make it less likely to come to it."),
        ("The web version", "Less safe than the native app for high-risk people, because a website can be changed by whoever serves it.")])
    out.append(win("limits", "info", "What we can't protect", ["Limits", "Honesty", "Help"],
        "What Love can't protect you from.",
        "No app is perfectly safe, and pretending otherwise is a risk in itself. These are the known limits, from the threat model.",
        f'<table class="tbl"><tr><th>Risk</th><th>What it means for you</th></tr>{lim}</table>'
        '<p style="margin-top:18px">If you are in danger, contact local emergency services. Local LGBTQ+ organisations can point you to support.</p>'
        f'<div class="buttons" style="margin-top:22px"><a class="b primary" href="index.html#pilot">{ic("map-pin", 17)}Start a pilot in your area</a><a class="b" href="index.html#screens-lgbtq">{ic("layout-grid", 17)}All LGBTQ+ screens</a><a class="b" href="manual.html">{ic("book-open", 17)}User\'s Guide</a></div>'))

    out.append(f'''<footer><div class="wrap"><div><b>Love</b> · {DOMAIN}<br><a href="index.html">Home</a> · <a href="index.html#pilot">Start a pilot</a> · <a href="manual.html">User’s Guide</a></div>
<div>Describes the planned design. Details may change before release.<br>Icons: Lucide (ISC).</div></div></footer>{SCRIPT}''')
    (ROOT / "queer.html").write_text("\n".join(out))

# ------------------------------------------------------------------ specs.html
# (title, [ (heading, value-or-None, body-html) ]), from PLAN.md §3.9, §5.3, §7, §8–§11
SPECS = [
 ("Platforms", [
  ("Phones", None, "<ul><li>iOS 16 or later (arm64)</li><li>Android 8 or later (arm64-v8a, armeabi-v7a, x86_64)</li></ul>"),
  ("Computers", None, "<ul><li>macOS 12 or later (Apple silicon and Intel)</li><li>Windows 10 and 11 (x86_64, arm64)</li><li>Linux (x86_64, aarch64; riscv64 best effort)</li></ul>"),
  ("Web", None, "<p>Progressive web app in current browsers, linked to a verified phone by QR code. WebTransport and WebRTC, keys held non-extractably in WebCrypto.</p>"),
  ("Home node and CLI", None, "<p>Headless daemon and CLI on Linux, macOS, Windows, FreeBSD, OpenBSD and NetBSD. Packages for Umbrel, Start9, YunoHost, OpenWrt and NixOS.</p>"),
 ]),
 ("Verification", [
  ("Documents", None, "<p>Passports and ID cards with an NFC chip (ICAO 9303), read on the phone. Support starts with a first set of issuing countries and grows from there.</p>"),
  ("What is proven", None, "<p>“A real, unique adult (18+)”, in zero knowledge. No name, number, photo or birth date leaves the phone.</p>"),
  ("Unlinkability", None, "<p>The registry stores a document fingerprint bound to an anonymous membership token. A profile proves membership with its own separate fingerprint, so an issuing state can't tell which profile is whose.</p>"),
  ("Time to verify", "≈ 2 min", "<p>Full onboarding: median 4 minutes or less, with at least 90 % completing it unaided, including people over 60.</p>"),
 ]),
 ("Cryptography", [
  ("Identity keys", None, "<p>Ed25519 identity and rotation keys, with a key event log so keys can be rotated and devices revoked.</p>"),
  ("Device keys", None, "<p>P-256, held in Secure Enclave, StrongBox, TPM or WebCrypto, never exported.</p>"),
  ("Encryption", None, "<p>Post-quantum hybrid from day one: X-Wing (X25519 + ML-KEM-768) key encapsulation, ChaCha20-Poly1305 or AES-256-GCM.</p>"),
  ("Proofs and hashes", None, "<p>Groth16 zero-knowledge proofs (or a universal-setup system), BLAKE3 for content, Poseidon inside circuits. No home-made primitives.</p>"),
 ]),
 ("Messaging and calls", [
  ("Chat", None, "<p>MLS (RFC 9420) through OpenMLS. Every match is a group of both people's devices, so multi-device sync is built in. Messages are signed, so reports can be verified.</p>"),
  ("Likes", None, "<p>Sealed with HPKE (RFC 9180). The network carries them without learning who liked whom; matches are detected on the phones.</p>"),
  ("Video dates", None, "<p>WebRTC, peer to peer or through a blind relay. Signalling travels inside the encrypted chat. Cameras start off; no recording feature.</p>"),
  ("Push", None, "<p>Content-free wake-ups through APNs, FCM or UnifiedPush, via several independent stateless gateways. Desktops and home nodes need none.</p>"),
 ]),
 ("Network", [
  ("Transport", None, "<p>QUIC with TLS 1.3 (RFC 9000/9001); WebTransport and WebRTC for browsers; TCP/TLS and WebSocket on port 443 as fallbacks.</p>"),
  ("Connectivity", None, "<p>LAN, then IPv6, then hole punching, then relay. Nobody ever configures a port.</p>"),
  ("Overlay", None, "<p>Kademlia DHT with S/Kademlia disjoint lookups and IP/ASN diversity limits, built on rust-libp2p modules.</p>"),
  ("Node roles", None, "<ul><li>Leaf: phones and browsers</li><li>Home node: your own laptop, NAS or Raspberry Pi</li><li>Anchor: opt-in volunteers who store and relay sealed data, with caps, never on battery</li></ul>"),
 ]),
 ("Discovery and location", [
  ("Area", "≈ 36 km²", "<p>Location becomes an H3 hexagon (resolution 6) on the phone. Coordinates never leave it. Discreet mode widens it to about 250 km².</p>"),
  ("Distance shown", None, "<p>In buckets only: under 10 km, under 25 km and so on, which makes trilateration impossible.</p>"),
  ("Profile stubs", "≈ 500 B", "<p>Synced openly within a region by set reconciliation. A metro area of 50,000 profiles is about 25 MB once, then 3–4 MB a day.</p>"),
  ("Expiry", "7 days", "<p>Cards expire unless renewed, so there are no zombie profiles.</p>"),
 ]),
 ("Profiles and media", [
  ("Photos", "up to 6", "<p>Captured in the app, about 200 KB each.</p>"),
  ("Films", "up to 2 × 15 s", "<p>H.264 High 720p, about 2 MB each, with captions transcribed on the device (WebVTT).</p>"),
  ("Locked media", None, "<p>Each look is an anonymous, budgeted key request. Keys are held 3-of-7 by threshold keyholders; media is seeded by the owner and 5 anchors.</p>"),
  ("Streaming", None, "<p>Content-addressed chunks hashed with BLAKE3, so films start playing before they finish downloading.</p>"),
 ]),
 ("Limits", [
  ("Likes", "12 / day", "<p>So each one means something.</p>"),
  ("Profile unlocks", "40 / day", "<p>Deliberate browsing, and expensive scraping.</p>"),
  ("Roses", "1 / week", "<p>A rare, costly signal.</p>"),
  ("Open conversations", "7 per mode", "<p>Less ghosting, more depth. Reports: 10 a day, against brigading.</p>"),
 ]),
 ("Limit governance", [
  ("Who decides", "1 person, 1 vote", "<p>Every verified identity in the registry when a period opens, one vote per limit. The foundation has no vote and no veto: apps read the result from the network and apply it. No delegation; a ballot needs the identity's own secret.</p>"),
  ("Proposals", "11 per limit", "<p>Deterministic, written by the protocol: keep, or −5 to +5 % in 1 % steps. Each proposal is the CBOR tuple [period, limit, step], identified by its BLAKE3 hash. Nobody submits, words or bundles proposals.</p>"),
  ("Change per period", "± 5 %", "<p>Compounding from the stored value, kept in thousandths. You get the nearest whole number, never below 1. At most ×1.34 up or ×0.74 down in a year.</p>"),
  ("Periods", "6 a year", "<p>Opening 1 Jan, 1 Mar, 1 May, 1 Jul, 1 Sep and 1 Nov (UTC). Six weeks of voting, one week to reconcile and witness the tally; new values apply when the next period opens.</p>"),
  ("Quorum", "60 %", "<p>A limit changes only if ballots on it come from at least 60 % of eligible identities. Then the most-approved option wins; ties go to the smaller change.</p>"),
  ("Ballots", "Approval, anonymous", "<p>Approve several options for the same limit, in one final ballot per limit. A Semaphore-style membership proof and a per-period nullifier stop double voting without revealing who voted.</p>"),
 ]),
 ("Performance", [
  ("Cold start", "≤ 1.5 s", "<p>On a mid-range 2022 phone.</p>"),
  ("Next card", "≤ 100 ms", "<p>95th percentile, prefetched. A card on a cold 4G connection: first frame within 1.5 s.</p>"),
  ("Messages and calls", "< 1 s", "<p>Message delivery, median, both online. Video date from tap to ringing: 3 s or less. Match notification to a sleeping phone: under 30 s.</p>"),
  ("Battery and data", "≤ 2 % / day", "<p>Background battery. Mobile data: 30 MB a day or less typically; heavy syncs on Wi-Fi only. Crash-free sessions: 99.8 % or more.</p>"),
 ]),
 ("Safety and moderation", [
  ("Who can act", None, "<p>Only verified, unique adults can publish a card, unlock media, like or chat. Visitors can look around, blurred, and never be seen.</p>"),
  ("On-device protection", None, "<p>Anti-scam coach, nudity shield, app lock, disguised icon, content-free notifications and panic wipe.</p>"),
  ("Reports", None, "<p>Verifiable: signed messages chosen by the reporter, seen only by the moderators they trust.</p>"),
  ("Labelers", None, "<p>Pluggable and plural, AT Protocol-style. Every label has a reason, an expiry and an appeal path.</p>"),
 ]),
 ("Accessibility and languages", [
  ("Standard", "WCAG 2.2 AA", "<p>VoiceOver and TalkBack on every element, buttons for every gesture, reduced motion and a high-contrast theme.</p>"),
  ("Text size", "200 %", "<p>Dynamic Type and font scaling hold their layout at 200 %.</p>"),
  ("Languages", None, "<p>Several languages at launch, with full internationalisation and right-to-left layouts from day one.</p>"),
  ("Inclusion", None, "<p>Gender and orientation are open sets. Partner, friends or both; intents and relationship styles said up front.</p>"),
 ]),
 ("Software and releases", [
  ("Core", None, "<p>Memory-safe Rust core with SDKs for other languages. Local store: SQLite with SQLCipher.</p>"),
  ("App", None, "<p>Flutter reference app on iOS, Android, macOS, Windows, Linux and the web, through flutter_rust_bridge.</p>"),
  ("Releases", None, "<p>Reproducible builds, threshold-signed by maintainers, logged publicly, with an in-app “Is this the real Love?” check.</p>"),
  ("Distribution", None, "<p>App Store and alternative app marketplaces, Google Play, F-Droid, direct APK, desktop installers and the web app.</p>"),
 ]),
 ("Testnet", [
  ("Synthetic identities", None, "<p>A separate test network where the app makes up a person on the fly: no ID document, no NFC, no selfie. Two or more apps can match, chat and video-date end to end.</p>"),
  ("Names", "read-only", "<p>First and last name are derived from the identity key, from mixed name lists of many regions, so they can't be edited and nobody can pose as a real person.</p>"),
  ("Everything else", None, "<p>Age (18+ still checked), location anywhere on a map, gender, intent, languages, prompts and photos, with generated avatars as an option.</p>"),
  ("Networks", "90-day resets", "<p>A public testnet that starts over every 90 days, and private test networks by QR invite that work on one Wi-Fi with no internet. Nothing signed on a testnet verifies on the real network.</p>"),
 ]),
 ("Licence and governance", [
  ("Specification", "CC0", "<p>Public domain. Each layer is a numbered Love Proposal (LP) with test vectors.</p>"),
  ("Code", "0BSD", "<p>Permissive, no conditions. Anyone can build compatible apps; a nightly interop matrix checks them.</p>"),
  ("Steward", None, "<p>A community of volunteers, bound by a charter that bans engagement tricks. No one holds user data, and a transparency report is published.</p>"),
  ("Funding", None, "<p>Grants, donations and optional “it worked” tips. No ads, no subscriptions, no selling data.</p>"),
 ]),
]

SPEC_ICONS = {'Phones': 'smartphone', 'Computers': 'laptop', 'Web': 'globe', 'Home node and CLI': 'server', 'Documents': 'id-card', 'What is proven': 'badge-check', 'Unlinkability': 'unlink', 'Time to verify': 'timer', 'Identity keys': 'key-round', 'Device keys': 'key', 'Encryption': 'lock', 'Proofs and hashes': 'hash', 'Chat': 'message-circle', 'Likes': 'heart', 'Video dates': 'video', 'Push': 'bell', 'Transport': 'zap', 'Connectivity': 'network', 'Overlay': 'waypoints', 'Node roles': 'server-cog', 'Area': 'hexagon', 'Distance shown': 'ruler', 'Profile stubs': 'id-card', 'Expiry': 'calendar-clock', 'Photos': 'camera', 'Films': 'film', 'Locked media': 'lock-keyhole', 'Streaming': 'play', 'Profile unlocks': 'eye', 'Roses': 'flower-2', 'Open conversations': 'messages-square', 'Who decides': 'users', 'Proposals': 'list-checks', 'Change per period': 'sliders-horizontal', 'Periods': 'calendar', 'Quorum': 'percent', 'Ballots': 'vote', 'Cold start': 'rocket', 'Next card': 'gauge', 'Messages and calls': 'phone', 'Battery and data': 'battery-medium', 'Who can act': 'shield', 'On-device protection': 'shield-check', 'Reports': 'flag', 'Labelers': 'tags', 'Standard': 'accessibility', 'Text size': 'type', 'Languages': 'languages', 'Inclusion': 'hand-heart', 'Core': 'cpu', 'App': 'app-window', 'Releases': 'package', 'Distribution': 'download', 'Synthetic identities': 'user-cog', 'Names': 'at-sign', 'Everything else': 'flask-conical', 'Networks': 'refresh-cw', 'Specification': 'file-text', 'Code': 'code', 'Steward': 'landmark', 'Funding': 'coins'}

def specs():
    slug = lambda t: re.sub(r"[^a-z]+", "-", t.lower()).strip("-")
    out = [head("Love: tech specs", "Technical specifications for Love 1.0: platforms, verification, cryptography, network, limits and performance."),
           bar("specs.html")]
    jump = "".join(f'<a href="#{slug(t)}">{t}</a>' for t, _ in SPECS)
    rows = []
    for t, items in SPECS:
        body = "".join(f'<div class="spec"><h3><i class="si">{ic(SPEC_ICONS.get(h, "circle"), 17)}</i>{h}</h3>'
                       f'{f"<span class=v>{v}</span>" if v else ""}{b}</div>' for h, v, b in items)
        rows.append(f'<section class="srow" id="{slug(t)}"><h2>{t}</h2><div class="body">{body}</div></section>')
    out.append(f'''<main class="specs" id="top"><a class="brand" href="index.html" style="margin:40px 0 0"><img class="logo" src="img/logo.svg" alt="" style="height:36px;width:auto">Love</a>
<h1>Tech specs</h1><p class="intro">What Love 1.0 is built on and the targets it has to meet before release. These are design targets from the public plan, not measurements yet.</p>
<nav class="sjump" aria-label="Sections">{jump}</nav>{"".join(rows)}
<p class="specnote">Planned specifications; details may change before release. Performance figures are release gates: a version that misses them doesn't ship. The full plan, with reasons for each choice, is in the project repository.</p></main>''')
    out.append(FOOTER)
    (ROOT / "specs.html").write_text("\n".join(out))

# ------------------------------------------------------------------ map.html (placeholder)
def mapp():
    out = [head("Love: where it's open", "Map of areas where Love dating pools are open or forming."),
           bar("map.html")]
    out.append(f'''<main class="mapfull"><div class="mapcard"><a class="brand" href="index.html"><img class="logo" src="img/logo.svg" alt="" style="height:32px;width:auto">Love</a>
<h1>Where Love is open</h1><p>This map will show every Love dating pool: areas that are open, and areas still gathering people. Each phone checks an area's status itself; the map only draws what the network already says.</p>
<ul class="legend"><li><i class="open"></i>Open</li><li><i class="forming"></i>Forming</li></ul>
<p class="soft">Map coming soon. Want Love near you? <a href="index.html#pilot">Start a pilot in your area</a>.</p></div></main>''')
    out.append(SCRIPT)
    (ROOT / "map.html").write_text("\n".join(out))

# ------------------------------------------------------------------ news.html + one page per post
# Newest first. Each post's body is an HTML fragment in src/news/<slug>.html (it may carry its own script).
NEWS = [
    ("dev-update-2027-01-02", "2027-01-02", "Dev Update 2027-01-02",
     "How do many computers that don't trust each other agree on one list? A rehearsal with 100 simulated anchors, "
     "a fix for when they split, a sturdier \"chair and two shows of hands\" design, and a fresh disguise for every message."),
    ("dev-update-2026-12-29", "2026-12-29", "Dev Update 2026-12-29",
     "With no company in the middle, the phones do the work: a shared phone book nobody owns, always-on anchors, "
     "sealed mailboxes for people who are offline, safety labels you choose, and one account per person without a name on it."),
    ("dev-update-2026-12-23", "2026-12-23", "Dev Update 2026-12-23",
     "How two Love devices reach each other on real networks: 180 dials over three networks, in both directions. "
     "Every dial connected; direct paths came reliably only from a home router opening a port. Between two devices "
     "on mobile data, the relay is the normal path."),
]

def post_file(slug): return f"news-{slug}.html"
def nb(t): return t.replace("-", "\u2011")  # keep dates in titles on one line

def news():
    for slug, date, title, summary in NEWS:
        body = (ROOT / "src/news" / f"{slug}.html").read_text()
        out = [head(f"Love: {title}", summary), bar(post_file(slug), [("news.html", "arrow-left", "All news")])]
        out.append(f'''<main class="post" id="top"><div class="meta"><a href="news.html">{ic("newspaper", 15)}News</a> · <time datetime="{date}">{date}</time></div>
<h1>{nb(title)}</h1>{body}</main>''')
        out.append(FOOTER)
        (ROOT / post_file(slug)).write_text("\n".join(out))
    items = "".join(f'<li><a href="{post_file(s)}"><time datetime="{d}">{d}</time><h2>{nb(t)}</h2><p>{m}</p></a></li>' for s, d, t, m in NEWS)
    out = [head("Love: news", "Development updates from the Love project."), bar("news.html")]
    out.append(f'''<main class="specs" id="top"><a class="brand" href="index.html" style="margin:40px 0 0"><img class="logo" src="img/logo.svg" alt="" style="height:36px;width:auto">Love</a>
<h1>News</h1><p class="intro">Development updates: what we built, what we measured and what is next.</p>
<ul class="newslist">{items}</ul></main>''')
    out.append(FOOTER)
    (ROOT / "news.html").write_text("\n".join(out))

# ------------------------------------------------------------------ images + assets
def images():
    for theme, d in THEMES.items():
        dst = ROOT / "img" / theme
        dst.mkdir(parents=True, exist_ok=True)
        for i, *_ in S:
            src = MOCK / d / f"{i}.png"
            if not src.exists():
                print("missing", src); continue
            out = dst / f"{i}.jpg"
            if out.exists() and out.stat().st_mtime > src.stat().st_mtime:
                continue
            subprocess.run(["sips", "-Z", "1600", "-s", "format", "jpeg", "-s", "formatOptions", "82", str(src), "--out", str(out)],
                           check=True, capture_output=True)

if __name__ == "__main__":
    (ROOT / "style.css").write_text((ROOT / "src/style.css").read_text())
    (ROOT / "site.js").write_text((ROOT / "src/site.js").read_text())
    index(); manual(); queer(); specs(); mapp(); news()
    if "--no-images" not in sys.argv:
        images()
    print("site built:", ROOT)
