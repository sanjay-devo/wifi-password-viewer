import json
import re
import subprocess

DATA_FILE = "data.json"


def load_data():
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
            if isinstance(data, dict):
                return data
    except (FileNotFoundError, json.JSONDecodeError):
        pass

    return {"latest": None, "history": []}


def save_data(device_name, password):
    data = load_data()
    latest = {"device_name": device_name, "password": password}
    data["latest"] = latest

    history = data.get("history", [])
    updated_history = []
    replaced = False

    for item in history:
        if item.get("device_name") == device_name:
            updated_history.append(latest)
            replaced = True
        else:
            updated_history.append(item)

    if not replaced:
        updated_history.append(latest)

    data["history"] = updated_history

    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)
        file.write("\n")


profiles = subprocess.check_output(
    "netsh wlan show profiles",
    shell=True,
    text=True,
    errors="ignore",
)

names = [
    line.split(":", 1)[1].strip()
    for line in profiles.splitlines()
    if "All User Profile" in line
]

if not names:
    print("No WiFi profiles found.")
    raise SystemExit

for i, n in enumerate(names, 1):
    print(f"[{i}] {n}")

ch = int(input("\nChoose WiFi number: "))
if ch < 1 or ch > len(names):
    print("Invalid WiFi number selected.")
    raise SystemExit

wifi = names[ch - 1]

result = subprocess.check_output(
    f'netsh wlan show profile "{wifi}" key=clear',
    shell=True,
    text=True,
    errors="ignore",
)

print("\n" + result)

device_match = re.search(r"SSID name\s*:\s*(.+)", result, re.IGNORECASE)
device_name = device_match.group(1).strip().strip('"') if device_match else wifi.strip('"')

password_match = re.search(r"Key Content\s*:\s*(.+)", result, re.IGNORECASE)
password = password_match.group(1).strip() if password_match else "Not found"

save_data(device_name, password)
print(f"\nSaved WiFi details to {DATA_FILE}")
print(json.dumps({"device_name": device_name, "password": password}, indent=2, ensure_ascii=False))