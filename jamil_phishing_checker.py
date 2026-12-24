#!/usr/bin/env python3
"""JAMIL AI PHISHING CHECKER - Termux tool.
Paste a suspicious message or link. Local rules give a danger score
and red flags instantly; Gemini AI (own free key) adds analysis.
Never paste a real OTP, password or PIN - codes are masked before AI.
"""
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request

G = "\033[92m"; R = "\033[91m"; Y = "\033[93m"; C = "\033[96m"
M = "\033[95m"; B = "\033[1m"; W = "\033[0m"

CONFIG = os.path.expanduser("~/.codex_jamil.json")
DEFAULT_MODEL = "gemini-3.5-flash"

OFFICIAL = {
    "bkash": ["bkash.com"],
    "nagad": ["nagad.com.bd"],
    "rocket": ["dutchbanglabank.com"],
    "facebook": ["facebook.com", "fb.com", "meta.com"],
    "instagram": ["instagram.com"],
    "whatsapp": ["whatsapp.com", "wa.me"],
    "google": ["google.com", "gmail.com", "youtube.com"],
    "telegram": ["telegram.org", "t.me"],
    "daraz": ["daraz.com.bd", "daraz.com"],
    "pathao": ["pathao.com"],
    "steadfast": ["steadfast.com.bd"],
    "brac": ["bracbank.com", "brac.net"],
    "dbbl": ["dutchbanglabank.com"],
    "citybank": ["citybank.com.bd", "thecitybank.com"],
    "ebl": ["ebl.com.bd"],
    "islami": ["islamibankbd.com"],
    "pubali": ["pubalibank.com"],
    "sonali": ["sonalibank.com.bd"],
}
SHORTENERS = ["bit.ly", "tinyurl.com", "t.co", "goo.gl", "rb.gy",
              "cutt.ly", "is.gd", "s.id", "rebrand.ly", "shorturl.at"]
BAD_TLDS = [".xyz", ".top", ".click", ".online", ".site", ".icu",
            ".buzz", ".live", ".fun", ".win", ".loan", ".work"]
URGENCY = ["ajkei", "ekhoni", "ekhon e", "immediately", "urgent",
           "last chance", "shesh sujog", "bondho hoye jabe",
           "account closed", "blocked", "suspend", "verify now",
           "taratari", "within 24", "24 ghonta", "expire"]
SECRET_ASK = ["otp", "pin", "password", "passcode", "cvv",
              "verification code", "gopon number", "code din",
              "code ta din", "code pathan"]
PRIZE = ["free taka", "prize", "lottery", "jitechen", "won",
         "bonus taka", "cashback pete", "gift card", "iphone jite"]
MONEY_ASK = ["taka pathan", "send money", "payment korun",
             "fee din", "charge din", "advance taka", "bkash korun"]


def banner():
    print(G + B + r"""
   ██╗ █████╗ ███╗   ███╗██╗██╗
   ██║██╔══██╗████╗ ████║██║██║
   ██║███████║██╔████╔██║██║██║
██╗██║██╔══██║██║╚██╔╝██║██║██║
╚█████╔╝██║  ██║██║ ╚═╝ ██║██║███████╗
 ╚════╝ ╚═╝  ╚═╝╚═╝     ╚═╝╚═╝╚══════╝""" + W)
    print(C + "        AI PHISHING CHECKER" + W)
    print(Y + "  Developer : JAMIL AHMED" + W)
    print(Y + "  Instagram : @jamilahmed_5890" + W)
    print(Y + "  Facebook  : Jamil Ahmed" + W)
    print(R + "  Sabdhan: real OTP / PIN / password paste korba na!" + W)
    print()


def extract_urls(text):
    urls = re.findall(r"(https?://[^\s]+|www\.[^\s]+|[a-zA-Z0-9-]+\.[a-zA-Z]{2,}(?:/[^\s]*)?)", text)
    clean = []
    for u in urls:
        u = u.strip(".,;:!?()[]{}<>\"'")
        if "." in u and u not in clean:
            clean.append(u)
    return clean


def domain_of(url):
    u = url if "://" in url else "http://" + url
    try:
        return (urllib.parse.urlparse(u).hostname or "").lower()
    except Exception:
        return ""


