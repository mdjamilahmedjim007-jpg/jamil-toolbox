#!/usr/bin/env python3
# JAMIL OSINT TOOLKIT - public information gathering (OSINT) learning tool
# No root. No API key. Python standard library only.
# Use only on your own accounts / domains, or with permission.
import concurrent.futures
import datetime
import hashlib
import json
import os
import re
import socket
import ssl
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

C = "\033[96m"; G = "\033[92m"; Y = "\033[93m"; R = "\033[91m"
M = "\033[95m"; B = "\033[1m"; W = "\033[0m"
UA = {"User-Agent": "Mozilla/5.0 (Linux; Android 14) JamilOSINT/1.0"}

def banner():
    print(C + B + r"""
     ██╗ █████╗ ███╗   ███╗██╗██╗
     ██║██╔══██╗████╗ ████║██║██║
     ██║███████║██╔████╔██║██║██║
██   ██║██╔══██║██║╚██╔╝██║██║██║
╚█████╔╝██║  ██║██║ ╚═╝ ██║██║███████╗
 ╚════╝ ╚═╝  ╚═╝╚═╝     ╚═╝╚═╝╚══════╝
          O S I N T   T O O L K I T
""" + W)
    print(G + "        [ J.A.O.S.I.T ]  JAMIL OSINT TOOLKIT" + W)
    print(C + "        ********* JAMIL---.git *********" + W)
    print(C + "        * Developer: JAMIL AHMED       *" + W)
    print(C + "        * Instagram: @jamilahmed_5890  *" + W)
    print(C + "        * Facebook : Jamil Ahmed       *" + W)
    print(C + "        * Page     : Jamil Recovery Zone*" + W)
    print(C + "        ********************************" + W)
    print(Y + "        Public OSINT only | Root lagbe na | Free" + W)
    print()

def title(text):
    print()
    print(R + "=" * 55 + W)
    print(C + B + f"  {text}" + W)
    print(R + "=" * 55 + W)
    print()

def ask(prompt):
    try:
        return input(G + prompt + W).strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return ""

def fetch(url, timeout=12, read=200000):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.status, resp.headers, resp.read(read)

