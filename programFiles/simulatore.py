import json
import random
import tkinter as tk
from tkinter import messagebox, ttk
from PIL import Image, ImageTk
import os
import sys

# --- CONFIGURAZIONE ESTETICA AD ALTO CONTRASTO ---
COLORS = {
    "bg": "#F1F5F9",          
    "card": "#FFFFFF",        
    "primary": "#1E40AF",      
    "primary_light": "#DBEAFE",
    "primary_hover": "#1E3A8A",
    "secondary": "#475569",    
    "accent": "#D97706",      
    "success": "#059669",      
    "danger": "#DC2626",       
    "text": "#0F172A",         
    "border": "#94A3B8"        
}

# --- LOGICA PERCORSI DEFINITIVA PER .EXE E .PY ---
if getattr(sys, 'frozen', False):
    # Se è un EXE, BASE_DIR è la cartella dove si trova l'eseguibile
    BASE_DIR = os.path.dirname(sys.executable)
else:
    # Se è uno SCRIPT .PY, risaliamo da programFiles alla radice
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ASSETS_DIR = os.path.join(BASE_DIR, "assets")
QUESTIONS_DIR = os.path.join(ASSETS_DIR, "questions")
IMAGES_DIR = os.path.join(ASSETS_DIR, "images")
ICON_PATH = os.path.join(ASSETS_DIR, "other", "icon.ico")

NUM_DOMANDE_TEST = 12
TEMPO_LIMITE_SECONDI = 20 * 60

