# -*- coding: utf-8 -*-
"""MC studio — магазин услуг с живым пиксельным фоном."""
import os
import random
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

from shop_db import DB, ShopError, parse_price

BG, PANEL, FIELD = "#030605", "#07140f", "#0b1b14"
GREEN, TXT = "#2dffb0", "#d9fff0"
BTN, BTN_H = "#0f3d2c", "#17c48a"
FONT = ("Consolas", 11)
LETTER_M = ["X...X", "XX.XX", "X.X.X", "X...X", "X...X"]
LETTER_C = ["XXXX", "X...", "X...", "X...", "XXXX"]


def data_dir():
    base = os.environ.get("APPDATA") or os.path.expanduser("~")
    path = os.path.join(base, "MCStudio")
    os.makedirs(path, exist_ok=True)
    return path


def fmt_price(p):
    s = f"{p:,.2f}".replace(",", " ")
    return (s[:-3] if s.endswith(".00") else s) + " ₽"


class App(tk.Tk):
    CELL = 14

    def __init__(self):
        super().__init__()
        self.title("MC studio")
        self.geometry("1040x740")
        self.minsize(900, 640)
        self.configure(bg=BG)
        self.db = DB(os.path.join(data_dir(), "shop.db"))
        self.user = None
        self.edit_id = None
        self.w = self.h = 0
        self.cells = {}
        self.cv = tk.Canvas(self, bg=BG, highlightthickness=0)
        self.cv.pack(fill="both", expand=True)
        self.panel = tk.Frame(self.cv, bg=PANEL, highlightbackground=GREEN, highlightthickness=1)
        self.setup_style()
        self.cv.bind("<Configure>", self.on_resize)
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.after(70, self.tick)
        self.start()

    def on_close(self):
        self.db.close()
        self.destroy()

    # ---------- фон и логотип ----------
    def on_resize(self, e):
        self.w, self.h = e.width, e.height
        self.cv.delete("bg")
        self.cells.clear()
        self.draw_logo()

    def tick(self):
        cv, cs = self.cv, self.CELL
        if self.w > 50 and self.h > 50:
            cols, rows = self.w // cs + 1, self.h // cs + 1
            for _ in range(9):
                gx = int(random.gauss(cols / 2, cols * 0.2))
                gy = int(random.gauss(rows / 2, rows * 0.22))
                if 0 <= gx < cols and 0 <= gy < rows and (gx, gy) not in self.cells:
                    item = cv.create_rectangle(gx * cs, gy * cs, gx * cs + cs - 1, gy * cs + cs - 1,
                                               fill=BG, outline="", tags="bg")
                    cv.tag_lower(item)
                    self.cells[(gx, gy)] = [item, 1.0, random.uniform(0.02, 0.06), random.random() < 0.04]
            for key in list(self.cells):
                cell = self.cells[key]
                cell[1] -= cell[2]
                if cell[1] <= 0:
                    cv.delete(cell[0])
                    del self.cells[key]
                    continue
                top = (45, 255, 176) if cell[3] else (16, 105, 72)
                t = cell[1] ** 2
                color = "#%02x%02x%02x" % tuple(int(b + (a - b) * t) for a, b in zip(top, (3, 6, 5)))
                cv.itemconfigure(cell[0], fill=color)
        self.after(70, self.tick)

    def draw_logo(self):
        cv = self.cv
        cv.delete("logo")
        s = 10
        pts = [(c, r) for r, row in enumerate(LETTER_M) for c, ch in enumerate(row) if ch == "X"]
        pts += [(c + 6, r) for r, row in enumerate(LETTER_C) for c, ch in enumerate(row) if ch == "X"]
        x0, y0 = (self.w - 10 * s) // 2, 22
        for pad, col in ((10, "#06251b"), (6, "#0a4733"), (3, "#12795a"), (0, "#ffffff")):
            for c, r in pts:
                cv.create_rectangle(x0 + c * s - pad, y0 + r * s - pad,
                                    x0 + (c + 1) * s + pad, y0 + (r + 1) * s + pad,
                                    fill=col, outline="", tags="logo")
        cv.create_text(self.w // 2, y0 + 5 * s + 28, text="studio", fill=TXT,
                       font=("Consolas", 16, "bold"), tags="logo")

    # ---------- стили и виджеты ----------
    def setup_style(self):
        st = ttk.Style(self)
        st.theme_use("clam")
        st.configure("Treeview", background=PANEL, fieldbackground=PANEL, foreground=TXT,
                     rowheight=28, font=FONT, borderwidth=0)
        st.configure("Treeview.Heading", background="#0b2a1f", foreground=GREEN,
                     font=("Consolas", 11, "bold"), relief="flat")
        st.map("Treeview", background=[("selected", "#14634a")], foreground=[("selected", "#ffffff")])
        st.map("Treeview.Heading", background=[("active", "#0f3d2c")])
        st.configure("Vertical.TScrollbar", background="#0f3d2c", troughcolor=PANEL,
                     bordercolor=PANEL, arrowcolor=GREEN)

    def lbl(self, parent, text, color=TXT, big=False):
        return tk.Label(parent, text=text, bg=PANEL, fg=color,
                        font=("Consolas", 16, "bold") if big else FONT)

    def entry(self, parent, show=None, width=20):
        return tk.Entry(parent, bg=FIELD, fg=TXT, insertbackground=GREEN, relief="flat", font=FONT,
                        show=show, width=width, highlightthickness=1,
                        highlightbackground="#134d38", highlightcolor=GREEN)

    def btn(self, parent, text, cmd, danger=False):
        bg, hov = ("#4a1717", "#c43a3a") if danger else (BTN, BTN_H)
        b = tk.Button(parent, text=text, command=cmd, bg=bg, fg=TXT, activebackground=hov,
                      activeforeground="#00110a", relief="flat", bd=0, padx=12, pady=6,
                      font=FONT, cursor="hand2")
        b.bind("<Enter>", lambda e: b.config(bg=hov, fg="#00110a"))
        b.bind("<Leave>", lambda e: b.config(bg=bg, fg=TXT))
        return b

    def clear(self):
        for w in self.panel.winfo_children():
            w.destroy()
        self.panel.place_forget()

    def place_small(self, h):
        self.panel.place(relx=0.5, y=150, anchor="n", width=380, height=h)

    def place_wide(self):
        self.panel.place(relx=0.5, y=135, anchor="n", relwidth=0.9, relheight=1.0, height=-155)

    # ---------- экраны входа ----------
    def start(self):
        self.setup_screen() if not self.db.has_owner() else self.login_screen()

    def setup_screen(self):
        self.clear()
        self.place_small(380)
        p = self.panel
        self.lbl(p, "Первый запуск", big=True).pack(pady=(16, 2))
        self.lbl(p, "Создайте аккаунт владельца", color="#6fcfa5").pack(pady=(0, 8))
        fields = []
        for name, show in (("Логин", None), ("Пароль (от 6 символов)", "•"), ("Повторите пароль", "•")):
            self.lbl(p, name).pack(anchor="w", padx=30)
            e = self.entry(p, show)
            e.pack(fill="x", padx=30, pady=(2, 8), ipady=4)
            fields.append(e)

        def create():
            if fields[1].get() != fields[2].get():
                return messagebox.showwarning("MC studio", "Пароли не совпадают")
            try:
                self.db.create_user(fields[0].get(), fields[1].get(), "owner")
                self.user = self.db.login(fields[0].get(), fields[1].get())
            except ShopError as ex:
                return messagebox.showwarning("MC studio", str(ex))
            self.main_screen()

        fields[2].bind("<Return>", lambda e: create())
        self.btn(p, "Создать и войти", create).pack(pady=12)
        fields[0].focus_set()

    def login_screen(self):
        self.clear()
        self.place_small(330)
        p = self.panel
        self.lbl(p, "Вход", big=True).pack(pady=(18, 10))
        self.lbl(p, "Логин").pack(anchor="w", padx=30)
        e1 = self.entry(p)
        e1.pack(fill="x", padx=30, pady=(2, 10), ipady=4)
        self.lbl(p, "Пароль").pack(anchor="w", padx=30)
        e2 = self.entry(p, "•")
        e2.pack(fill="x", padx=30, pady=(2, 14), ipady=4)

        def go():
            u = self.db.login(e1.get(), e2.get())
            if u is None:
                return messagebox.showerror("MC studio", "Неверный логин или пароль")
            self.user = u
            self.main_screen()

        def guest():
            self.user = None
            self.main_screen()

        e1.bind("<Return>", lambda e: e2.focus_set())
        e2.bind("<Return>", lambda e: go())
        self.btn(p, "Войти", go).pack(fill="x", padx=30)
        self.btn(p, "Смотреть каталог без входа", guest).pack(fill="x", padx=30, pady=(8, 0))
        e1.focus_set()

    # ---------- главный экран ----------
    def main_screen(self):
        self.clear()
        self.place_wide()
        self.edit_id = None
        p, u = self.panel, self.user
        top = tk.Frame(p, bg=PANEL)
        top.pack(fill="x", padx=14, pady=(12, 6))
        who = "Гость" if not u else f"{u['login']} · {'владелец' if u['role'] == 'owner' else 'пользователь'}"
        self.lbl(top, who, color=GREEN).pack(side="left")
        self.btn(top, "Выйти" if u else "Войти", self.logout).pack(side="right", padx=3)
        if u:
            self.btn(top, "Пароль", self.change_password).pack(side="right", padx=3)
        if u and u["role"] == "owner":
            self.btn(top, "Пользователи", self.users_dialog).pack(side="right", padx=3)

        bar = tk.Frame(p, bg=PANEL)
        bar.pack(fill="x", padx=14, pady=4)
        self.lbl(bar, "Поиск:").pack(side="left")
        self.search = tk.StringVar()
        self.search.trace_add("write", lambda *a: self.refresh())
        tk.Entry(bar, textvariable=self.search, bg=FIELD, fg=TXT, insertbackground=GREEN, relief="flat",
                 font=FONT, width=28, highlightthickness=1, highlightbackground="#134d38",
                 highlightcolor=GREEN).pack(side="left", padx=8, ipady=3)
        self.mine = tk.BooleanVar(value=False)
        if u:
            tk.Checkbutton(bar, text="Только мои", variable=self.mine, command=self.refresh, bg=PANEL,
                           fg=TXT, selectcolor=FIELD, activebackground=PANEL, activeforeground=GREEN,
                           font=FONT).pack(side="left", padx=8)
        self.count = self.lbl(bar, "", color="#6fcfa5")
        self.count.pack(side="right")

        box = tk.Frame(p, bg=PANEL)
        box.pack(fill="both", expand=True, padx=14, pady=6)
        self.tree = ttk.Treeview(box, columns=("title", "descr", "price", "seller"),
                                 show="headings", selectmode="browse")
        for col, text, w, anc, st in (("title", "Услуга", 220, "w", False), ("descr", "Описание", 380, "w", True),
                                      ("price", "Цена", 110, "e", False), ("seller", "Продавец", 130, "w", False)):
            self.tree.heading(col, text=text)
            self.tree.column(col, width=w, anchor=anc, stretch=st)
        self.tree.tag_configure("mine", foreground=GREEN)
        sb = ttk.Scrollbar(box, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)

        if u:
            self.build_editor(p)
        else:
            self.lbl(p, "Войдите, чтобы выставлять свои услуги", color="#6fcfa5").pack(pady=10)
        self.refresh()

    def build_editor(self, p):
        ed = tk.Frame(p, bg=PANEL)
        ed.pack(fill="x", padx=14, pady=(4, 12))
        self.f_title, self.f_price, self.f_descr = self.entry(ed, width=26), self.entry(ed, width=12), self.entry(ed, width=60)
        self.lbl(ed, "Название").grid(row=0, column=0, sticky="w")
        self.lbl(ed, "Цена, ₽").grid(row=0, column=1, sticky="w", padx=8)
        self.f_title.grid(row=1, column=0, sticky="we", ipady=3)
        self.f_price.grid(row=1, column=1, sticky="we", padx=8, ipady=3)
        self.lbl(ed, "Описание").grid(row=2, column=0, sticky="w", pady=(6, 0))
        self.f_descr.grid(row=3, column=0, columnspan=2, sticky="we", ipady=3)
        ed.columnconfigure(0, weight=1)
        bt = tk.Frame(ed, bg=PANEL)
        bt.grid(row=4, column=0, columnspan=2, sticky="w", pady=(10, 0))
        self.save_btn = self.btn(bt, "Выставить", self.save)
        self.save_btn.pack(side="left", padx=(0, 6))
        self.btn(bt, "Изменить выбранное", self.edit_selected).pack(side="left", padx=6)
        self.btn(bt, "Убрать выбранное", self.remove_selected, danger=True).pack(side="left", padx=6)
        self.btn(bt, "Очистить форму", self.reset_form).pack(side="left", padx=6)

    def refresh(self):
        u = self.user
        owner_id = u["id"] if (u and self.mine.get()) else None
        rows = self.db.list_services(self.search.get(), owner_id)
        self.tree.delete(*self.tree.get_children())
        for r in rows:
            tags = ("mine",) if (u and r["owner_id"] == u["id"]) else ()
            self.tree.insert("", "end", iid=str(r["id"]), tags=tags,
                             values=(r["title"], r["descr"], fmt_price(r["price"]), r["seller"]))
        self.count.config(text=f"Услуг: {len(rows)}")

    def selected_id(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("MC studio", "Сначала выберите услугу в списке")
            return None
        return int(sel[0])

    def reset_form(self):
        self.edit_id = None
        for f in (self.f_title, self.f_price, self.f_descr):
            f.delete(0, "end")
        self.save_btn.config(text="Выставить")

    def save(self):
        try:
            price = parse_price(self.f_price.get())
            if self.edit_id:
                self.db.update_service(self.user, self.edit_id, self.f_title.get(), self.f_descr.get(), price)
            else:
                self.db.add_service(self.user, self.f_title.get(), self.f_descr.get(), price)
        except ShopError as ex:
            return messagebox.showwarning("MC studio", str(ex))
        self.reset_form()
        self.refresh()

    def edit_selected(self):
        sid = self.selected_id()
        if sid is None:
            return
        if not self.db.can_modify(self.user, sid):
            return messagebox.showwarning("MC studio", "Можно менять только свои услуги")
        s = self.db.get_service(sid)
        self.reset_form()
        self.f_title.insert(0, s["title"])
        self.f_price.insert(0, f"{s['price']:g}")
        self.f_descr.insert(0, s["descr"])
        self.edit_id = sid
        self.save_btn.config(text="Сохранить изменения")

    def remove_selected(self):
        sid = self.selected_id()
        if sid is None:
            return
        if not messagebox.askyesno("MC studio", "Убрать выбранную услугу из магазина?"):
            return
        try:
            self.db.delete_service(self.user, sid)
        except ShopError as ex:
            return messagebox.showwarning("MC studio", str(ex))
        if self.edit_id == sid:
            self.reset_form()
        self.refresh()

    def logout(self):
        self.user = None
        self.login_screen()

    def change_password(self):
        old = simpledialog.askstring("Пароль", "Текущий пароль:", show="•", parent=self)
        if old is None:
            return
        if self.db.login(self.user["login"], old) is None:
            return messagebox.showerror("MC studio", "Текущий пароль неверный")
        new = simpledialog.askstring("Пароль", "Новый пароль (от 6 символов):", show="•", parent=self)
        if new is None:
            return
        try:
            self.db.set_password(self.user, self.user["id"], new)
            messagebox.showinfo("MC studio", "Пароль изменён")
        except ShopError as ex:
            messagebox.showwarning("MC studio", str(ex))

    # ---------- управление пользователями (только владелец) ----------
    def users_dialog(self):
        d = tk.Toplevel(self)
        d.title("Пользователи")
        d.configure(bg=PANEL)
        d.geometry("480x470")
        d.transient(self)
        d.grab_set()
        tv = ttk.Treeview(d, columns=("login", "role", "n"), show="headings", selectmode="browse", height=9)
        for col, text, w in (("login", "Логин", 200), ("role", "Роль", 120), ("n", "Услуг", 80)):
            tv.heading(col, text=text)
            tv.column(col, width=w)
        tv.pack(fill="both", expand=True, padx=14, pady=(14, 8))

        def reload():
            tv.delete(*tv.get_children())
            for r in self.db.list_users():
                tv.insert("", "end", iid=str(r["id"]),
                          values=(r["login"], "владелец" if r["role"] == "owner" else "пользователь", r["n"]))

        def guarded(fn):
            try:
                fn()
            except ShopError as ex:
                messagebox.showwarning("MC studio", str(ex), parent=d)
            reload()
            self.refresh()

        def add():
            self.db.add_user(self.user, e1.get(), e2.get())
            e1.delete(0, "end")
            e2.delete(0, "end")

        def pick():
            sel = tv.selection()
            if not sel:
                raise ShopError("Выберите пользователя в списке")
            return int(sel[0])

        def delete():
            uid = pick()
            if messagebox.askyesno("MC studio", "Удалить пользователя вместе со всеми его услугами?", parent=d):
                self.db.delete_user(self.user, uid)

        def reset():
            uid = pick()
            pw = simpledialog.askstring("Пароль", "Новый пароль (от 6 символов):", show="•", parent=d)
            if pw is not None:
                self.db.set_password(self.user, uid, pw)

        form = tk.Frame(d, bg=PANEL)
        form.pack(fill="x", padx=14)
        self.lbl(form, "Логин").grid(row=0, column=0, sticky="w")
        self.lbl(form, "Пароль").grid(row=0, column=1, sticky="w", padx=8)
        e1, e2 = self.entry(form, width=18), self.entry(form, "•", width=18)
        e1.grid(row=1, column=0, ipady=3)
        e2.grid(row=1, column=1, padx=8, ipady=3)
        self.btn(form, "Добавить", lambda: guarded(add)).grid(row=1, column=2)
        row = tk.Frame(d, bg=PANEL)
        row.pack(fill="x", padx=14, pady=12)
        self.btn(row, "Сбросить пароль", lambda: guarded(reset)).pack(side="left")
        self.btn(row, "Удалить", lambda: guarded(delete), danger=True).pack(side="left", padx=8)
        reload()


def main():
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    App().mainloop()


if __name__ == "__main__":
    main()
