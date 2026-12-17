"""Week 17: shell string vs argument list, with harmless input."""
import subprocess

user_input = "hello; echo INJECTED"

print("shell=True:", flush=True)
subprocess.run("echo " + user_input, shell=True, check=True)
print("argument list:", flush=True)
subprocess.run(["echo", user_input], check=True)
