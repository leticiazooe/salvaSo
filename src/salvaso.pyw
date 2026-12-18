import sys, os, ctypes, ctypes.wintypes as wt, queue, threading, time, io, shutil, logging
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from core import *

if sys.platform != "win32":
    raise SystemExit("SalvaSó funciona no Windows.")
from PIL import Image, ImageGrab, ImageTk, ImageDraw
import pystray
import winreg

APP_DIR.mkdir(parents=True,exist_ok=True)
logging.basicConfig(filename=APP_DIR/"SalvaSo.log",format="%(asctime)s %(levelname)s %(message)s",level=logging.INFO)
user32=ctypes.WinDLL("user32",use_last_error=True)
kernel32=ctypes.WinDLL("kernel32",use_last_error=True)
try:
    user32.SetProcessDpiAwarenessContext.argtypes=[ctypes.c_void_p]
    user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
except (AttributeError,OSError):
    try: ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except (AttributeError,OSError): pass
kernel32.CreateMutexW.argtypes=[ctypes.c_void_p,wt.BOOL,wt.LPCWSTR]
kernel32.CreateMutexW.restype=wt.HANDLE
kernel32.CloseHandle.argtypes=[wt.HANDLE]
mutex=kernel32.CreateMutexW(None,False,"Local\\SalvaSo_2026")
if not mutex or ctypes.get_last_error()==183:
    raise SystemExit("O SalvaSó já está aberto.")

class Hotkeys:
    def __init__(self, events):
        self.events=events; self.commands=queue.Queue()
        self.thread=threading.Thread(target=self.run,daemon=True); self.thread.start()
    def run(self):
        registered={}
        msg=wt.MSG()
        user32.PeekMessageW(ctypes.byref(msg),None,0,0,0)
        while True:
            try:
                cmd,payload,reply=self.commands.get_nowait()
            except queue.Empty: cmd=None
            if cmd=="stop":
                for i in registered: user32.UnregisterHotKey(None,i)
                return
            if cmd=="register":
                previous=registered.copy()
                for i in registered: user32.UnregisterHotKey(None,i)
                registered={}; error=None
                for i,value in enumerate(payload,1):
                    mods,key=parse_hotkey(value)
                    if user32.RegisterHotKey(None,i,mods|0x4000,key): registered[i]=value
                    else: error=f"Atalho indisponível: {value}. Pode estar reservado ou em uso."; break
                if error:
                    for i in registered: user32.UnregisterHotKey(None,i)
                    registered={}
                    for i,value in previous.items():
                        mods,key=parse_hotkey(value)
                        if user32.RegisterHotKey(None,i,mods|0x4000,key): registered[i]=value
                    if len(registered)!=len(previous):
                        error += " Nem todos os atalhos anteriores puderam ser restaurados."
                reply.put(error)
            while user32.PeekMessageW(ctypes.byref(msg),None,0,0,1):
                if msg.message==0x0312 and msg.wParam in registered:
                    self.events.put(("capture","temporary" if msg.wParam==1 else "permanent"))
            time.sleep(.015)
    def register(self,*values):
        reply=queue.Queue(); self.commands.put(("register",values,reply))
        try: return reply.get(timeout=3)
        except queue.Empty: return "Não foi possível registrar os atalhos."
    def stop(self):
        self.commands.put(("stop",None,None))

def copy_image(image, hwnd):
    stream=io.BytesIO(); image.convert("RGB").save(stream,"BMP")
    data=stream.getvalue()[14:]
    kernel32.GlobalAlloc.argtypes=[wt.UINT,ctypes.c_size_t]; kernel32.GlobalAlloc.restype=wt.HANDLE
    kernel32.GlobalLock.argtypes=[wt.HANDLE]; kernel32.GlobalLock.restype=ctypes.c_void_p
    kernel32.GlobalUnlock.argtypes=[wt.HANDLE]
    kernel32.GlobalFree.argtypes=[wt.HANDLE]; kernel32.GlobalFree.restype=wt.HANDLE
    user32.OpenClipboard.argtypes=[wt.HWND]
    user32.SetClipboardData.argtypes=[wt.UINT,wt.HANDLE]; user32.SetClipboardData.restype=wt.HANDLE
    h=kernel32.GlobalAlloc(0x0002,len(data))
    if not h: raise OSError("Sem memória para copiar imagem.")
    opened=False
    try:
        address=kernel32.GlobalLock(h)
        if not address: raise OSError("Não foi possível bloquear a memória.")
        ctypes.memmove(address,data,len(data)); kernel32.GlobalUnlock(h)
        for _ in range(12):
            if user32.OpenClipboard(hwnd): opened=True; break
            time.sleep(.025)
        if not opened: raise OSError("Área de transferência ocupada.")
        if not user32.EmptyClipboard(): raise OSError("Não foi possível acessar a área de transferência.")
        if not user32.SetClipboardData(8,h): raise OSError("Falha ao copiar imagem.")
        h=None
    finally:
        if opened: user32.CloseClipboard()
        if h: kernel32.GlobalFree(h)

def startup(enabled):
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER,r"Software\Microsoft\Windows\CurrentVersion\Run") as key:
        if enabled:
            exe=str(Path(sys.executable))
            winexe=Path(exe).with_name("pythonw.exe")
            if winexe.exists(): exe=str(winexe)
            winreg.SetValueEx(key,"SalvaSo",0,winreg.REG_SZ,f'"{exe}" "{Path(__file__).resolve()}"')
        else:
            try: winreg.DeleteValue(key,"SalvaSo")
            except FileNotFoundError: pass

class App:
    def __init__(self):
        self.root=tk.Tk(); self.root.withdraw()
        self.root.title("SalvaSó")
        self.config=load_config(); self.events=queue.Queue()
        self.hotkeys=Hotkeys(self.events); self.overlay=None; self.settings=None; self.busy=False
        self.style=ttk.Style(self.root); self.style.theme_use("clam")
        self.style.configure("TFrame",background="#F7F6EF")
        self.style.configure("TLabel",background="#F7F6EF",foreground="#102D35",font=("Segoe UI",10))
        self.style.configure("Title.TLabel",font=("Segoe UI",22,"bold"))
        self.style.configure("Muted.TLabel",foreground="#62767A",font=("Segoe UI",9))
        self.style.configure("TButton",font=("Segoe UI",10),padding=7)
        self.style.configure("TCheckbutton",background="#F7F6EF",font=("Segoe UI",10))
        self.style.configure("TRadiobutton",background="#F7F6EF",font=("Segoe UI",10))
        self.style.configure("Accent.TButton",background="#102D35",foreground="white")
        self.style.map("Accent.TButton",background=[("active","#26545E")])
        asset_dir=Path(__file__).resolve().parent.parent / "assets"
        icon=Image.open(asset_dir / "salvaso-icone-escuro.png").convert("RGBA")
        try: self.root.iconbitmap(default=str(asset_dir / "salvaso.ico"))
        except tk.TclError: logging.exception("Ícone da janela")
        def event(name,arg=None): return lambda *_: self.events.put((name,arg))
        self.tray=pystray.Icon("SalvaSó",icon,"SalvaSó",pystray.Menu(
            pystray.MenuItem("Configurações",event("settings"),default=True),
            pystray.MenuItem("Captura temporária",event("capture","temporary")),
            pystray.MenuItem("Captura definitiva",event("capture","permanent")),
            pystray.MenuItem("Salvar último temporário",event("promote")),
            pystray.MenuItem("Abrir temporários",event("open_temp")),
            pystray.MenuItem("Abrir pasta de prints",event("open_saved")),
            pystray.MenuItem("Limpar temporários",event("clear")),
            pystray.MenuItem("Sair",event("quit"))))
        self.tray.run_detached()
        self.error=self.hotkeys.register(self.config["temporary"],self.config["permanent"])
        if self.error:
            self.config.update(temporary="Ctrl+Alt+T",permanent="Ctrl+Alt+S")
            fallback=self.hotkeys.register(self.config["temporary"],self.config["permanent"])
            if not fallback: save_config(self.config); self.error += " Atalhos alternativos ativados."
            else: self.error += " "+fallback
        self.root.after(75,self.poll); self.root.after(100,self.maintenance)
        if self.error or not CONFIG_FILE.exists():
            self.root.after(200,self.show_settings)
        self.root.protocol("WM_DELETE_WINDOW",self.root.withdraw)
    def notify(self,text):
        try: self.tray.notify(text,"SalvaSó")
        except Exception: logging.exception("Notificação")
    def maintenance(self):
        cleanup(int(self.config["hours"]))
        self.root.after(60000,self.maintenance)
    def poll(self):
        try:
            while True:
                event,arg=self.events.get_nowait()
                try:
                    if event=="capture": self.capture(arg)
                    elif event=="settings": self.show_settings()
                    elif event in ("open_temp","open_saved"):
                        p=TEMP_DIR if event=="open_temp" else Path(self.config["folder"])
                        p.mkdir(parents=True,exist_ok=True); os.startfile(p)
                    elif event=="promote": self.promote()
                    elif event=="clear":
                        if messagebox.askyesno("SalvaSó","Excluir todos os prints temporários do SalvaSó?",parent=self.settings or self.root):
                            cleanup(0); self.notify("Temporários removidos.")
                    elif event=="quit":
                        self.hotkeys.stop(); self.tray.stop(); self.root.destroy(); return
                except Exception as e:
                    logging.exception("Operação"); self.notify(str(e))
        except queue.Empty: pass
        self.root.after(75,self.poll)
    def capture(self,kind):
        if self.busy: return
        self.busy=True
        self.root.after(130,lambda:self.begin_capture(kind))
    def begin_capture(self,kind):
        try:
            image=ImageGrab.grab(all_screens=True)
            if self.config["mode"]=="full": self.finish_capture(image,kind); return
            w,h=image.size
            left,top=user32.GetSystemMetrics(76),user32.GetSystemMetrics(77)
            ov=tk.Toplevel(self.root); self.overlay=ov; ov.overrideredirect(True); ov.attributes("-topmost",True)
            ov.geometry(f"{w}x{h}+0+0")
            canvas=tk.Canvas(ov,highlightthickness=0,cursor="crosshair",background="#151a1c")
            canvas.pack(fill="both",expand=True)
            dim=Image.blend(image.convert("RGB"),Image.new("RGB",(w,h),(0,0,0)),.30)
            photo=ImageTk.PhotoImage(dim); canvas.create_image(0,0,image=photo,anchor="nw"); canvas.photo=photo
            canvas.create_rectangle(12,12,410,50,fill="#1c292e",outline="")
            canvas.create_text(24,31,anchor="w",fill="white",font=("Segoe UI",11),
                text="Arraste para capturar • Esc para cancelar")
            start=None; rectangle=None; preview=None
            def down(e):
                nonlocal start,rectangle,preview
                start=(e.x,e.y)
                if rectangle: canvas.delete(rectangle)
                if preview: canvas.delete(preview); preview=None
                rectangle=canvas.create_rectangle(e.x,e.y,e.x,e.y,outline="#f0dfc6",width=2)
            def move(e):
                nonlocal preview
                if start is None: return
                coords=crop_box(start,(e.x,e.y),w,h)
                if preview: canvas.delete(preview); preview=None
                if coords:
                    canvas.selection=ImageTk.PhotoImage(image.crop(coords))
                    preview=canvas.create_image(coords[0],coords[1],anchor="nw",image=canvas.selection)
                    canvas.coords(rectangle,*coords); canvas.tag_raise(rectangle)
            def cancel(_=None):
                if self.overlay:
                    self.overlay.destroy(); self.overlay=None
                self.busy=False
            def up(e):
                if start is None: return
                coords=crop_box(start,(e.x,e.y),w,h)
                if not coords: return
                ov.destroy(); self.overlay=None
                self.finish_capture(image.crop(coords),kind)
            canvas.bind("<ButtonPress-1>",down); canvas.bind("<B1-Motion>",move); canvas.bind("<ButtonRelease-1>",up)
            ov.bind("<Escape>",cancel); ov.bind("<Button-3>",cancel)
            ov.update_idletasks()
            # Move to virtual desktop origin, including negative monitor coordinates.
            user32.SetWindowPos.argtypes=[wt.HWND,wt.HWND,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_int,wt.UINT]
            user32.GetParent.argtypes=[wt.HWND]
            user32.GetParent.restype=wt.HWND
            hwnd=user32.GetParent(ov.winfo_id()) or ov.winfo_id()
            user32.SetWindowPos(hwnd,ctypes.c_void_p(-1),left,top,w,h,0x0040)
            ov.lift(); ov.focus_force(); canvas.focus_set()
        except Exception as e:
            if self.overlay: self.overlay.destroy(); self.overlay=None
            self.busy=False; logging.exception("Captura"); self.notify(f"Falha ao capturar: {e}")
    def finish_capture(self,image,kind):
        try:
            folder=TEMP_DIR if kind=="temporary" else Path(self.config["folder"])
            target=new_path(folder,"temp_" if kind=="temporary" else "print_")
            image.save(target,"PNG")
            try:
                copy_image(image,self.root.winfo_id())
                status=" Copiado para Ctrl+V."
            except Exception:
                logging.exception("Clipboard"); status=" Não foi possível copiar; arquivo salvo."
            self.notify(("Temporário salvo." if kind=="temporary" else "Print definitivo salvo.")+status)
        except Exception as e:
            logging.exception("Salvar"); self.notify(f"Não foi possível salvar: {e}")
        finally: self.busy=False
    def promote(self):
        cleanup(int(self.config["hours"]))
        files=temp_files()
        if not files: self.notify("Nenhum print temporário disponível."); return
        dest=new_path(Path(self.config["folder"]),"print_")
        shutil.copyfile(files[0],dest); self.notify("Último temporário copiado para a pasta definitiva.")
    def show_settings(self):
        if self.settings and self.settings.winfo_exists():
            self.settings.deiconify(); self.settings.lift(); return
        win=tk.Toplevel(self.root); self.settings=win
        win.title("SalvaSó · Configurações"); win.configure(bg="#F7F6EF")
        win.resizable(True,False); win.minsize(510,420)
        frame=ttk.Frame(win,padding=25); frame.pack(fill="both",expand=True)
        frame.columnconfigure(1,weight=1)
        ttk.Label(frame,text="SalvaSó",style="Title.TLabel").grid(row=0,column=0,columnspan=3,sticky="w")
        ttk.Label(frame,text="Capture tudo. Guarde só o necessário.",style="Muted.TLabel").grid(row=1,column=0,columnspan=3,sticky="w",pady=(0,20))
        names={"temporary":"Print temporário","permanent":"Print definitivo","folder":"Pasta definitiva","hours":"Expirar após (horas)"}
        fields={}
        for row,(key,label) in enumerate(names.items(),2):
            ttk.Label(frame,text=label).grid(row=row,column=0,sticky="w",padx=(0,12),pady=6)
            v=tk.StringVar(value=str(self.config[key])); fields[key]=v
            ttk.Entry(frame,textvariable=v,width=30).grid(row=row,column=1,columnspan=1 if key=="folder" else 2,sticky="ew",pady=6)
            if key=="folder":
                def browse():
                    dest=filedialog.askdirectory(parent=win,initialdir=fields["folder"].get())
                    if dest: fields["folder"].set(dest)
                ttk.Button(frame,text="…",width=3,command=browse).grid(row=row,column=2,padx=(5,0))
        mode=tk.StringVar(value=self.config["mode"])
        row=ttk.Frame(frame); row.grid(row=6,column=1,columnspan=2,sticky="w",pady=8)
        ttk.Label(frame,text="Tipo de captura").grid(row=6,column=0,sticky="w")
        ttk.Radiobutton(row,text="Área",variable=mode,value="region").pack(side="left")
        ttk.Radiobutton(row,text="Tela inteira",variable=mode,value="full").pack(side="left",padx=8)
        boot=tk.BooleanVar(value=self.config["startup"])
        ttk.Checkbutton(frame,text="Iniciar automaticamente com o Windows",variable=boot).grid(row=7,column=0,columnspan=3,sticky="w",pady=9)
        message=tk.StringVar(value=self.error or "Win+Shift+S é reservado pela ferramenta do Windows.")
        ttk.Label(frame,textvariable=message,wraplength=465,style="Muted.TLabel").grid(row=8,column=0,columnspan=3,sticky="w",pady=(3,12))
        actions=ttk.Frame(frame); actions.grid(row=9,column=0,columnspan=3,sticky="ew")
        def close():
            win.destroy(); self.settings=None
        def apply():
            old=self.config.copy()
            try:
                fresh={k:v.get().strip() for k,v in fields.items()}
                fresh.update(hours=int(fresh["hours"]),mode=mode.get(),startup=boot.get())
                validate(fresh); Path(fresh["folder"]).mkdir(parents=True,exist_ok=True)
                error=self.hotkeys.register(fresh["temporary"],fresh["permanent"])
                if error: message.set(error); return
                try:
                    startup(fresh["startup"]); save_config(fresh)
                except Exception:
                    self.hotkeys.register(old["temporary"],old["permanent"])
                    try: startup(old["startup"])
                    except Exception: pass
                    raise
                self.config=fresh; self.error=None; cleanup(int(fresh["hours"])); close(); self.notify("Configurações salvas.")
            except Exception as e: message.set(str(e))
        ttk.Button(actions,text="Fechar",command=close).pack(side="right")
        ttk.Button(actions,text="Salvar configurações",style="Accent.TButton",command=apply).pack(side="right",padx=8)
        win.protocol("WM_DELETE_WINDOW",close)
        win.update_idletasks(); win.lift(); win.focus_force()
    def run(self):
        self.root.mainloop()

if __name__=="__main__":
    try: App().run()
    except Exception:
        logging.exception("Falha fatal")
        try: messagebox.showerror("SalvaSó","Não foi possível iniciar. Consulte SalvaSo.log em %LOCALAPPDATA%\\SalvaSo.")
        except Exception: pass
    finally: kernel32.CloseHandle(mutex)