class SimulatoreEsame:
    def __init__(self, root):
        self.root = root
        self.root.title("Simulatore Sistemi Operativi 2026")
        self.root.state('zoomed') 
        self.root.configure(bg=COLORS["bg"])
        
        # Controllo integrità cartelle
        if not os.path.exists(QUESTIONS_DIR):
            messagebox.showerror("Errore di Sistema", 
                f"CARTELLE NON TROVATE!\nAssicurati che l'eseguibile sia dentro la cartella principale accanto ad 'assets'.\n\nPercorso cercato:\n{QUESTIONS_DIR}")
            self.root.destroy()
            return

        if os.path.exists(ICON_PATH):
            try:
                self.root.iconbitmap(ICON_PATH)
            except:
                pass

        self.voto_finale = 0.0
        self.current_font_size = 18
        self.reset_dati()
        self.schermata_iniziale()

    def reset_dati(self):
        self.domande = []
        self.indice_corrente = 0
        self.tempo_rimanente = TEMPO_LIMITE_SECONDI
        self.risposte_salvate = [[] for _ in range(NUM_DOMANDE_TEST)]
        self.contrassegnate = [False] * NUM_DOMANDE_TEST
        self.modalita_revisione = False
        self.timer_attivo = False
        self.option_frames = [] 

    def change_zoom(self, delta):
        self.current_font_size = max(12, min(40, self.current_font_size + delta))
        self.mostra_domanda()

    def clear_screen(self):
        for w in self.root.winfo_children():
            w.destroy()

    def schermata_iniziale(self):
        self.clear_screen()
        self.reset_dati()
        container = tk.Frame(self.root, bg=COLORS["bg"])
        container.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(container, text="Sistemi Operativi", font=("Segoe UI", 42, "bold"), 
                 fg=COLORS["text"], bg=COLORS["bg"]).pack(pady=(0, 10))
        tk.Label(container, text="Simulatore d'Esame Professionale", 
                 font=("Segoe UI", 14, "bold"), fg=COLORS["secondary"], bg=COLORS["bg"]).pack(pady=(0, 50))

        self.btn_main(container, "MODULO LABORATORIO", COLORS["primary"], lambda: self.avvia_test("LAB")).pack(pady=10)
        self.btn_main(container, "MODULO TEORIA", "#334155", lambda: self.avvia_test("TEO")).pack(pady=10)

    def btn_main(self, parent, text, color, command):
        btn = tk.Button(parent, text=text, command=command, font=("Segoe UI", 12, "bold"),
                        fg="white", bg=color, cursor="hand2", bd=0, width=35, height=2)
        btn.bind("<Enter>", lambda e: btn.configure(bg=COLORS["primary_hover"]))
        btn.bind("<Leave>", lambda e: btn.configure(bg=color))
        return btn

    def setup_layout_fissi(self):
        self.clear_screen()
        self.header = tk.Frame(self.root, bg=COLORS["card"], height=70, bd=0, highlightbackground=COLORS["border"], highlightthickness=1)
        self.header.pack(side="top", fill="x")
        self.header.pack_propagate(False)

        testo_sess = "TEORIA" if self.modulo_scelto == "TEO" else "LABORATORIO"
        tk.Label(self.header, text=f"SESSIONE: {testo_sess}", font=("Segoe UI", 14, "bold"), 
                 bg=COLORS["card"], fg=COLORS["primary"]).pack(side="left", padx=30)
        
        self.lbl_timer = tk.Label(self.header, font=("Consolas", 24, "bold"), fg=COLORS["danger"], bg=COLORS["card"])
        self.lbl_timer.pack(side="right", padx=30)

        self.nav_bottom = tk.Frame(self.root, bg=COLORS["card"], height=100, highlightbackground=COLORS["border"], highlightthickness=1)
        self.nav_bottom.pack(side="bottom", fill="x")
        self.nav_bottom.pack_propagate(False)
        self.btn_prev = tk.Button(self.nav_bottom, text="⬅ INDIETRO", command=self.prev_q, bd=0, 
                                  bg=COLORS["bg"], fg=COLORS["text"], font=("Segoe UI", 11, "bold"), width=15)
        self.btn_prev.pack(side="left", padx=50, pady=25)
        self.btn_next = tk.Button(self.nav_bottom, text="AVANTI ➡", command=self.next_q, bd=0,
                                  bg=COLORS["primary"], fg="white", font=("Segoe UI", 11, "bold"), width=15)
        self.btn_next.pack(side="right", padx=50, pady=25)

        self.side_panel = tk.Frame(self.root, width=280, bg=COLORS["card"], padx=10, highlightbackground=COLORS["border"], highlightthickness=1)
        self.side_panel.pack(side="right", fill="y")
        
        tk.Label(self.side_panel, text="DIMENSIONE TESTO", font=("Segoe UI", 9, "bold"), 
                 bg=COLORS["card"], fg=COLORS["secondary"]).pack(pady=(20, 5))
        zf = tk.Frame(self.side_panel, bg=COLORS["card"])
        zf.pack(pady=5)
        tk.Button(zf, text=" 🔍- ", command=lambda: self.change_zoom(-2), font=("Segoe UI", 10, "bold"), bg=COLORS["bg"], bd=1, width=5).pack(side="left", padx=5)
        tk.Button(zf, text=" 🔍+ ", command=lambda: self.change_zoom(2), font=("Segoe UI", 10, "bold"), bg=COLORS["bg"], bd=1, width=5).pack(side="left", padx=5)

        if not self.modalita_revisione:
            self.btn_flag = tk.Button(self.side_panel, text="🚩 CONTRASSEGNA", command=self.toggle_flag, 
                                      bg=COLORS["bg"], fg=COLORS["text"], bd=1, font=("Segoe UI", 10, "bold"), cursor="hand2")
            self.btn_flag.pack(pady=10, fill="x", padx=20)

        if self.modalita_revisione:
            v_frame = tk.Frame(self.side_panel, bg=COLORS["primary_light"], pady=15, padx=10)
            v_frame.pack(fill="x", pady=(10, 0))
            tk.Label(v_frame, text="PUNTEGGIO TOTALE", font=("Segoe UI", 10, "bold"), bg=COLORS["primary_light"], fg=COLORS["primary"]).pack()
            tk.Label(v_frame, text=f"{self.voto_finale:.2f}", font=("Segoe UI", 24, "bold"), bg=COLORS["primary_light"], fg=COLORS["primary"]).pack()

        tk.Label(self.side_panel, text="STATO AVANZAMENTO", font=("Segoe UI", 10, "bold"), 
                 bg=COLORS["card"], fg=COLORS["text"]).pack(pady=(20, 10))
        
        self.grid_nav = tk.Frame(self.side_panel, bg=COLORS["card"])
        self.grid_nav.pack()
        self.btn_numeri = []
        for i in range(NUM_DOMANDE_TEST):
            btn = tk.Button(self.grid_nav, text=str(i+1), width=4, height=2, font=("Segoe UI", 9, "bold"),
                            command=lambda idx=i: self.salta_a(idx), bd=1, relief="flat")
            btn.grid(row=i//3, column=i%3, padx=4, pady=4)
            self.btn_numeri.append(btn)

        txt_term = "TERMINA REVISIONE" if self.modalita_revisione else "TERMINA PROVA"
        cmd_term = self.schermata_iniziale if self.modalita_revisione else self.conferma_fine
        self.btn_exit_side = tk.Button(self.side_panel, text=txt_term, command=cmd_term, 
                                       bg=COLORS["danger"] if not self.modalita_revisione else COLORS["secondary"], 
                                       fg="white", font=("Segoe UI", 10, "bold"), bd=0, cursor="hand2")
        self.btn_exit_side.pack(pady=30, fill="x", padx=20, ipady=10)

        self.main_container = tk.Frame(self.root, bg=COLORS["bg"])
        self.main_container.pack(side="left", fill="both", expand=True)
        self.canvas = tk.Canvas(self.main_container, bg=COLORS["bg"], highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self.main_container, orient="vertical", command=self.canvas.yview)
        self.scroll_content = tk.Frame(self.canvas, bg=COLORS["bg"])
        self.scroll_window = self.canvas.create_window((0, 0), window=self.scroll_content, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True, padx=40)
        self.scroll_content.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfig(self.scroll_window, width=e.width))

        self.mostra_domanda()

    def mostra_domanda(self):
        for w in self.scroll_content.winfo_children():
            w.destroy()
        self.option_frames = []
        q = self.domande[self.indice_corrente]
        
        for i, b in enumerate(self.btn_numeri):
            if i == self.indice_corrente: b.config(bg=COLORS["primary"], fg="white")
            elif self.contrassegnate[i]: b.config(bg=COLORS["accent"], fg="white")
            elif self.risposte_salvate[i]: b.config(bg=COLORS["success"], fg="white")
            else: b.config(bg="#CBD5E1", fg=COLORS["text"])

        self.btn_prev.config(state="disabled" if self.indice_corrente == 0 else "normal")
        self.btn_next.config(text="FINE REVISIONE" if self.modalita_revisione and self.indice_corrente == NUM_DOMANDE_TEST-1 else "AVANTI ➡")

        card = tk.Frame(self.scroll_content, bg=COLORS["card"], padx=40, pady=40, bd=1, highlightbackground=COLORS["border"], highlightthickness=1)
        card.pack(fill="x", pady=40)

        ti = tk.Frame(card, bg=COLORS["card"])
        ti.pack(fill="x")
        tk.Label(ti, text=f"DOMANDA {self.indice_corrente+1} / {NUM_DOMANDE_TEST}", font=("Segoe UI", 10, "bold"), fg=COLORS["primary"], bg=COLORS["card"]).pack(side="left")
        
        if self.modalita_revisione:
            p = self.calcola_punti(self.risposte_salvate[self.indice_corrente], q['soluzioni'], q.get('tipologia'))
            tk.Label(ti, text=f"Punti: {p}", font=("Segoe UI", 10, "bold"), fg=COLORS["success"] if p>0 else COLORS["danger"], bg=COLORS["card"]).pack(side="right")

        txt_d = tk.Text(card, font=("Segoe UI", self.current_font_size, "bold"), fg=COLORS["text"], bg=COLORS["card"], bd=0, wrap="word", height=4)
        txt_d.insert("1.0", q['domanda'])
        txt_d.config(state="disabled")
        txt_d.pack(fill="x", pady=(10, 20))

        if q.get('img'):
            path = os.path.join(IMAGES_DIR, q['img'])
            if os.path.exists(path):
                img = Image.open(path)
                img.thumbnail((700, 500))
                ph = ImageTk.PhotoImage(img)
                l = tk.Label(card, image=ph, bg=COLORS["card"])
                l.image = ph
                l.pack(pady=20, anchor="w")

        if q.get('tipologia') == 'aperta':
            ut = self.risposte_salvate[self.indice_corrente][0] if self.risposte_salvate[self.indice_corrente] else ""
            
            is_correct = False
            if self.modalita_revisione:
                is_correct = ut.lower().replace(',','.') in [str(s).lower().replace(',','.') for s in q['soluzioni']]
            
            b_col = COLORS["border"]
            if self.modalita_revisione:
                b_col = COLORS["success"] if is_correct else COLORS["danger"]
                
            self.entry_field = tk.Entry(card, font=("Segoe UI", self.current_font_size), bg=COLORS["bg"], bd=2, highlightthickness=2, highlightbackground=b_col)
            self.entry_field.pack(fill="x", pady=10, ipady=10)
            self.entry_field.insert(0, ut)
            
            if self.modalita_revisione:
                self.entry_field.config(state="disabled")
                if not is_correct:
                    tk.Label(card, text=f"Tua risposta: {ut if ut else '[Vuota]'}", font=("Segoe UI", 11, "italic"), fg=COLORS["danger"], bg=COLORS["card"]).pack(anchor="w")
                    tk.Label(card, text=f"Soluzione: {', '.join(map(str, q['soluzioni']))}", font=("Segoe UI", 12, "bold"), fg=COLORS["success"], bg=COLORS["card"]).pack(anchor="w")
                else:
                    tk.Label(card, text="✓ Risposta corretta", font=("Segoe UI", 11, "bold"), fg=COLORS["success"], bg=COLORS["card"]).pack(anchor="w")
        else:
            self.check_vars = []
            for o in q['opzioni']:
                is_sel = o in self.risposte_salvate[self.indice_corrente]
                var = tk.BooleanVar(value=is_sel)
                self.check_vars.append((o, var))
                self.crea_opzione_grafica(card, o, var)

    def crea_opzione_grafica(self, parent, testo, var):
        c_bg, c_bd = COLORS["card"], COLORS["border"]
        if self.modalita_revisione:
            if testo in self.domande[self.indice_corrente]['soluzioni']:
                c_bg, c_bd = "#D1FAE5", COLORS["success"]
            elif var.get():
                c_bg, c_bd = "#FEE2E2", COLORS["danger"]
        elif var.get():
            c_bg, c_bd = COLORS["primary_light"], COLORS["primary"]

        f = tk.Frame(parent, bg=c_bg, highlightbackground=c_bd, highlightthickness=2, padx=15, pady=12)
        f.pack(fill="x", pady=6)
        self.option_frames.append((f, var, testo))
        
        lbl = tk.Text(f, font=("Segoe UI", self.current_font_size-4), bg=c_bg, fg=COLORS["text"], bd=0, wrap="word", height=2, cursor="arrow")
        lbl.insert("1.0", testo)
        lbl.config(state="disabled")
        lbl.pack(side="left", fill="x", expand=True)
        
        if self.modalita_revisione and var.get():
            tk.Label(f, text="TUA RISPOSTA", font=("Segoe UI", 8, "bold"), bg=c_bg).pack(side="right")

        def toggle(e=None):
            if self.modalita_revisione or lbl.tag_ranges("sel"):
                return 
            var.set(not var.get())
            self.salva_stato()
            self.aggiorna_colori_opzioni()
            
        f.bind("<Button-1>", toggle)
        lbl.bind("<ButtonRelease-1>", toggle)

    def aggiorna_colori_opzioni(self):
        for f, var, t in self.option_frames:
            bg = COLORS["primary_light"] if var.get() else COLORS["card"]
            bd = COLORS["primary"] if var.get() else COLORS["border"]
            f.config(bg=bg, highlightbackground=bd)
            for child in f.winfo_children():
                if isinstance(child, tk.Text):
                    child.config(bg=bg)

    def salva_stato(self):
        if self.modalita_revisione:
            return
        if hasattr(self, 'entry_field') and self.entry_field.winfo_exists():
            val = self.entry_field.get().strip()
            self.risposte_salvate[self.indice_corrente] = [val] if val else []
        elif hasattr(self, 'check_vars'):
            self.risposte_salvate[self.indice_corrente] = [o for o, v in self.check_vars if v.get()]

    def salta_a(self, idx):
        self.salva_stato()
        self.indice_corrente = idx
        self.mostra_domanda()
        self.canvas.yview_moveto(0)

    def next_q(self):
        self.salva_stato()
        if self.indice_corrente < NUM_DOMANDE_TEST - 1:
            self.indice_corrente += 1
            self.mostra_domanda()
            self.canvas.yview_moveto(0)
        elif not self.modalita_revisione:
            self.conferma_fine()
        else:
            self.schermata_iniziale()

    def prev_q(self): 
        if self.indice_corrente > 0:
            self.salva_stato()
            self.indice_corrente -= 1
            self.mostra_domanda()
            self.canvas.yview_moveto(0)

    def conferma_fine(self):
        if messagebox.askyesno("Concludi", "Terminare la prova?"):
            self.timer_attivo = False
            self.calcola_risultato()
            self.mostra_risultati()

    def calcola_risultato(self):
        p = sum(self.calcola_punti(self.risposte_salvate[i], self.domande[i]['soluzioni'], self.domande[i].get('tipologia')) for i in range(NUM_DOMANDE_TEST))
        self.voto_finale = (p * 15 / 12) if self.modulo_scelto == "TEO" else (p * 10 / 12)

    def mostra_risultati(self):
        self.clear_screen()
        c = tk.Frame(self.root, bg=COLORS["bg"])
        c.place(relx=0.5, rely=0.5, anchor="center")
        v_col = COLORS["success"] if self.voto_finale >= (9 if self.modulo_scelto == "TEO" else 6) else COLORS["danger"]
        tk.Label(c, text="Esito Simulazione", font=("Segoe UI", 20), bg=COLORS["bg"]).pack()
        tk.Label(c, text=f"{self.voto_finale:.2f}", font=("Segoe UI", 100, "bold"), fg=v_col, bg=COLORS["bg"]).pack()
        bf = tk.Frame(c, bg=COLORS["bg"])
        bf.pack(pady=20)
        tk.Button(bf, text="REVISIONA", command=self.avvia_revisione, bg=COLORS["primary"], fg="white", font=("Segoe UI", 12, "bold"), padx=20, pady=15, bd=0).pack(side="left", padx=10)
        tk.Button(bf, text="MENU", command=self.schermata_iniziale, bg=COLORS["secondary"], fg="white", font=("Segoe UI", 12, "bold"), padx=20, pady=15, bd=0).pack(side="left", padx=10)

    def avvia_revisione(self):
        self.modalita_revisione = True
        self.indice_corrente = 0
        self.setup_layout_fissi()
        self.lbl_timer.config(text="REVISIONE")

    def calcola_punti(self, u, c, t):
        if not u:
            return 0.0
        if t == 'aperta':
            return 1.0 if u[0].lower().replace(',','.') in [str(x).lower().replace(',','.') for x in c] else -0.25
        return len(set(u)) / len(set(c)) if set(u).issubset(set(c)) else -0.25

    def aggiorna_timer(self):
        if self.timer_attivo and self.tempo_rimanente > 0:
            m, s = divmod(self.tempo_rimanente, 60)
            self.lbl_timer.config(text=f"{m:02d}:{s:02d}")
            self.tempo_rimanente -= 1
            self.root.after(1000, self.aggiorna_timer)
        elif self.timer_attivo:
            self.conferma_fine()

    def avvia_test(self, tipo):
        if self.carica_dati(tipo):
            self.modulo_scelto = tipo
            self.timer_attivo = True
            self.setup_layout_fissi()
            self.aggiorna_timer()

    def carica_dati(self, tipo):
        f_list = ['domande_parziale_1_LABORATORIO.json', 'domande_parziale_2_LABORATORIO.json'] if tipo == "LAB" else ['domande_parziale_1_TEORIA.json', 'domande_parziale_2_TEORIA.json']
        data = []
        for fn in f_list:
            p = os.path.join(QUESTIONS_DIR, fn)
            if os.path.exists(p):
                with open(p, 'r', encoding='utf-8') as f:
                    data.extend(json.load(f))
        if len(data) < NUM_DOMANDE_TEST:
            return False
        self.domande = random.sample(data, NUM_DOMANDE_TEST)
        return True

    def toggle_flag(self):
        self.contrassegnate[self.indice_corrente] = not self.contrassegnate[self.indice_corrente]
        self.mostra_domanda()

if __name__ == "__main__":
    root = tk.Tk()
    app = SimulatoreEsame(root)
    root.mainloop()