#!/usr/bin/env python3
import json
import os
import socket
import subprocess
import urllib.request
import urllib.error

# JAMIL IP TOOL - IP Information/Tracking (public IP lookup)
# No root needed. No API key needed.

C = "\033[96m"
G = "\033[92m"
Y = "\033[93m"
R = "\033[91m"
W = "\033[0m"
B = "\033[1m"

SNAKE = r"""
                /^\/^\
              _|__|  O|
      \/     /~     \_/ \
       \____|__________/  \
              \_______      \
                      `\     \
                        |     |
                       /     /
                      /     /
                    /      /
                   /     /
                  /    /
                 /   /
                /   /
               /  /
              / /
             / /
            /_/
"""

def banner():
    print(C + B + SNAKE + W)
    print(C + "        ********* JAMIL---.git *********" + W)
    print(C + "        * Developer: JAMIL AHMED       *" + W)
    print(C + "        * Instagram: @jamilahmed_5890  *" + W)
    print(C + "        * Facebook : Jamil Ahmed       *" + W)
    print(C + "        ********************************" + W)
    print(C + "                    : IP Information/Tracking" + W)
    print()

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "JamilIPTool/2.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8", "ignore"))

def show(data):
    if not data.get("success", True):
        print(R + "Info pawa jay nai. IP / website thik ache kina check koro." + W)
        return
    conn = data.get("connection") or {}
    org = conn.get("org") or conn.get("isp") or "-"
    lat, lon = data.get("latitude"), data.get("longitude")
    print(R + "+" * 55 + W)
    print()
    print(C + ">>> IP address details" + W)
    print()
    print(f"{G}1) IP Address :{W}  {data.get('ip', '-')}")
    print(f"{G}2) Org :{W}  {org}")
    print(f"{G}3) City :{W}  {data.get('city', '-')}")
    print(f"{G}4) Region :{W}  {data.get('region', '-')}")
    print(f"{G}5) Country :{W}  {data.get('country', '-')}")
    print(f"{G}6) Location{W}")
    print()
    print(f"        {G}Latitude :{W}  {lat}")
    print(f"        {G}Longitude :{W}  {lon}")
    print()
    if lat is not None and lon is not None:
        link = f"https://www.google.com/maps/place/{lat}+{lon}"
        print(f"{R}# Google Map link :{W}  {C}{link}{W}")
        print()
        try:
            ans = input(R + ">> Open link in browser? " + G + "(y|n): " + W).strip().lower()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if ans == "y":
            # Termux-e browser open
            try:
                subprocess.run(["termux-open-url", link], check=False)
            except FileNotFoundError:
                os.system(f'xdg-open "{link}" >/dev/null 2>&1')
            print(G + "Browser-e link open kora holo." + W)
    print(Y + "Note: Approximate city location, exact bashar location na." + W)
    print()

def lookup(target=None):
    try:
        if target:
            target = target.strip()
            try:
                socket.inet_aton(target)
                ip = target
            except OSError:
                host = target.replace("https://", "").replace("http://", "").split("/")[0]
                ip = socket.gethostbyname(host)
            data = fetch(f"https://ipwho.is/{ip}")
        else:
            data = fetch("https://ipwho.is/")
        show(data)
    except urllib.error.URLError:
        print(R + "Internet connection nai / API te connect hocche na." + W)
    except socket.gaierror:
        print(R + "Website/IP khuje pawa jay nai. Spelling check koro." + W)
    except Exception as e:
        print(R + f"Error: {e}" + W)

def main():
    while True:
        banner()
        print(Y + "# Select option >>" + W)
        print(Y + " |--------------------------------------|" + W)
        print(G + "      1. Your IP info" + W + "      " + G + "2. Victim IP info" + W)
        print(G + "      3. About" + W + "             " + G + "0. Exit" + W)
        print()
        try:
            choice = input(R + "Enter Your choice: " + W).strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if choice == "1":
            lookup()
        elif choice == "2":
            target = input(G + ">>> Enter IP Address/website address: " + W).strip()
            if target:
                lookup(target)
        elif choice == "3":
            print(C + "\n********* JAMIL---.git *********" + W)
            print("Developer: JAMIL AHMED")
            print("Instagram: @jamilahmed_5890")
            print("IP Information/Tracking tool.")
            print("Root lagbe na. Exact location paoya jay na.\n")
        elif choice == "0":
            print(G + "Bye Jamil!" + W)
            break
        else:
            print(R + "1, 2, 3 ba 0 dao." + W)
        try:
            input(Y + "Enter chaple menu asbe..." + W)
        except (EOFError, KeyboardInterrupt):
            print()
            break

if __name__ == "__main__":
    main()