def fetch_json(url, timeout=15):
    req = urllib.request.Request(url, headers={
        "User-Agent": "JamilOSINT/1.0", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read(1000000).decode("utf-8", "ignore"))

def clean_domain(value):
    value = value.strip().lower()
    value = value.replace("https://", "").replace("http://", "")
    return value.split("/")[0].split(":")[0].strip(".")

# ---------------- 01 USERRECON / USER FINDER ----------------
SITES = [
    ("Instagram", "https://www.instagram.com/{u}/"),
    ("Facebook", "https://www.facebook.com/{u}"),
    ("X / Twitter", "https://x.com/{u}"),
    ("YouTube", "https://www.youtube.com/@{u}"),
    ("TikTok", "https://www.tiktok.com/@{u}"),
    ("Telegram", "https://t.me/{u}"),
    ("GitHub", "https://github.com/{u}"),
    ("GitLab", "https://gitlab.com/{u}"),
    ("Reddit", "https://www.reddit.com/user/{u}"),
    ("Pinterest", "https://www.pinterest.com/{u}/"),
    ("Medium", "https://medium.com/@{u}"),
    ("Twitch", "https://www.twitch.tv/{u}"),
    ("Steam", "https://steamcommunity.com/id/{u}"),
    ("Spotify", "https://open.spotify.com/user/{u}"),
    ("SoundCloud", "https://soundcloud.com/{u}"),
    ("CodePen", "https://codepen.io/{u}"),
    ("DEV", "https://dev.to/{u}"),
    ("WordPress", "https://{u}.wordpress.com"),
    ("Blogger", "https://{u}.blogspot.com"),
    ("Tumblr", "https://{u}.tumblr.com"),
]
NOT_FOUND_MARKERS = [
    "page not found", "user not found", "no such user", "doesn't exist",
    "does not exist", "couldn't find", "could not find", "profile not found",
    "this account doesn't exist", "sorry, this page",
]

def check_site(site, username):
    name, template = site
    url = template.format(u=urllib.parse.quote(username))
    try:
        status, headers, data = fetch(url, timeout=10, read=60000)
        text = data.decode("utf-8", "ignore").lower()
        if name == "Telegram" and "tgme_page_title" not in text:
            return name, "Not Found", url
        if any(marker in text for marker in NOT_FOUND_MARKERS):
            return name, "Not Found", url
        if status == 200:
            return name, "Found", url
        return name, f"Unknown ({status})", url
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return name, "Not Found", url
        if e.code in (401, 403, 429, 999):
            return name, "Blocked / Unknown", url
        return name, f"Unknown ({e.code})", url
    except Exception:
        return name, "Unknown", url

def username_search(username):
    print(Y + f"[>] Checking username {username} on social networks:" + W)
    print()
    found = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool:
        results = list(pool.map(lambda s: check_site(s, username), SITES))
    for name, state, url in results:
        if state == "Found":
            found += 1
            print(f"{G}[+] {name}: Found!{W} {url}")
        elif state == "Not Found":
            print(f"{R}[-] {name}: Not Found{W}")
        else:
            print(f"{Y}[?] {name}: {state}{W} {url}")
    print()
    print(C + f"[*] {found} accounts found of {len(SITES)} platforms checked" + W)
    print(Y + "Note: Same username manei same manush na. Blocked mane unknown." + W)

def userrecon():
    title("USER FINDER")
    username = ask("Enter username: ").lstrip("@")
    if username:
        username_search(username)

# ---------------- 02 PHONE INFO ----------------
COUNTRIES = {
    "880": ("Bangladesh", "Dhaka", "Taka (BDT)", "Asia/Dhaka", "Asia"),
    "91": ("India", "New Delhi", "Rupee (INR)", "Asia/Kolkata", "Asia"),
    "92": ("Pakistan", "Islamabad", "Rupee (PKR)", "Asia/Karachi", "Asia"),
    "94": ("Sri Lanka", "Colombo", "Rupee (LKR)", "Asia/Colombo", "Asia"),
    "977": ("Nepal", "Kathmandu", "Rupee (NPR)", "Asia/Kathmandu", "Asia"),
    "975": ("Bhutan", "Thimphu", "Ngultrum (BTN)", "Asia/Thimphu", "Asia"),
    "960": ("Maldives", "Male", "Rufiyaa (MVR)", "Indian/Maldives", "Asia"),
    "93": ("Afghanistan", "Kabul", "Afghani (AFN)", "Asia/Kabul", "Asia"),
    "971": ("UAE", "Abu Dhabi", "Dirham (AED)", "Asia/Dubai", "Asia"),
    "966": ("Saudi Arabia", "Riyadh", "Riyal (SAR)", "Asia/Riyadh", "Asia"),
    "974": ("Qatar", "Doha", "Riyal (QAR)", "Asia/Qatar", "Asia"),
    "965": ("Kuwait", "Kuwait City", "Dinar (KWD)", "Asia/Kuwait", "Asia"),
    "968": ("Oman", "Muscat", "Rial (OMR)", "Asia/Muscat", "Asia"),
    "973": ("Bahrain", "Manama", "Dinar (BHD)", "Asia/Bahrain", "Asia"),
    "60": ("Malaysia", "Kuala Lumpur", "Ringgit (MYR)", "Asia/Kuala_Lumpur", "Asia"),
    "65": ("Singapore", "Singapore", "Dollar (SGD)", "Asia/Singapore", "Asia"),
    "62": ("Indonesia", "Jakarta", "Rupiah (IDR)", "Asia/Jakarta", "Asia"),
    "63": ("Philippines", "Manila", "Peso (PHP)", "Asia/Manila", "Asia"),
    "84": ("Vietnam", "Hanoi", "Dong (VND)", "Asia/Ho_Chi_Minh", "Asia"),
    "66": ("Thailand", "Bangkok", "Baht (THB)", "Asia/Bangkok", "Asia"),
    "81": ("Japan", "Tokyo", "Yen (JPY)", "Asia/Tokyo", "Asia"),
    "82": ("South Korea", "Seoul", "Won (KRW)", "Asia/Seoul", "Asia"),
    "86": ("China", "Beijing", "Yuan (CNY)", "Asia/Shanghai", "Asia"),
    "90": ("Turkey", "Ankara", "Lira (TRY)", "Europe/Istanbul", "Asia/Europe"),
    "98": ("Iran", "Tehran", "Rial (IRR)", "Asia/Tehran", "Asia"),
    "964": ("Iraq", "Baghdad", "Dinar (IQD)", "Asia/Baghdad", "Asia"),
    "1": ("United States / Canada", "Washington / Ottawa", "Dollar", "America/New_York", "North America"),
    "44": ("United Kingdom", "London", "Pound (GBP)", "Europe/London", "Europe"),
    "49": ("Germany", "Berlin", "Euro (EUR)", "Europe/Berlin", "Europe"),
    "33": ("France", "Paris", "Euro (EUR)", "Europe/Paris", "Europe"),
    "39": ("Italy", "Rome", "Euro (EUR)", "Europe/Rome", "Europe"),
    "34": ("Spain", "Madrid", "Euro (EUR)", "Europe/Madrid", "Europe"),
    "7": ("Russia / Kazakhstan", "Moscow / Astana", "Ruble / Tenge", "Europe/Moscow", "Europe/Asia"),
    "61": ("Australia", "Canberra", "Dollar (AUD)", "Australia/Sydney", "Oceania"),
    "55": ("Brazil", "Brasilia", "Real (BRL)", "America/Sao_Paulo", "South America"),
    "20": ("Egypt", "Cairo", "Pound (EGP)", "Africa/Cairo", "Africa"),
    "27": ("South Africa", "Pretoria", "Rand (ZAR)", "Africa/Johannesburg", "Africa"),
    "234": ("Nigeria", "Abuja", "Naira (NGN)", "Africa/Lagos", "Africa"),
    "254": ("Kenya", "Nairobi", "Shilling (KES)", "Africa/Nairobi", "Africa"),
}
BD_OPERATORS = {
    "013": "Grameenphone", "017": "Grameenphone",
    "014": "Banglalink", "019": "Banglalink",
    "015": "Teletalk", "016": "Airtel",
    "018": "Robi",
}

def phoneinfo():
    title("PHONEINTEL")
    raw = ask("Enter phone with country code (ex: +8801XXXXXXXXX): ")
    number = re.sub(r"[\s\-()]", "", raw)
    if number.startswith("01") and len(number) == 11:
        number = "+880" + number[1:]
    if not re.fullmatch(r"\+\d{7,15}", number):
        print(R + "[-] Valid number dao, country code shoho. Ex: +8801XXXXXXXXX" + W)
        return
    digits = number[1:]
    code = None
    for length in (3, 2, 1):
        if digits[:length] in COUNTRIES:
            code = digits[:length]
            break
    print(f"{G}[-] TARGET PHONE:{W} {number}")
    if not code:
        print(Y + "[-] COUNTRY: Unknown country code" + W)
        return
    country, capital, currency, timezone, continent = COUNTRIES[code]
    print(f"{G}[-] COUNTRY:{W} {country} (+{code})")
    print(f"{G}[-] CAPITAL:{W} {capital}")
    print(f"{G}[-] CONTINENT:{W} {continent}")
    print(f"{G}[-] TIME ZONE:{W} {timezone}")
    print(f"{G}[-] CURRENCY:{W} {currency}")
    if code == "880":
        local = "0" + digits[3:]
        operator = BD_OPERATORS.get(local[:3], "Unknown")
        print(f"{G}[-] OPERATOR (prefix):{W} {operator}")
        print(Y + "    MNP kore operator change hote pare." + W)
    print(Y + "Note: Owner name / exact location public phone info diye paoya jay na." + W)

# ---------------- 03 MAIL FINDER / EMAIL ----------------
DISPOSABLE = {"mailinator.com", "tempmail.com", "10minutemail.com", "guerrillamail.com",
              "yopmail.com", "throwawaymail.com", "fakeinbox.com", "getnada.com"}

def dns_query(name, record_type):
    url = "https://dns.google/resolve?" + urllib.parse.urlencode(
        {"name": name, "type": record_type})
    try:
        data = fetch_json(url)
        return [a.get("data", "") for a in data.get("Answer", [])]
    except Exception:
        return []

def mailfinder():
    title("EMAIL - PLATFORM FOOTPRINT")
    email = ask("Enter email: ").lower()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        print(R + "[-] Valid email dao." + W)
        return
    local, domain = email.split("@", 1)
    print(f"{G}[+] Email:{W} {email}")
    print(f"{G}[+] Username part:{W} {local}")
    print(f"{G}[+] Domain:{W} {domain}")
    mx = dns_query(domain, "MX")
    print(f"{G}[+] MX records:{W} {', '.join(mx) if mx else 'None / not found'}")
    print(f"{G}[+] Disposable domain:{W} {'YES' if domain in DISPOSABLE else 'No'}")
    digest = hashlib.md5(email.encode()).hexdigest()
    try:
        status, _, _ = fetch(f"https://www.gravatar.com/avatar/{digest}?d=404", read=1000)
        print(f"{G}[+] Gravatar:{W} Found")
    except Exception:
        print(f"{Y}[-] Gravatar:{W} Not found")
    print()
    choice = ask("Username part diye platform check korba? (y|n): ").lower()
    if choice == "y":
        username_search(local)
    print(Y + "Note: Eta diye sure bola jay na email diye account khola ache kina." + W)

# ---------------- 04 IP LOCATION ----------------
def show_ip(data):
    if not data.get("success", True):
        print(R + "Info pawa jay nai." + W)
        return
    conn = data.get("connection") or {}
    lat, lon = data.get("latitude"), data.get("longitude")
    print(R + "+" * 55 + W)
    print()
    print(C + ">>> IP address details" + W)
    print()
    print(f"{G}1) IP Address :{W}  {data.get('ip', '-')}")
    print(f"{G}2) Org :{W}  {conn.get('org') or conn.get('isp') or '-'}")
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
        if ask(">> Open link in browser? (y|n): ").lower() == "y":
            try:
                subprocess.run(["termux-open-url", link], check=False)
            except FileNotFoundError:
                os.system(f'xdg-open "{link}" >/dev/null 2>&1')
            print(G + "Browser-e link open kora holo." + W)
    print(Y + "Note: Approximate city location, exact bashar location na." + W)
    print(Y + "Cloudflare / VPN / server IP hole server-er country dekhabe." + W)

def ip_lookup(target=None):
    try:
        if target:
            target = target.strip()
            try:
                socket.inet_aton(target)
                ip = target
            except OSError:
                ip = socket.gethostbyname(clean_domain(target))
            data = fetch_json(f"https://ipwho.is/{ip}")
        else:
            data = fetch_json("https://ipwho.is/")
        show_ip(data)
    except Exception as e:
        print(R + f"[-] Error: {e}" + W)

def iplocation():
    title("IPDRONE - IP TRACKER")
    print(G + "      1. Your IP info      2. Victim IP info" + W)
    print()
    choice = ask("Enter Your choice: ")
    if choice == "1":
        ip_lookup()
    elif choice == "2":
        target = ask(">>> Enter IP Address/website address: ")
        if target:
            ip_lookup(target)

# ---------------- 05 SUBDOMAIN SCAN ----------------
SUB_WORDS = ["www", "mail", "ftp", "admin", "api", "dev", "test", "staging", "blog",
             "shop", "store", "app", "mobile", "m", "webmail", "cpanel", "portal",
             "login", "auth", "dashboard", "panel", "server", "host", "cloud", "cdn",
             "static", "assets", "img", "images", "media", "files", "download",
             "support", "help", "docs", "forum", "community", "news", "beta",
             "vpn", "remote", "db", "database", "mysql", "backup", "old", "new",
             "secure", "ssl", "ns1", "ns2", "mx", "smtp", "pop", "imap"]

def resolve_host(host):
    try:
        return host, socket.gethostbyname(host)
    except Exception:
        return host, None

def subdomain_scan():
    title("SUBDOMAIN SCAN")
    print(Y + "Nijer / permission ache emon domain-e use koro." + W)
    domain = clean_domain(ask("Enter domain (ex: example.com): "))
    if not domain:
        return
    print(Y + f"[>] Scanning {len(SUB_WORDS)} common subdomains of {domain}..." + W)
    _, wildcard_ip = resolve_host(f"jamil-nonexistent-xyz123.{domain}")
    if wildcard_ip:
        print(Y + "[!] Wildcard DNS ache, kichu result false positive hote pare." + W)
    print()
    found = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=20) as pool:
        for host, ip in pool.map(resolve_host, [f"{w}.{domain}" for w in SUB_WORDS]):
            if ip:
                found += 1
                print(f"{G}[+] {host}{W} -> {ip}")
    print()
    print(C + f"[*] {found} subdomains found" + W)

