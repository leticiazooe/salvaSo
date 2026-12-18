from pathlib import Path
from datetime import datetime
import json, re, os, time, uuid

APP_DIR = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "SalvaSo"
TEMP_DIR = APP_DIR / "temporarios"
CONFIG_FILE = APP_DIR / "config.json"
DEFAULTS = {
    "temporary": "Ctrl+Alt+T",
    "permanent": "Ctrl+Alt+S",
    "folder": str(Path.home() / "Pictures" / "SalvaSo"),
    "hours": 24,
    "mode": "region",
    "startup": False,
}
MODS = {"ALT": 1, "CTRL": 2, "SHIFT": 4, "WIN": 8}
KEYS = {**{chr(i): i for i in range(65,91)}, **{str(i): 48+i for i in range(10)},
        **{f"F{i}": 111+i for i in range(1,25)}, "PRINTSCREEN": 44,
        "INSERT": 45, "HOME": 36, "END": 35, "PAGEUP": 33, "PAGEDOWN": 34}

def parse_hotkey(value):
    parts = [p.strip().upper() for p in value.split("+")]
    parts = [{"WINDOWS":"WIN","CONTROL":"CTRL","PRTSC":"PRINTSCREEN"}.get(p,p) for p in parts]
    if len(parts) < 2 or len(set(parts)) != len(parts) or parts[-1] not in KEYS:
        raise ValueError("Use um atalho como Win+Shift+T ou Ctrl+Alt+S.")
    if any(p not in MODS for p in parts[:-1]):
        raise ValueError("Modificadores válidos: Win, Ctrl, Alt e Shift.")
    if set(parts[:-1]) == {"SHIFT"}:
        raise ValueError("Inclua Ctrl, Alt ou Win no atalho.")
    return sum(MODS[p] for p in parts[:-1]), KEYS[parts[-1]]

def validate(c):
    a,b = parse_hotkey(c["temporary"]),parse_hotkey(c["permanent"])
    if a == b: raise ValueError("Escolha dois atalhos diferentes.")
    if not 1 <= int(c["hours"]) <= 720: raise ValueError("Prazo de 1 a 720 horas.")
    if c["mode"] not in ("region","full"): raise ValueError("Modo inválido.")
    if not str(c["folder"]).strip(): raise ValueError("Escolha uma pasta.")
    p = Path(c["folder"]).expanduser()
    if not p.is_absolute(): raise ValueError("Escolha uma pasta absoluta.")
    if p == TEMP_DIR or TEMP_DIR in p.parents: raise ValueError("Escolha uma pasta fora dos temporários.")
    return c

def load_config():
    try:
        data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        return validate({**DEFAULTS, **{k:v for k,v in data.items() if k in DEFAULTS}})
    except (OSError, ValueError, TypeError, AttributeError):
        return DEFAULTS.copy()

def save_config(c):
    APP_DIR.mkdir(parents=True, exist_ok=True)
    tmp = CONFIG_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(c, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(CONFIG_FILE)

def new_path(folder, prefix):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    return folder / (prefix + datetime.now().strftime("%Y-%m-%d_%H-%M-%S") + "_" + uuid.uuid4().hex[:8] + ".png")

def temp_files(folder=TEMP_DIR):
    folder = Path(folder)
    if not folder.exists(): return []
    # Apenas os próprios arquivos PNG do programa; nunca segue symlinks.
    files = []
    for p in folder.iterdir():
        if p.is_symlink() or not re.fullmatch(r"temp_\d{4}-\d{2}-\d{2}_\d{2}-\d{2}-\d{2}_[0-9a-f]{8}\.png",p.name):
            continue
        try:
            if p.is_file(): files.append((p.stat().st_mtime,p))
        except OSError: pass
    return [p for _,p in sorted(files,reverse=True)]

def cleanup(hours, folder=TEMP_DIR, now=None):
    cutoff = (time.time() if now is None else now) - 3600*hours
    removed=0
    for p in temp_files(folder):
        try:
            if p.stat().st_mtime <= cutoff:
                p.unlink(); removed += 1
        except OSError: pass
    return removed

def crop_box(a,b,width,height):
    x1,x2=sorted((int(a[0]),int(b[0])))
    y1,y2=sorted((int(a[1]),int(b[1])))
    box=(max(0,min(width,x1)),max(0,min(height,y1)),max(0,min(width,x2)),max(0,min(height,y2)))
    return box if box[2]-box[0]>=3 and box[3]-box[1]>=3 else None
