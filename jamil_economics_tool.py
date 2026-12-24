#!/usr/bin/env python3
"""JAMIL ECONOMICS TOOL - Honours 1st Year, Termux.
Chapter explanation, MCQ practice with score, important questions,
short notes and math solving with Gemini AI (own free key).
"""
import getpass
import json
import os
import re
import urllib.error
import urllib.request

G = "\033[92m"; R = "\033[91m"; Y = "\033[93m"; C = "\033[96m"
M = "\033[95m"; B = "\033[1m"; W = "\033[0m"

CONFIG = os.path.expanduser("~/.codex_jamil.json")
DEFAULT_MODEL = "gemini-3.5-flash"
BASE = ("Tumi National University Honours 1st Year Economics teacher. "
        "Student Jamil. Sohoj Bangla script-e bujhiye dao, "
        "real life example dao, exam-e kivabe likhbe setao bolo. "
        "Beshi lomba na, point akare dao.")


def banner():
    print(G + B + r"""
   ██╗ █████╗ ███╗   ███╗██╗██╗
   ██║██╔══██╗████╗ ████║██║██║
   ██║███████║██╔████╔██║██║██║
██╗██║██╔══██║██║╚██╔╝██║██║██║
╚█████╔╝██║  ██║██║ ╚═╝ ██║██║███████╗
 ╚════╝ ╚═╝  ╚═╝╚═╝     ╚═╝╚═╝╚══════╝""" + W)
    print(C + "     ECONOMICS TOOL - Honours 1st Year" + W)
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


def ask_stream(api_key, model, prompt):
    payload = {
        "systemInstruction": {"parts": [{"text": BASE}]},
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {
            "thinkingConfig": {"thinkingLevel": "low"},
            "maxOutputTokens": 1500,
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
                        print(part["text"], end="", flush=True)
    print()


def ask_json(api_key, model, prompt):
    payload = {
        "systemInstruction": {"parts": [{"text": BASE}]},
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {
            "thinkingConfig": {"thinkingLevel": "low"},
            "maxOutputTokens": 800,
            "responseMimeType": "application/json",
        },
    }
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.loads(resp.read().decode("utf-8", "ignore"))
    text = ""
    for cand in data.get("candidates", []):
        for part in cand.get("content", {}).get("parts", []):
            if part.get("text") and not part.get("thought"):
                text += part["text"]
    match = re.search(r"\{.*\}", text, re.S)
    return json.loads(match.group(0) if match else text)


def mcq_practice(api_key, model):
    topic = input(C + "Kon chapter/topic? (khali = sob chapter) > " + W).strip()
    score = 0
    total = 0
    asked = []
    while True:
        prompt = (
            "Honours 1st Year Economics theke ekta MCQ dao. "
            f"Topic: {topic or 'full syllabus'}. "
            f"Age ei prosno gulo hoyeche, repeat korba na: {asked}. "
            "Shudhu JSON dao ei format-e: "
            '{"question":"...","options":["...","...","...","..."],'
            '"answer":"A","explanation":"sohoj Bangla te keno"} '
            "answer hobe A/B/C/D er ekta."
        )
        try:
            q = ask_json(api_key, model, prompt)
        except Exception as e:
            print(R + f"MCQ ashe nai: {e}" + W)
            return
        total += 1
        asked.append(q.get("question", "")[:60])
        print()
        print(B + f"Prosno {total}: " + W + q.get("question", ""))
        for i, opt in enumerate(q.get("options", [])):
            print(f"  {'ABCD'[i]}. {opt}")
        ans = input(C + "Tomar answer (A/B/C/D, 0 = sesh) > " + W).strip().upper()
        if ans == "0":
            total -= 1
            break
        correct = str(q.get("answer", "")).strip().upper()[:1]
        if ans == correct:
            score += 1
            print(G + B + "Sothik! " + W + f"Score: {score}/{total}")
        else:
            print(R + B + f"Vul. Sothik answer: {correct} " + W +
                  f"Score: {score}/{total}")
        if q.get("explanation"):
            print(Y + "Bujho: " + q["explanation"] + W)
    if total:
        print()
        print(G + B + f"Final Score: {score}/{total}" + W)


def main():
    banner()
    cfg = load_config()
    api_key = cfg.get("api_key", "")
    model = cfg.get("model", DEFAULT_MODEL)
    if not api_key:
        print(Y + "Gemini API key nai. CODEX JAMIL-er key tai boshao." + W)
        print(Y + "Key karo sathe share korba na." + W)
        api_key = getpass.getpass("API key (lukano thakbe): ").strip()
        if not api_key:
            print(R + "Key chara cholbe na." + W)
            return
        save_key(api_key)
        print(G + "Key save hoyeche." + W)

    while True:
        print()
        print(B + "=" * 46 + W)
        print(G + "1. Chapter/topic sohoje bujhao" + W)
        print(G + "2. MCQ practice (score soho)" + W)
        print(G + "3. Important prosno list" + W)
        print(G + "4. Short note banao" + W)
        print(G + "5. Math problem solve koro" + W)
        print(G + "0. Exit" + W)
        try:
            choice = input(C + "Choice > " + W).strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye Jamil!")
            return
        try:
            if choice == "0":
                print("Bye Jamil!")
                return
            elif choice == "1":
                topic = input(C + "Chapter/topic er naam > " + W).strip()
                if topic:
                    ask_stream(api_key, model,
                               f"Honours 1st Year Economics: '{topic}' "
                               "sohoje bujhiye dao. Definition, example, "
                               "main point, exam tips.")
            elif choice == "2":
                mcq_practice(api_key, model)
            elif choice == "3":
                topic = input(C + "Chapter (khali = full book) > " + W).strip()
                ask_stream(api_key, model,
                           "Honours 1st Year Economics "
                           f"{topic or 'full book'} theke exam-er jonno "
                           "sobcheye important 15ta prosno list dao, "
                           "boro prosno ar short prosno alada kore.")
            elif choice == "4":
                topic = input(C + "Kon topic-er note? > " + W).strip()
                if topic:
                    ask_stream(api_key, model,
                               f"'{topic}' er upor exam-ready short note "
                               "banao. Heading, point, diagram thakle "
                               "kivabe akbe seta bolo.")
            elif choice == "5":
                problem = input(C + "Math problem ta likho > " + W).strip()
                if problem:
                    ask_stream(api_key, model,
                               "Ei Economics math problem step by step "
                               f"solve koro, formula soho: {problem}")
            else:
                print(R + "0-5 er moddhe number dao." + W)
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "ignore")[:300]
            print(R + f"\nAPI error {e.code}: {body}" + W)
        except Exception as e:
            print(R + f"\nError: {e}" + W)


if __name__ == "__main__":
    main()