# ---------------- 06 PORT SCANNER ----------------
COMMON_PORTS = {
    21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS", 80: "HTTP",
    110: "POP3", 143: "IMAP", 443: "HTTPS", 445: "SMB", 993: "IMAPS",
    995: "POP3S", 1723: "PPTP", 3306: "MySQL", 3389: "RDP", 5432: "PostgreSQL",
    5900: "VNC", 6379: "Redis", 8080: "HTTP-Proxy", 8443: "HTTPS-Alt",
    27017: "MongoDB",
}

def check_port(ip, port):
    sock = socket.socket()
    sock.settimeout(0.7)
    try:
        return port, sock.connect_ex((ip, port)) == 0
    except Exception:
        return port, False
    finally:
        sock.close()

def port_scanner():
    title("PORT SCANNER")
    print(Y + "Shudhu nijer router/server ba permission ache emon target scan koro." + W)
    target = ask("Enter IP / domain: ")
    if not target:
        return
    if ask("Permission ache? (y|n): ").lower() != "y":
        print(R + "[-] Permission chara scan bondho." + W)
        return
    try:
        ip = socket.gethostbyname(clean_domain(target))
    except Exception:
        print(R + "[-] Target khuje pawa jay nai." + W)
        return
    print(Y + f"[>] Scanning {target} ({ip}) common ports..." + W)
    print()
    open_ports = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=20) as pool:
        for port, is_open in pool.map(lambda p: check_port(ip, p), COMMON_PORTS):
            if is_open:
                open_ports.append(port)
                print(f"{G}[+] {port}/tcp OPEN{W}  {COMMON_PORTS[port]}")
    print()
    print(C + f"[*] {len(open_ports)} open ports found" + W)

