import subprocess
import time
import os
import time
import signal
import configparser


git_url=None
project_dir=None #"/Users/kl/Volvo-API-playground" #None

process=None
started=False
timeout=10
# TODO: exception for config files for safety and pull safety warnings handling
# and the pull stuff
ExceptionFiles=[".auto-deploy","auto-deploy.config"]

def date():
    return time.strftime("%Y-%m-%d %H:%M:%S")

def command(cmd, capture_output=True, text=True, check=True):
        res = subprocess.run(
        cmd.split(),
        capture_output=capture_output,
        text=text,
        check=check,
    )
        return res

def start_program():
    global process,started
    res = subprocess.Popen(
        ["uv", "run","uvicorn","main:app","--host","0.0.0.0","--port","8000"],
        cwd=project_dir,
        # stdout=subprocess.PIPE,
        # stderr=subprocess.STDOUT,
        start_new_session=True,
        text=True,
    )
    process = res
    started=True
    print(f"\033[43m\033[32m{date()}\033[90m Program started\033[0m")

    
def Kill_program():
    if process is not None:
        try:
            sysProc=os.getpgid(process.pid)
            os.killpg(sysProc, signal.SIGTERM)
            process.wait(timeout=timeout)
        except ProcessLookupError:
            print("DEBBUG: Process not found")
        except subprocess.TimeoutExpired:
            print("DEBBUG: Process did not terminate in time, killing it")
            os.killpg(sysProc, signal.SIGKILL)
            process.wait()

def restart_program():
    kill_program()
    start_program()
    

def pull():
    # WIP
    try:
        res = command("git pull origin main")
        print(res.stdout)
    except Exception as e:
        print(f"An error occurred while pulling: {e}")
        return 1
 
def checkForUpdates():
    # git fetch origin
    command("git fetch origin")
    # res = subprocess.run(
    #     ["git","fetch","origin"],
    #     capture_output=True,
    #     text=True,
    #     check=True,
    # ) 
    res = command("git rev-list --left-right --count HEAD...@{u}")
    #TODO: ADD DATES :(
    if res.stdout.count("0")==2:
        print(f"\033[43m\033[32m{date()}\033[90m Updtodate\033[0m")
    else:
        print(f"\033[43m\033[31m{date()}\033[90m Update available\033[0m")
        pull()
        restart_program()
        
    # res = subprocess.run(
    #     ["git","status"],
    #     capture_output=True,
    #     text=True,
    #     check=True,
    # )
    print(res.stdout)

try:
    command("git version")
    print("\033[32m[X]\033[90m Git found\033[0m")
except FileNotFoundError:
    print("Git executable not found in PATH.")
except Exception as e:
    print(f"An error occurred while checking for Git: {e}")
    
# loading config

# git information
#git remote -v
res = command("git remote -v")
print(res.stdout)

for line in res.stdout.splitlines():
    parts = line.split()
    if len(parts) == 3 and parts[0] == "origin" and parts[2] == "(fetch)":
        fetch_url = parts[1]
        git_url = fetch_url
        break
    
def configSet(config):
    global project_dir,git_url,ExceptionFiles
    project_dir = config.get("DEFAULT", "project_dir", fallback=".")
    git_url = config.get("DEFAULT", "git_url", fallback=git_url)
    ExceptionFiles+=config.get("DEFAULT", "ExceptionFiles", fallback="").split(",")
    
# .auto-deploy
if os.path.exists("project_dir/.auto-deploy"):
    config = configparser.ConfigParser()
    config.read("project_dir/.auto-deploy")
    configSet(config)
    
    
# auto-deply.config
if os.path.exists("./auto-deploy.config"):
    config = configparser.ConfigParser()
    config.read("./auto-deploy.config")
    configSet(config)


while True:
    
    checkForUpdates()
    if not started:
        start_program()
    time.sleep(60)
except KeyboardInterrupt:
    print("menu:")
    print("1. Restart program")
    print("2. Kill program")
    print("3. Check for updates")
    print("4. Exit")
    u=int(input("Enter your choice: "))
    if u==1:
        restart_program()
    elif u==2:
        kill_program()
    elif u==3: