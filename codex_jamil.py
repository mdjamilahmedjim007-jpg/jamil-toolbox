#!/usr/bin/env python3
"""CODEX JAMIL - AI code engine for Termux (Gemini API)."""
import getpass, json, os, re, shutil, subprocess, sys, time, urllib.error, urllib.request

HOME=os.path.expanduser("~")
WORK=os.path.join(HOME,"codex_jamil")
CONFIG=os.path.join(HOME,".codex_jamil.json")
RED="\033[91m"; GREEN="\033[92m"; CYAN="\033[96m"; WHITE="\033[97m"; DIM="\033[90m"; BOLD="\033[1m"; RESET="\033[0m"
os.makedirs(WORK,exist_ok=True)

def load():
    try: return json.load(open(CONFIG))
    except Exception: return {"model":"gemini-3.5-flash","theme":"red","anim":True}
def save(cfg):
    with open(CONFIG,"w") as f: json.dump(cfg,f)
    os.chmod(CONFIG,0o600)
cfg=load(); current=None; history=[]; last_code=""; undo_stack=[]

def banner():
    print(RED+BOLD+r"""
 ██████╗ ██████╗ ██████╗ ███████╗██╗  ██╗
██╔════╝██╔═══██╗██╔══██╗██╔════╝╚██╗██╔╝
██║     ██║   ██║██║  ██║█████╗   ╚███╔╝
██║     ██║   ██║██║  ██║██╔══╝   ██╔██╗
╚██████╗╚██████╔╝██████╔╝███████╗██╔╝ ██╗
 ╚═════╝ ╚═════╝ ╚═════╝ ╚══════╝╚═╝  ╚═╝"""+RESET)
    print(CYAN+BOLD+"        CODEX BY JAMIL AHMED • TERMUX"+RESET)
    print(RED+"⚡ AI CODE ENGINE v1.0 ⚡"+RESET)
    print(GREEN+"✔ CORE   "+WHITE+"100% engine ready")
    print(GREEN+"✔ MODEL  "+WHITE+"100% "+cfg.get("model","gemini-3.5-flash"))
    print(GREEN+"✔ API    "+WHITE+("100% key ok" if cfg.get("api_key") or os.getenv("GEMINI_API_KEY") else "key missing - /key likho")+RESET)
    print(DIM+"─"*46+RESET)
    print(WHITE+"COMMANDS")
    print(RED+"/new /open /show /edit /fix /run /save /undo")
    print(RED+"/list /stats /settings /model /key /quit"+RESET)
    print(DIM+"─"*46+RESET)

def ask_key():
    print(CYAN+"Gemini API key paste koro (screen e dekhabe na):"+RESET)
    key=getpass.getpass("API key: ").strip()
    if key:
        cfg["api_key"]=key; save(cfg); print(GREEN+"✔ API key saved"+RESET)
    else: print(RED+"Key deya hoy nai"+RESET)

def gemini(prompt):
    key=os.getenv("GEMINI_API_KEY") or cfg.get("api_key")
    if not key:
        ask_key(); key=cfg.get("api_key")
        if not key: return None
    model=cfg.get("model","gemini-3.5-flash")
    url=f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    system=("You are CODEX JAMIL, an expert coding engine. Return one complete runnable file only. "
            "First line exactly: FILENAME: name.ext . Then one fenced code block with the full code. No explanation outside.")
    body={"systemInstruction":{"parts":[{"text":system}]},
          "contents":[{"role":"user","parts":[{"text":prompt}]}],
          "generationConfig":{"temperature":0.4,"maxOutputTokens":16384}}
    req=urllib.request.Request(url,data=json.dumps(body).encode(),
        headers={"Content-Type":"application/json","x-goog-api-key":key},method="POST")
    start=time.time(); print(CYAN+"WRITE  ",end="",flush=True)
    try:
        with urllib.request.urlopen(req,timeout=180) as r: data=json.load(r)
    except urllib.error.HTTPError as e:
        print("\n"+RED+f"API error {e.code}: {e.read().decode(errors='ignore')[:300]}"+RESET); return None
    except Exception as e:
        print("\n"+RED+f"Error: {e}"+RESET); return None
    print(GREEN+"████████████ 100%"+RESET+f"  {time.time()-start:.1f}s")
    try: return "".join(p.get("text","") for p in data["candidates"][0]["content"]["parts"])
    except Exception: print(RED+"Empty response"+RESET); return None