# ---------------- 07 DNS RECON ----------------
def dns_recon():
    title("DNS RECON")
    domain = clean_domain(ask("Enter domain: "))
    if not domain:
        return
    for record_type in ("A", "AAAA", "MX", "NS", "TXT", "CNAME", "SOA"):
        records = dns_query(domain, record_type)
        print(f"{G}[{record_type}]{W}")
        if records:
            for record in records:
                print(f"    {record}")
        else:
            print(f"    {Y}No record{W}")
    print()

# ---------------- 08 WHOIS LOOKUP ----------------
def whois_lookup():
    title("WHOIS LOOKUP")
    target = clean_domain(ask("Enter domain / IP: "))
    if not target:
        return
    try:
        data = fetch_json(f"https://rdap.org/domain/{target}")
    except Exception:
        try:
            data = fetch_json(f"https://rdap.org/ip/{target}")
        except Exception as e:
            print(R + f"[-] WHOIS info pawa jay nai: {e}" + W)
            return
    print(f"{G}[+] Name:{W} {data.get('ldhName') or data.get('name') or target}")
    print(f"{G}[+] Handle:{W} {data.get('handle', '-')}")
    print(f"{G}[+] Status:{W} {', '.join(data.get('status', [])) or '-'}")
    for event in data.get("events", []):
        print(f"{G}[+] {event.get('eventAction', 'Event')}:{W} {event.get('eventDate', '-')}")
    nameservers = [n.get("ldhName", "") for n in data.get("nameservers", [])]
    if nameservers:
        print(f"{G}[+] Nameservers:{W} {', '.join(nameservers)}")
    for entity in data.get("entities", []):
        roles = ", ".join(entity.get("roles", []))
        vcard = entity.get("vcardArray", [])
        name = ""
        if len(vcard) > 1:
            for item in vcard[1]:
                if item and item[0] == "fn":
                    name = item[3]
        if roles or name:
            print(f"{G}[+] {roles or 'Entity'}:{W} {name or '-'}")
    if data.get("startAddress"):
        print(f"{G}[+] IP Range:{W} {data.get('startAddress')} - {data.get('endAddress')}")
    print(Y + "Note: Privacy protection thakle owner info lukano thakbe." + W)

