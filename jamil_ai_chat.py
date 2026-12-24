#!/usr/bin/env python3
# JAMIL AI CHAT - free Gemini chat tool for Termux
# Reuses the Gemini API key already saved by CODEX JAMIL (~/.codex_jamil.json).
# If no key is found, enter one inside the tool with /key. Never share your key.
import getpass
import json
import os
import urllib.error
import urllib.request

C = "\033[96m"; G = "\033[92m"; Y = "\033[93m"; R = "\033[91m"
M = "\033[95m"; B = "\033[1m"; W = "\033[0m"

CONFIG_PATH = os.path.expanduser("~/.codex_jamil.json")
DEFAULT_MODEL = "gemini-3.5-flash"
SYSTEM_PROMPT = (
    "You are JAMIL AI, a helpful assistant for Jamil Ahmed. "
    "Reply in the same language and script the user writes in "
    "(Bengali script, Roman Bengali, or English). Be clear, practical and concise. "
    "For Termux commands, give each command alone in its own code block."
)

def load_config():
    try:
        with open(CONFIG_PATH) as f:
            return json.load(f)
    except Exception:
        return {}

def save_config(config):
    with open(CONFIG_PATH, "w") as f:
        json.dump(config, f)
    os.chmod(CONFIG_PATH, 0o600)

def banner(model, has_key):
    print(C + B + r"""
     ██╗ █████╗ ███╗   ███╗██╗██╗       █████╗ ██╗
     ██║██╔══██╗████╗ ████║██║██║      ██╔══██╗██║
     ██║███████║██╔████╔██║██║██║      ███████║██║
██   ██║██╔══██║██║╚██╔╝██║██║██║      ██╔══██║██║
╚█████╔╝██║  ██║██║ ╚═╝ ██║██║███████╗ ██║  ██║██║
 ╚════╝ ╚═╝  ╚═╝╚═╝     ╚═╝╚═╝╚══════╝ ╚═╝  ╚═╝╚═╝
""" + W)
    print(G + "        Free AI Chat  |  Termux" + W)
    print(C + "        Developer: JAMIL AHMED" + W)
    print(C + "        Instagram: @jamilahmed_5890" + W)
    print(Y + f"        Model: {model} (Gemini, free)" + W)
    if has_key:
        print(G + "        API key: CODEX JAMIL theke pawa geche ✓" + W)
    else:
        print(R + "        API key missing - /key likho" + W)
    print()
    print(Y + "Commands: /key  /model  /new  /save  /help  /quit" + W)
    print()

def extract_text(data):
    parts = []
    for candidate in data.get("candidates", []):
        for part in candidate.get("content", {}).get("parts", []):
            if part.get("text") and not part.get("thought"):
                parts.append(part["text"])
    return "".join(parts)

def ask_gemini_stream(api_key, model, history):
    # Fast mode: low thinking + streaming, reply ashte ashtei screen-e dekhabe
    payload = {
        "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": history[-20:],
        "generationConfig": {
            "thinkingConfig": {"thinkingLevel": "low"},
            "maxOutputTokens": 2048,
        },
    }
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}"
        ":streamGenerateContent?alt=sse",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
        method="POST",
    )
    full = []
    started = False
    with urllib.request.urlopen(req, timeout=180) as resp:
        for raw_line in resp:
            line = raw_line.decode("utf-8", "ignore").strip()
            if not line.startswith("data:"):
                continue
            chunk = line[5:].strip()
            if not chunk or chunk == "[DONE]":
                continue
            try:
                text = extract_text(json.loads(chunk))
            except Exception:
                continue
            if text:
                if not started:
                    print()
                    print(M + B + "AI > " + W, end="", flush=True)
                    started = True
                print(text, end="", flush=True)
                full.append(text)
    if started:
        print()
    return "".join(full).strip()

def main():
    config = load_config()
    api_key = os.getenv("GEMINI_API_KEY") or config.get("api_key", "")
    model = config.get("model", DEFAULT_MODEL)
    history = []
    banner(model, bool(api_key))

    while True:
        try:
            user_text = input(G + "Jamil > " + W).strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not user_text:
            continue
        if user_text == "/quit":
            print(G + "Bye Jamil!" + W)
            break
        if user_text == "/help":
            print(Y + "/key   - Gemini API key boshao (lukano thakbe)" + W)
            print(Y + "/model - model dekho / change koro" + W)
            print(Y + "/new   - notun chat" + W)
            print(Y + "/save  - chat save koro" + W)
            print(Y + "/quit  - ber hou" + W)
            continue
        if user_text == "/key":
            print(Y + "Key paste koro, screen-e dekhabe na. Chat-e key pathabe na." + W)
            new_key = getpass.getpass("Gemini API key: ").strip()
            if new_key:
                api_key = new_key
                config["api_key"] = api_key
                save_config(config)
                print(G + "API key saved ✓" + W)
            continue
        if user_text.startswith("/model"):
            parts = user_text.split(maxsplit=1)
            if len(parts) == 2:
                model = parts[1].strip()
                config["model"] = model
                save_config(config)
            print(G + f"Model: {model}" + W)
            continue
        if user_text == "/new":
            history = []
            print(G + "Notun chat shuru." + W)
            continue
        if user_text == "/save":
            path = os.path.expanduser("~/jamil_ai_chat.txt")
            with open(path, "w") as f:
                for msg in history:
                    text = msg["parts"][0]["text"]
                    f.write(f"{msg['role']}: {text}\n\n")
            print(G + f"Saved: {path}" + W)
            continue
        if not api_key:
            print(R + "Age /key diye Gemini API key boshao." + W)
            continue

        history.append({"role": "user", "parts": [{"text": user_text}]})
        print(C + "AI bhabche..." + W)
        try:
            reply = ask_gemini_stream(api_key, model, history)
        except urllib.error.HTTPError as e:
            history.pop()
            if e.code in (400, 401, 403):
                print(R + "API key vul / kaj korche na. /key diye abar boshao." + W)
            elif e.code == 429:
                print(R + "Free quota sesh. Kichukkhon pore try koro." + W)
            else:
                print(R + f"API error {e.code}" + W)
            continue
        except Exception as e:
            history.pop()
            print(R + f"Error: {e}" + W)
            continue

        if not reply:
            history.pop()
            print(R + "Reply ashe nai. Abar try koro." + W)
            continue
        history.append({"role": "model", "parts": [{"text": reply}]})
        print()

if __name__ == "__main__":
    main()