def extract(text):
    name="index.html"
    m=re.search(r"FILENAME:\s*([A-Za-z0-9._-]+)",text)
    if m: name=os.path.basename(m.group(1))
    blocks=re.findall(r"```(?:[A-Za-z0-9_-]+)?\n(.*?)```",text,re.S)
    code=max(blocks,key=len).strip()+"\n" if blocks else text.strip()+"\n"
    return name,code

def write_file(name,code):
    global current,last_code
    path=os.path.join(WORK,name)
    if os.path.exists(path): undo_stack.append((path,open(path).read()))
    open(path,"w").write(code); current=path; last_code=code
    print(GREEN+f"✔ SAVE  {path}"+RESET)
    print(WHITE+f"lines {len(code.splitlines())}  chars {len(code)}"+RESET)

def generate(prompt):
    history.append(prompt)
    text=gemini(prompt)
    if text:
        name,code=extract(text); write_file(name,code)
        print(CYAN+"/run likhle chalbe, /show likhle code dekhabe"+RESET)

def run_current():
    if not current: print(RED+"Age ekta file banao"+RESET); return
    if current.endswith(".html"):
        subprocess.Popen([sys.executable,"-m","http.server","8000","--bind","127.0.0.1"],cwd=WORK,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)
        time.sleep(1)
        url="http://127.0.0.1:8000/"+os.path.basename(current)
        print(GREEN+"✔ RUN  "+url+RESET)
        if shutil.which("termux-open-url"): subprocess.run(["termux-open-url",url])
    elif current.endswith(".py"): subprocess.run([sys.executable,current])
    elif current.endswith(".sh"): subprocess.run(["bash",current])
    else: print(CYAN+current+RESET)

def main():
    banner()
    while True:
        try: line=input(RED+BOLD+"codex@termux"+RESET+DIM+f" ◆ {cfg.get('model')}"+RESET+"\n➜ ").strip()
        except (EOFError,KeyboardInterrupt): print(); break
        if not line: continue
        cmd=line.split()[0].lower(); arg=line[len(cmd):].strip()
        if cmd in ("/quit","/exit"): break
        elif cmd=="/key": ask_key()
        elif cmd=="/model":
            if arg: cfg["model"]=arg; save(cfg); print(GREEN+"Model: "+arg+RESET)
            else: print(cfg.get("model"))
        elif cmd=="/new": current=None; history.clear(); print(GREEN+"New session"+RESET)
        elif cmd=="/list":
            for f in sorted(os.listdir(WORK)): print("•",f)
        elif cmd=="/open":
            p=os.path.join(WORK,os.path.basename(arg))
            if os.path.exists(p): globals().__setitem__('current',p); print(GREEN+"Opened "+p+RESET)
            else: print(RED+"File nai"+RESET)
        elif cmd=="/show":
            if current and os.path.exists(current): print(open(current).read())
            else: print(RED+"File nai"+RESET)
        elif cmd=="/run": run_current()
        elif cmd=="/save": print(GREEN+("Saved "+current if current else "File nai")+RESET)
        elif cmd=="/undo":
            if undo_stack:
                p,old=undo_stack.pop(); open(p,"w").write(old); print(GREEN+"Undo done"+RESET)
            else: print(RED+"Undo nai"+RESET)
        elif cmd=="/stats":
            print(f"model {cfg.get('model')}\nfile {current}\nprompts {len(history)}")
        elif cmd=="/settings": print(json.dumps({k:('***' if k=='api_key' else v) for k,v in cfg.items()},indent=2))
        elif cmd in ("/edit","/fix"):
            if current and os.path.exists(current):
                old=open(current).read()
                generate(f"Edit this file. Request: {arg or 'fix all bugs'}\nKeep filename {os.path.basename(current)}.\n\n{old}")
            else: print(RED+"Age file banao/open koro"+RESET)
        elif cmd.startswith("/"): print(RED+"Unknown command"+RESET)
        else: generate(line)

if __name__=="__main__": main()