def local_check(text):
    low = text.lower()
    score = 0
    flags = []
    urls = extract_urls(text)

    for word in SECRET_ASK:
        if word in low:
            score += 30
            flags.append(f"OTP/PIN/password chaiche ('{word}') - asol company kokhono chay na")
            break
    for word in URGENCY:
        if word in low:
            score += 15
            flags.append(f"Voy/tarahura dekhacche ('{word}')")
            break
    for word in PRIZE:
        if word in low:
            score += 15
            flags.append(f"Free taka/prize er lobh dekhacche ('{word}')")
            break
    for word in MONEY_ASK:
        if word in low:
            score += 15
            flags.append(f"Taka pathate bolche ('{word}')")
            break

    for url in urls:
        dom = domain_of(url)
        if not dom:
            continue
        if re.match(r"^\d+\.\d+\.\d+\.\d+$", dom):
            score += 25
            flags.append(f"Link-e domain er bodle IP address: {dom}")
        if "@" in url:
            score += 20
            flags.append("Link-e @ ache - asol domain lukano thakte pare")
        if dom in SHORTENERS or any(dom.endswith("." + s) for s in SHORTENERS):
            score += 15
            flags.append(f"Short link, asol jayga lukano: {dom}")
        for tld in BAD_TLDS:
            if dom.endswith(tld):
                score += 15
                flags.append(f"Sondeher domain ending: {dom}")
                break
        if dom.count("-") >= 2:
            score += 10
            flags.append(f"Domain-e onek hyphen: {dom}")
        if dom.count(".") >= 3:
            score += 10
            flags.append(f"Domain-e onek subdomain: {dom}")
        for brand, officials in OFFICIAL.items():
            if brand in low or brand in dom:
                if not any(dom == o or dom.endswith("." + o) for o in officials):
                    if brand in dom or urls:
                        score += 30
                        flags.append(
                            f"'{brand}' er naam use koreche kintu domain official na: {dom} "
                            f"(official: {', '.join(officials)})")
                    break

    if urls and "http://" in low:
        score += 10
        flags.append("Link http:// (https na) - secure na")
    if not urls and score == 0:
        flags.append("Link nai, bipoder sign o pawa jay nai")

    return min(score, 100), flags, urls


def mask_secrets(text):
    # 4-8 digit codes mask kore AI te pathano hobe
    return re.sub(r"\b\d{4,8}\b", "****", text)


def load_key():
    try:
        with open(CONFIG) as f:
            cfg = json.load(f)
        return cfg.get("api_key", ""), cfg.get("model", DEFAULT_MODEL)
    except Exception:
        return "", DEFAULT_MODEL


def ai_analysis(text, score, flags):
    api_key, model = load_key()
    if not api_key:
        print(Y + "AI analysis skip: Gemini key pawa jay nai (CODEX JAMIL-e /key diye boshao)." + W)
        return
    prompt = (
        "Tumi ekjon cyber security expert. Nicher message ta phishing kina "
        "Bangla Roman-e short analysis dao. Local checker danger score "
        f"{score}/100, red flags: {'; '.join(flags)}. "
        "3-4 line-e bolo: eta ki phishing, keno, user ekhon ki korbe. "
        "OTP/password chaite bolba na.\n\nMessage: " + mask_secrets(text)
    )
    payload = {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {
            "thinkingConfig": {"thinkingLevel": "low"},
            "maxOutputTokens": 600,
        },
    }
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
        method="POST",
    )
    print(C + "AI analysis asche..." + W)
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read().decode("utf-8", "ignore"))
        parts = []
        for cand in data.get("candidates", []):
            for part in cand.get("content", {}).get("parts", []):
                if part.get("text") and not part.get("thought"):
                    parts.append(part["text"])
        reply = "".join(parts).strip()
        if reply:
            print()
            print(M + B + "AI > " + W + reply)
    except urllib.error.HTTPError as e:
        print(R + f"AI error {e.code} - local result tai bhorosha koro." + W)
    except Exception as e:
        print(R + f"AI connect hoy nai ({e}) - local result tai bhorosha koro." + W)


def show_result(text):
    score, flags, urls = local_check(text)
    print()
    print(B + "=" * 46 + W)
    if score >= 60:
        verdict = R + B + "DANGEROUS - PHISHING!" + W
        advice = "Click korba na, reply diba na, block + report koro."
    elif score >= 30:
        verdict = Y + B + "SUSPICIOUS - SABDHAN!" + W
        advice = "Click korar age official app/website nije khule check koro."
    else:
        verdict = G + B + "SAFE MONE HOCHE" + W
        advice = "Tao OTP/PIN/password karo sathe share korba na."
    print(f"Danger Score : {B}{score}/100{W}")
    bar = "#" * (score // 5) + "-" * (20 - score // 5)
    print(f"[{bar}]")
    print(f"Verdict      : {verdict}")
    if urls:
        print("Link pawa geche:")
        for u in urls:
            print("  - " + u)
    print("Red flags:")
    for i, f in enumerate(flags, 1):
        print(f"  {i}. {f}")
    print(Y + "Poramorsho: " + advice + W)
    print(B + "=" * 46 + W)
    ai_analysis(text, score, flags)


def read_message():
    print(C + "Sondeher message/link paste koro." + W)
    print(C + "Shesh hole khali line-e Enter dao." + W)
    lines = []
    while True:
        try:
            line = input("> ")
        except EOFError:
            break
        if line.strip() == "" and lines:
            break
        if line.strip():
            lines.append(line.strip())
    return " ".join(lines)


def main():
    banner()
    while True:
        print()
        print(G + "1. Message check koro" + W)
        print(G + "2. Example diye test koro" + W)
        print(G + "0. Exit" + W)
        try:
            choice = input(C + "Choice > " + W).strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye Jamil!")
            return
        if choice == "0":
            print("Bye Jamil!")
            return
        elif choice == "1":
            text = read_message()
            if text:
                show_result(text)
        elif choice == "2":
            example = ("bKash: Apnar account ajkei bondho hoye jabe! "
                       "Ekhoni verify korun: bkash-verify-free.xyz "
                       "OTP diye confirm korun, na hole taka katbe!")
            print(Y + "Example: " + example + W)
            show_result(example)
        else:
            print(R + "1, 2 ba 0 dao." + W)


if __name__ == "__main__":
    main()
