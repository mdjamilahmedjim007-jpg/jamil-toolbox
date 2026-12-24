#!/usr/bin/env python3
"""JAMIL TOOLBOX - sob tool ek menu te.
Ek command-e Jamil-er sob Termux tool chalano jabe.
"""
import os
import subprocess
import sys

G = "\033[92m"; R = "\033[91m"; Y = "\033[93m"; C = "\033[96m"
M = "\033[95m"; B = "\033[1m"; W = "\033[0m"

TOOLS = [
    ("JAMIL IP TOOL", "jamil_ip_tool.py"),
    ("JAMIL OSINT TOOLKIT", "jamil_osint_tool.py"),
    ("JAMIL AI CHAT", "jamil_ai_chat.py"),
    ("CODEX JAMIL", "codex_jamil.py"),
    ("AI PHISHING CHECKER", "jamil_phishing_checker.py"),
    ("AI CAPTION TOOL", "jamil_caption_tool.py"),
    ("ECONOMICS TOOL", "jamil_economics_tool.py"),
    ("HUD ANIMATION", "jamil_hud_animation.py"),
]


def banner():
    print(G + B + r"""
   ██╗ █████╗ ███╗   ███╗██╗██╗
   ██║██╔══██╗████╗ ████║██║██║
   ██║███████║██╔████╔██║██║██║
██╗██║██╔══██║██║╚██╔╝██║██║██║
╚█████╔╝██║  ██║██║ ╚═╝ ██║██║███████╗
 ╚════╝ ╚═╝  ╚═╝╚═╝     ╚═╝╚═╝╚══════╝""" + W)
    print(C + "          T O O L B O X" + W)
    print(Y + "  Developer : JAMIL AHMED" + W)
    print(Y + "  Instagram : @jamilahmed_5890" + W)
    print(Y + "  Facebook  : Jamil Ahmed" + W)
    print(Y + "  Page      : Jamil Recovery Zone" + W)
    print()


def main():
    home = os.path.expanduser("~")
    while True:
        banner()
        for i, (name, filename) in enumerate(TOOLS, 1):
            exists = os.path.isfile(os.path.join(home, filename))
            mark = G + "[READY]" + W if exists else R + "[NAI]" + W
            print(f"  {B}{i}.{W} {name}  {mark}")
        print(f"  {B}0.{W} Exit")
        print()
        try:
            choice = input(C + "Choice > " + W).strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye Jamil!")
            return
        if choice == "0":
            print("Bye Jamil!")
            return
        if not choice.isdigit() or not (1 <= int(choice) <= len(TOOLS)):
            print(R + f"1-{len(TOOLS)} er moddhe number dao." + W)
            input(Y + "Enter chaple menu asbe..." + W)
            continue
        name, filename = TOOLS[int(choice) - 1]
        path = os.path.join(home, filename)
        if not os.path.isfile(path):
            print(R + f"{name} file ta home-e nai: ~/{filename}" + W)
            print(Y + "Age download kore copy koro, tarpor chalao." + W)
            input(Y + "Enter chaple menu asbe..." + W)
            continue
        print()
        print(G + B + f">>> {name} chalacche..." + W)
        print(Y + "Tool sesh hole abar toolbox menu asbe." + W)
        print()
        try:
            subprocess.run([sys.executable, path])
        except KeyboardInterrupt:
            print(Y + "\nTool bondho kora holo." + W)
        print()
        input(Y + "Enter chaple toolbox menu asbe..." + W)


if __name__ == "__main__":
    main()