# ---------------- 09 SSL CHECKER ----------------
def ssl_checker():
    title("SSL CHECKER")
    domain = clean_domain(ask("Enter domain: "))
    if not domain:
        return
    try:
        context = ssl.create_default_context()
        with socket.create_connection((domain, 443), timeout=10) as sock:
            with context.wrap_socket(sock, server_hostname=domain) as ssock:
                cert = ssock.getpeercert()
                version = ssock.version()
        def flat(pairs):
            return ", ".join(f"{k}={v}" for group in pairs for k, v in group)
        print(f"{G}[+] Domain:{W} {domain}")
        print(f"{G}[+] TLS Version:{W} {version}")
        print(f"{G}[+] Subject:{W} {flat(cert.get('subject', ()))}")
        print(f"{G}[+] Issuer:{W} {flat(cert.get('issuer', ()))}")
        print(f"{G}[+] Valid From:{W} {cert.get('notBefore', '-')}")
        print(f"{G}[+] Valid Until:{W} {cert.get('notAfter', '-')}")
        try:
            expiry = datetime.datetime.strptime(cert["notAfter"], "%b %d %H:%M:%S %Y %Z")
            days = (expiry - datetime.datetime.utcnow()).days
            color = G if days > 30 else (Y if days > 0 else R)
            print(f"{color}[+] Days Left: {days}{W}")
        except Exception:
            pass
        sans = [v for k, v in cert.get("subjectAltName", ()) if k == "DNS"]
        if sans:
            print(f"{G}[+] Domains (SAN):{W} {', '.join(sans[:20])}")
    except Exception as e:
        print(R + f"[-] SSL check fail: {e}" + W)

# ---------------- 10 HEADER ANALYZER ----------------
SECURITY_HEADERS = ["Strict-Transport-Security", "Content-Security-Policy",
                    "X-Frame-Options", "X-Content-Type-Options",
                    "Referrer-Policy", "Permissions-Policy"]

def get_headers(url):
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            return resp.status, resp.headers, resp.read(200000), resp.geturl()
    except urllib.error.HTTPError as e:
        return e.code, e.headers, e.read(200000), url

def header_analyzer():
    title("HEADER ANALYZER")
    target = ask("Enter website: ")
    if not target:
        return
    url = target if target.startswith(("http://", "https://")) else "https://" + target
    try:
        status, headers, _, final_url = get_headers(url)
    except Exception as e:
        print(R + f"[-] Error: {e}" + W)
        return
    print(f"{G}[+] URL:{W} {final_url}")
    print(f"{G}[+] Status:{W} {status}")
    print()
    for key, value in headers.items():
        print(f"{C}{key}:{W} {value}")
    print()
    print(Y + "[*] Security headers:" + W)
    for header in SECURITY_HEADERS:
        if headers.get(header):
            print(f"{G}    [+] {header}: Present{W}")
        else:
            print(f"{R}    [-] {header}: Missing{W}")

# ---------------- 11 GITHUB RECON ----------------
def github_recon():
    title("GITHUB RECON")
    username = ask("Enter GitHub username: ").lstrip("@")
    if not username:
        return
    try:
        data = fetch_json(f"https://api.github.com/users/{urllib.parse.quote(username)}")
    except urllib.error.HTTPError as e:
        if e.code == 404:
            print(R + "[-] GitHub user not found." + W)
        elif e.code == 403:
            print(Y + "[?] GitHub API rate limit. Kichukkhon pore try koro." + W)
            print(f"    https://github.com/{username}")
        else:
            print(R + f"[-] Error: {e.code}" + W)
        return
    except Exception as e:
        print(R + f"[-] Error: {e}" + W)
        return
    print(f"{G}[+] Username:{W} {data.get('login')}")
    print(f"{G}[+] Name:{W} {data.get('name') or '-'}")
    print(f"{G}[+] Bio:{W} {data.get('bio') or '-'}")
    print(f"{G}[+] Company:{W} {data.get('company') or '-'}")
    print(f"{G}[+] Location:{W} {data.get('location') or '-'}")
    print(f"{G}[+] Blog:{W} {data.get('blog') or '-'}")
    print(f"{G}[+] Public Repos:{W} {data.get('public_repos')}")
    print(f"{G}[+] Followers:{W} {data.get('followers')}")
    print(f"{G}[+] Following:{W} {data.get('following')}")
    print(f"{G}[+] Created:{W} {data.get('created_at')}")
    print(f"{G}[+] Profile:{W} {data.get('html_url')}")
    try:
        repos = fetch_json(
            f"https://api.github.com/users/{urllib.parse.quote(username)}/repos?sort=updated&per_page=5")
        if repos:
            print()
            print(Y + "[*] Recent repos:" + W)
            for repo in repos:
                print(f"    {G}{repo.get('name')}{W}  ★{repo.get('stargazers_count', 0)}"
                      f"  {repo.get('language') or ''}")
                print(f"    {repo.get('html_url')}")
    except Exception:
        pass

