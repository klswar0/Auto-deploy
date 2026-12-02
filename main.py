import subprocess
import time

def command(cmd, capture_output=True, text=True, check=True):
        res = subprocess.run(
        cmd.split(),
        capture_output=capture_output,
        text=text,
        check=check,
    )
        return res
    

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
# .auto-deploy

# auto-deply.config


while True:
    
    # git fetch origin
    command("git fetch origin")
    # res = subprocess.run(
    #     ["git","fetch","origin"],
    #     capture_output=True,
    #     text=True,
    #     check=True,
    # ) 
    res = command("git status")
    # res = subprocess.run(
    #     ["git","status"],
    #     capture_output=True,
    #     text=True,
    #     check=True,
    # )
    print(res.stdout)
    time.sleep(60)