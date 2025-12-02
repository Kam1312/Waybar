#!/usr/bin/env python3
import customtkinter as ctk
import json
import os
import subprocess
import time

# --- CHEMINS ---
HOME = os.path.expanduser("~")
DOCK_FILE = os.path.join(HOME, ".config/waybar/dock.jsonc")
TOP_CONFIG = os.path.join(HOME, ".config/waybar/config.jsonc")
STYLE_FILE = os.path.join(HOME, ".config/waybar/style.css")

# --- BIBLIOTHÈQUE ---
APPS = {
    "Menu Arch": {"icon": "", "cmd": "rofi -show drun"},
    "Firefox": {"icon": "", "cmd": "firefox"},
    "Kitty": {"icon": "", "cmd": "kitty"},
    "Fichiers": {"icon": "", "cmd": "thunar"},
    "Discord": {"icon": "", "cmd": "discord"},
    "Code": {"icon": "", "cmd": "code"},
    "Gimp": {"icon": "", "cmd": "gimp"},
    "Steam": {"icon": "", "cmd": "steam"},
    "Paramètres": {"icon": "", "cmd": "nwg-look"},
    "Obsidian": {"icon": "", "cmd": "obsidian"},
    "VLC": {"icon": "嗢", "cmd": "vlc"},
}

class DockApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Pink Dock Manager")
        self.geometry("900x600")
        ctk.set_appearance_mode("Dark")
        self.pink = "#f5c2e7"

        # Layout
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0)
        self.grid_columnconfigure(2, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # GAUCHE
        self.frame_l = ctk.CTkFrame(self)
        self.frame_l.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        ctk.CTkLabel(self.frame_l, text="Bibliothèque", text_color=self.pink, font=("Arial", 16, "bold")).pack(pady=10)
        self.scroll_l = ctk.CTkScrollableFrame(self.frame_l)
        self.scroll_l.pack(fill="both", expand=True, padx=5, pady=5)

        for name, data in APPS.items():
            ctk.CTkButton(self.scroll_l, text=f"{data['icon']}  {name}", 
                          fg_color="transparent", border_width=1, border_color=self.pink, anchor="w",
                          font=("JetBrainsMono Nerd Font", 14),
                          command=lambda n=name, d=data: self.add_item(n, d)).pack(fill="x", pady=2)

        # CENTRE
        ctk.CTkLabel(self, text="➔", font=("Arial", 30), text_color=self.pink).grid(row=0, column=1)

        # DROITE
        self.frame_r = ctk.CTkFrame(self)
        self.frame_r.grid(row=0, column=2, padx=10, pady=10, sticky="nsew")
        ctk.CTkLabel(self.frame_r, text="Dock Actuel", text_color=self.pink, font=("Arial", 16, "bold")).pack(pady=10)
        self.scroll_r = ctk.CTkScrollableFrame(self.frame_r)
        self.scroll_r.pack(fill="both", expand=True, padx=5, pady=5)

        # BAS
        self.btn_save = ctk.CTkButton(self, text="SAUVEGARDER & QUITTER", fg_color=self.pink, text_color="black", height=50,
                      font=("Arial", 14, "bold"), command=self.save)
        self.btn_save.grid(row=1, column=0, columnspan=3, padx=20, pady=20, sticky="ew")

        self.current_items = []
        self.load_existing()

    def load_existing(self):
        if os.path.exists(DOCK_FILE):
            try:
                with open(DOCK_FILE, 'r') as f:
                    data = json.load(f)
                    modules = data.get("modules-center", [])
                    for mod_id in modules:
                        if mod_id in data:
                            self.current_items.append({
                                "id": mod_id,
                                "icon": data[mod_id]["format"],
                                "cmd": data[mod_id]["on-click"],
                                "tooltip": data[mod_id]["tooltip-format"]
                            })
                self.refresh_list()
            except: pass

    def refresh_list(self):
        for w in self.scroll_r.winfo_children(): w.destroy()
        for idx, item in enumerate(self.current_items):
            f = ctk.CTkFrame(self.scroll_r, fg_color="transparent")
            f.pack(fill="x", pady=2)
            ctk.CTkLabel(f, text=f"{item['icon']}  {item['tooltip']}", font=("JetBrainsMono Nerd Font", 14)).pack(side="left", padx=10)
            ctk.CTkButton(f, text="X", width=30, fg_color="#ff5555", command=lambda i=idx: self.remove_item(i)).pack(side="right")

    def add_item(self, name, data):
        uid = f"custom/app_{len(self.current_items)}_{name}"
        self.current_items.append({"id": uid, "icon": data['icon'], "cmd": data['cmd'], "tooltip": name})
        self.refresh_list()

    def remove_item(self, index):
        del self.current_items[index]
        self.refresh_list()

    def save(self):
        self.btn_save.configure(text="Application en cours...", state="disabled")
        self.update()
        
        # 1. Générer le JSON
        config = {
            "name": "bottom",
            "layer": "top",
            "position": "bottom",
            "margin-bottom": 0,
            "modules-center": [i["id"] for i in self.current_items]
        }
        for item in self.current_items:
            config[item["id"]] = {
                "format": item["icon"],
                "on-click": item["cmd"],
                "tooltip": True,
                "tooltip-format": item["tooltip"]
            }

        try:
            with open(DOCK_FILE, 'w') as f:
                json.dump(config, f, indent=4)
            
            # 2. RELANCE PROPRE (KILL + START)
            subprocess.run(["killall", "waybar"], stderr=subprocess.DEVNULL)
            time.sleep(0.5) # Petite pause pour laisser le temps de fermer
            
            # Lancement upbar
            subprocess.Popen(["waybar", "-c", TOP_CONFIG])
            
            # Lancement dock (avec css)
            subprocess.Popen(["waybar", "-c", DOCK_FILE, "-s", STYLE_FILE])
            
            self.btn_save.configure(text="SAUVEGARDER & QUITTER", state="normal")
            print("Dock mis à jour avec succès.")
            
            self.destroy()

        except Exception as e:
            print(f"Erreur: {e}")
            self.btn_save.configure(text="ERREUR", fg_color="red")

if __name__ == "__main__":
    DockApp().mainloop()