# ---------------- 12 BREACH CHECKER ----------------
def breach_checker():
    title("BREACH CHECKER")
    print(Y + "Shudhu nijer email ba permission ache emon email check koro." + W)
    email = ask("Enter email: ").lower()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        print(R + "[-] Valid email dao." + W)
        return
    try:
        data = fetch_json(
            "https://api.xposedornot.com/v1/check-email/" + urllib.parse.quote(email))
        breaches = []
        raw = data.get("breaches", [])
        if raw and isinstance(raw[0], list):
            breaches = raw[0]
        elif isinstance(raw, list):
            breaches = raw
        if breaches:
            print(R + f"[!] {len(breaches)} breaches-e email pawa geche:" + W)
            for name in breaches[:30]:
                print(f"    {R}- {name}{W}")
            if len(breaches) > 30:
                print(Y + f"    ... aro {len(breaches) - 30} ta" + W)
            print()
            print(Y + "Password change koro + 2FA on koro." + W)
        else:
            print(G + "[+] Kono breach-e pawa jay nai." + W)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            print(G + "[+] Kono breach-e pawa jay nai." + W)
        else:
            print(Y + f"[?] Check kora jay nai ({e.code})." + W)
            print("    https://haveibeenpwned.com/")
    except Exception:
        print(Y + "[?] Check kora jay nai." + W)
        print("    https://haveibeenpwned.com/")

# ---------------- 13 TECH DETECTOR ----------------
TECH_SIGNATURES = [
    ("WordPress", ["wp-content", "wp-includes", "wordpress"]),
    ("Shopify", ["cdn.shopify.com", "shopify"]),
    ("Wix", ["wix.com", "wixstatic"]),
    ("Squarespace", ["squarespace"]),
    ("Laravel", ["laravel_session"]),
    ("Django", ["csrfmiddlewaretoken", "django"]),
    ("React", ["react", "_next/static", "__next_data__"]),
    ("Next.js", ["_next/static", "__next_data__"]),
    ("Vue.js", ["vue", "__vue__"]),
    ("Angular", ["ng-version", "angular"]),
    ("jQuery", ["jquery"]),
    ("Bootstrap", ["bootstrap"]),
    ("Tailwind CSS", ["tailwind"]),
    ("Google Analytics", ["google-analytics", "gtag(", "googletagmanager"]),
    ("Cloudflare", ["cloudflare"]),
    ("PHP", ["php", ".php"]),
]

def tech_detector():
    title("TECH DETECTOR")
    target = ask("Enter website: ")
    if not target:
        return
    url = target if target.startswith(("http://", "https://")) else "https://" + target
    try:
        status, headers, body, final_url = get_headers(url)
    except Exception as e:
        print(R + f"[-] Error: {e}" + W)
        return
    text = body.decode("utf-8", "ignore").lower()
    header_text = " ".join(f"{k}: {v}" for k, v in headers.items()).lower()
    print(f"{G}[+] URL:{W} {final_url}")
    print(f"{G}[+] Status:{W} {status}")
    print(f"{G}[+] Server:{W} {headers.get('Server', '-')}")
    print(f"{G}[+] Powered By:{W} {headers.get('X-Powered-By', '-')}")
    print()
    found = []
    for name, markers in TECH_SIGNATURES:
        if any(marker in text or marker in header_text for marker in markers):
            found.append(name)
            print(f"{G}[+] {name}{W}")
    if not found:
        print(Y + "[?] Kono common technology detect hoy nai." + W)
    print(Y + "Note: Signature based guess, 100% sure na." + W)

