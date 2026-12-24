#!/usr/bin/env python3
"""JAMIL AI CAPTION TOOL - Termux.
Topic dao, style choose koro, Gemini AI 5ta human-like caption
+ hashtag baniye debe. Own free Gemini key (CODEX JAMIL config).
"""
import getpass
import json
import os
import urllib.error
import urllib.request

G = "\033[92m"; R = "\033[91m"; Y = "\033[93m"; C = "\033[96m"
M = "\033[95m"; B = "\033[1m"; W = "\033[0m"

CONFIG = os.path.expanduser("~/.codex_jamil.json")
DEFAULT_MODEL = "gemini-3.5-flash"

STYLES = {
    "1": "Aesthetic / deep",
    "2": "Love / romantic",
    "3": "Attitude / villain",
    "4": "Funny",
    "5": "Islamic / peaceful",
    "6": "Birthday",
    "7": "Sad / emotional",
    "8": "Friendship / brothers",
}
LANGS = {
    "1": "English (short, aesthetic)",
    "2": "Bangla script",
    "3": "Roman Bangla (Banglish)",
}


def banner():
    print(M + B + r"""
   ██╗ █████╗ ███╗   ███╗██╗██╗
   ██║██╔══██╗████╗ ████║██║██║
   ██║███████║██╔████╔██║██║██║
██╗██║██╔══██║██║╚██╔╝██║██║██║
╚█████╔╝██║  ██║██║ ╚═╝ ██║██║███████╗
 ╚════╝ ╚═╝  ╚═╝╚═╝     ╚═╝╚═╝╚══════╝""" + W)
    print(C + "        AI CAPTION TOOL" + W)
    print(Y + "  Developer : JAMIL AHMED" + W)
    print(Y + "  Instagram : @jamilahmed_5890" + W)
    print(Y + "  Facebook  : Jamil Ahmed" + W)
    print()


def load_config():
    try:
        with open(CONFIG) as f:
            return json.load(f)
    except Exception:
        return {}


def save_key(api_key):
    cfg = load_config()
    cfg["api_key"] = api_key
    with open(CONFIG, "w") as f:
        json.dump(cfg, f)
    os.chmod(CONFIG, 0o600)


def generate(api_key, model, topic, style, lang, platform):
    prompt = (
        "Tumi ekjon social media caption writer. Human er moto natural "
        "caption likho, AI moto na. Short, real, copy-ready.\n"
        f"Topic/photo: {topic}\n"
        f"Style: {style}\n"
        f"Language: {lang}\n"
        f"Platform: {platform}\n\n"
        "Thik 5ta caption dao, prottekta alada line-e number diye. "
        "Prottek caption 1-2 line, beshi lomba na. Emoji kom, jekhane manay. "
        "Sheshe ek line-e 8-10ta hashtag dao. "
        "Onno kono explanation diba na, shudhu caption ar hashtag."
    )
    payload = {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {
            "thinkingConfig": {"thinkingLevel": "low"},
            "maxOutputTokens": 900,
            "temperature": 1.0,
        },
    }
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}"
        ":streamGenerateContent?alt=sse",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
        method="POST",
    )
    print()
    print(C + "Caption banacche..." + W)
    print()
    full = []
    with urllib.request.urlopen(req, timeout=120) as resp:
        for raw in resp:
            line = raw.decode("utf-8", "ignore").strip()
            if not line.startswith("data:"):
                continue
            chunk = line[5:].strip()
            if not chunk or chunk == "[DONE]":
                continue
            try:
                data = json.loads(chunk)
            except Exception:
                continue
            for cand in data.get("candidates", []):
                for part in cand.get("content", {}).get("parts", []):
                    if part.get("text") and not part.get("thought"):
                        print(G + part["text"] + W, end="", flush=True)
                        full.append(part["text"])
    print()
    return "".join(full).strip()


def choose(title, options):
    print(C + title + W)
    for k, v in options.items():
        print(f"  {k}. {v}")
    while True:
        c = input(C + "Choice > " + W).strip()
        if c in options:
            return options[c]
        print(R + "Thik number dao." + W)


def main():
    banner()
    cfg = load_config()
    api_key = cfg.get("api_key", "")
    model = cfg.get("model", DEFAULT_MODEL)
    if not api_key:
        print(Y + "Gemini API key nai. CODEX JAMIL-er key tai ekhane boshao." + W)
        print(Y + "Key karo sathe share korba na, screenshot-eo dekhaba na." + W)
        api_key = getpass.getpass("API key (lukano thakbe): ").strip()
        if not api_key:
            print(R + "Key chara cholbe na." + W)
            return
        save_key(api_key)
        print(G + "Key save hoyeche." + W)

    while True:
        print()
        print(B + "=" * 46 + W)
        try:
            topic = input(C + "Photo/topic ki? (0 = exit) > " + W).strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye Jamil!")
            return
        if topic == "0":
            print("Bye Jamil!")
            return
        if not topic:
            continue
        style = choose("Style choose koro:", STYLES)
        lang = choose("Language choose koro:", LANGS)
        platform = choose("Platform:", {
            "1": "Facebook", "2": "Instagram", "3": "TikTok", "4": "Story",
        })
        try:
            generate(api_key, model, topic, style, lang, platform)
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "ignore")[:300]
            print(R + f"\nAPI error {e.code}: {body}" + W)
            if e.code in (400, 401, 403):
                print(Y + "Key thik ache kina CODEX JAMIL-e check koro." + W)
        except Exception as e:
            print(R + f"\nError: {e}" + W)
        print()
        print(Y + "Abar caption chaile notun topic dao, na hole 0 dao." + W)


if __name__ == "__main__":
    main()