# ---------------- 14 REVERSE IP ----------------
def reverse_ip():
    title("REVERSE IP")
    target = ask("Enter IP / domain: ")
    if not target:
        return
    try:
        ip = socket.gethostbyname(clean_domain(target))
    except Exception:
        print(R + "[-] Target khuje pawa jay nai." + W)
        return
    print(f"{G}[+] IP:{W} {ip}")
    try:
        hostname, aliases, _ = socket.gethostbyaddr(ip)
        print(f"{G}[+] PTR / Hostname:{W} {hostname}")
        if aliases:
            print(f"{G}[+] Aliases:{W} {', '.join(aliases)}")
    except Exception:
        print(Y + "[-] PTR record nai." + W)
    try:
        data = fetch_json(f"https://ipwho.is/{ip}")
        conn = data.get("connection") or {}
        print(f"{G}[+] Org / ISP:{W} {conn.get('org') or conn.get('isp') or '-'}")
        print(f"{G}[+] ASN:{W} {conn.get('asn', '-')}")
        print(f"{G}[+] Country:{W} {data.get('country', '-')}")
        print(f"{G}[+] City:{W} {data.get('city', '-')}")
    except Exception:
        pass
    try:
        status, _, body = fetch(
            "https://api.hackertarget.com/reverseiplookup/?q=" + urllib.parse.quote(ip),
            timeout=12, read=100000)
        text = body.decode("utf-8", "ignore").strip()
        print()
        if text and "API count exceeded" not in text and "error" not in text.lower():
            print(Y + "[*] Same IP-te thaka websites:" + W)
            for line in text.splitlines()[:20]:
                print(f"    {G}{line.strip()}{W}")
        else:
            print(Y + "[?] Same-IP website list ekhon pawa jacche na (free limit)." + W)
    except Exception:
        print(Y + "[?] Same-IP website list pawa jay nai." + W)
    print(Y + "Note: Shared hosting / Cloudflare hole list thik nao hote pare." + W)

# ---------------- MENU ----------------
MENU = {
    "1": userrecon, "2": phoneinfo, "3": mailfinder, "4": iplocation,
    "5": subdomain_scan, "6": port_scanner, "7": dns_recon, "8": whois_lookup,
    "9": ssl_checker, "10": header_analyzer, "11": github_recon,
    "12": breach_checker, "13": tech_detector, "14": reverse_ip,
}

def show_menu():
    print(Y + "# Select option >>" + W)
    print(Y + " |------------------------------------------|" + W)
    rows = [
        ("01 Userrecon", "08 WHOISLookup"),
        ("02 PhoneInfo", "09 SSLChecker"),
        ("03 MailFinder", "10 HeaderAnalyzer"),
        ("04 IPlocation", "11 GitHubRecon"),
        ("05 SubdomainScan", "12 BreachChecker"),
        ("06 PortScanner", "13 TechDetector"),
        ("07 DNSRecon", "14 ReverseIP"),
        ("", "15 Exit"),
    ]
    for left, right in rows:
        print(f"{G}   {left:<22}{right}{W}")
    print()

def main():
    while True:
        banner()
        show_menu()
        choice = ask("Enter Your choice: ").lstrip("0") or "0"
        if choice == "15":
            print(G + "Bye Jamil!" + W)
            break
        action = MENU.get(choice)
        if action:
            try:
                action()
            except KeyboardInterrupt:
                print()
                print(Y + "[!] Bondho kora holo." + W)
            except Exception as e:
                print(R + f"[-] Error: {e}" + W)
        else:
            print(R + "1 theke 15 er moddhe number dao." + W)
        ask("Enter chaple menu asbe...")

if __name__ == "__main__":
    main()
