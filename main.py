import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import date

DB_NAME = "household.db"
BG = "#F3F6FB"
CARD = "#FFFFFF"
NAVY = "#172B4D"
BLUE = "#356AE6"
GREEN = "#159A72"
RED = "#D94B55"
MUTED = "#718096"

CATEGORIES = {
    "Доход": ["Зарплата", "Подработка", "Пособие", "Подарок", "Другой доход"],
    "Расход": ["Продукты", "Жильё", "Коммунальные услуги", "Транспорт",
               "Здоровье", "Одежда", "Развлечения", "Связь и интернет", "Другое"]
}

class HouseholdApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Учет домашнего хозяйства")
        self.root.geometry("1120x760")
        self.root.minsize(940, 650)
        self.root.configure(bg=BG)
        self.conn = sqlite3.connect(DB_NAME)
        self.create_table()
        self.setup_style()
        self.build_ui()
        self.refresh_all()

    def create_table(self):
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                kind TEXT NOT NULL,
                category TEXT NOT NULL,
                amount REAL NOT NULL CHECK(amount > 0),
                tx_date TEXT NOT NULL,
                note TEXT
            )
        """)
        self.conn.commit()

    def setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="white", fieldbackground="white",
                        foreground=NAVY, rowheight=34, font=("Arial", 10), borderwidth=0)
        style.configure("Treeview.Heading", background="#EAF0FA", foreground=NAVY,
                        font=("Arial", 10, "bold"), relief="flat")
        style.map("Treeview", background=[("selected", "#DCE7FF")],
                  foreground=[("selected", NAVY)])
        style.configure("TCombobox", padding=7)
        style.configure("TEntry", padding=7)

    def card(self, parent, title=None):
        frame = tk.Frame(parent, bg=CARD, highlightbackground="#E2E8F0",
                         highlightthickness=1, bd=0)
        if title:
            tk.Label(frame, text=title, bg=CARD, fg=MUTED,
                     font=("Arial", 10, "bold")).pack(anchor="w", padx=18, pady=(15, 5))
        return frame

    def build_ui(self):
        # Header
        header = tk.Frame(self.root, bg=NAVY, height=105)
        header.pack(fill="x")
        header.pack_propagate(False)
        title_box = tk.Frame(header, bg=NAVY)
        title_box.pack(side="left", padx=28, pady=20)
        tk.Label(title_box, text="Учет домашнего хозяйства", bg=NAVY, fg="white",
                 font=("Arial", 21, "bold")).pack(anchor="w")
        tk.Label(title_box, text="Управление семейным бюджетом и расходами",
                 bg=NAVY, fg="#C8D5EA", font=("Arial", 10)).pack(anchor="w", pady=(5, 0))
        tk.Button(header, text="⟳  Обновить", command=self.refresh_all,
                  bg="#29436B", fg="white", activebackground="#385783",
                  activeforeground="white", relief="flat", padx=16, pady=9,
                  font=("Arial", 10, "bold"), cursor="hand2").pack(side="right", padx=28)

        body = tk.Frame(self.root, bg=BG)
        body.pack(fill="both", expand=True, padx=24, pady=20)

        # Summary cards
        summary = tk.Frame(body, bg=BG)
        summary.pack(fill="x", pady=(0, 17))
        self.income_value = self.summary_card(summary, "ОБЩИЙ ДОХОД", "0.00 ₽", GREEN, 0)
        self.expense_value = self.summary_card(summary, "ОБЩИЕ РАСХОДЫ", "0.00 ₽", RED, 1)
        self.balance_value = self.summary_card(summary, "ОСТАТОК БЮДЖЕТА", "0.00 ₽", BLUE, 2)

        # Form
        form = self.card(body, "Добавить новую операцию")
        form.pack(fill="x", pady=(0, 17))
        grid = tk.Frame(form, bg=CARD)
        grid.pack(fill="x", padx=18, pady=(8, 17))

        self.kind_var = tk.StringVar(value="Расход")
        self.category_var = tk.StringVar(value=CATEGORIES["Расход"][0])

        self.add_field_label(grid, "Тип операции", 0, 0)
        self.kind_box = ttk.Combobox(grid, textvariable=self.kind_var,
                                     values=list(CATEGORIES.keys()), state="readonly", width=18)
        self.kind_box.grid(row=1, column=0, sticky="ew", padx=(0, 12), pady=(5, 10))
        self.kind_box.bind("<<ComboboxSelected>>", self.update_categories)

        self.add_field_label(grid, "Категория", 0, 1)
        self.category_box = ttk.Combobox(grid, textvariable=self.category_var,
                                         values=CATEGORIES["Расход"], state="readonly", width=22)
        self.category_box.grid(row=1, column=1, sticky="ew", padx=(0, 12), pady=(5, 10))

        self.add_field_label(grid, "Сумма (₽)", 0, 2)
        self.amount_entry = ttk.Entry(grid)
        self.amount_entry.grid(row=1, column=2, sticky="ew", padx=(0, 12), pady=(5, 10))

        self.add_field_label(grid, "Дата", 0, 3)
        self.date_entry = ttk.Entry(grid)
        self.date_entry.insert(0, date.today().isoformat())
        self.date_entry.grid(row=1, column=3, sticky="ew", pady=(5, 10))

        self.add_field_label(grid, "Примечание", 2, 0)
        self.note_entry = ttk.Entry(grid)
        self.note_entry.grid(row=3, column=0, columnspan=3, sticky="ew",
                             padx=(0, 12), pady=(5, 0))

        tk.Button(grid, text="+  Добавить операцию", command=self.add_transaction,
                  bg=BLUE, fg="white", activebackground="#2456C8",
                  activeforeground="white", relief="flat", padx=18, pady=10,
                  font=("Arial", 10, "bold"), cursor="hand2").grid(
                      row=3, column=3, sticky="ew", pady=(5, 0))
        for col in range(4):
            grid.grid_columnconfigure(col, weight=1)

        # History
        history = self.card(body, "История операций")
        history.pack(fill="both", expand=True)
        table_area = tk.Frame(history, bg=CARD)
        table_area.pack(fill="both", expand=True, padx=16, pady=(8, 10))

        columns = ("id", "kind", "category", "amount", "tx_date", "note")
        self.tree = ttk.Treeview(table_area, columns=columns, show="headings", selectmode="browse")
        headings = {"id": "№", "kind": "Тип", "category": "Категория",
                    "amount": "Сумма (₽)", "tx_date": "Дата", "note": "Примечание"}
        widths = {"id": 55, "kind": 100, "category": 190, "amount": 130,
                  "tx_date": 120, "note": 330}
        for col in columns:
            self.tree.heading(col, text=headings[col])
            self.tree.column(col, width=widths[col],
                             anchor="center" if col != "note" else "w")
        self.tree.tag_configure("income", foreground=GREEN)
        self.tree.tag_configure("expense", foreground=RED)

        scroll = ttk.Scrollbar(table_area, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        bottom = tk.Frame(history, bg=CARD)
        bottom.pack(fill="x", padx=16, pady=(0, 14))
        tk.Button(bottom, text="Удалить выбранную операцию",
                  command=self.delete_transaction, bg="#FCE8E8", fg=RED,
                  activebackground="#F8DADA", relief="flat", padx=13, pady=8,
                  font=("Arial", 9, "bold"), cursor="hand2").pack(side="left")
        tk.Button(bottom, text="Очистить поля", command=self.clear_form,
                  bg="#EDF1F7", fg=NAVY, activebackground="#DFE6F0",
                  relief="flat", padx=13, pady=8, font=("Arial", 9),
                  cursor="hand2").pack(side="left", padx=8)
        tk.Label(bottom, text="Данные сохраняются автоматически",
                 bg=CARD, fg=MUTED, font=("Arial", 9)).pack(side="right")

    def summary_card(self, parent, label, initial, color, column):
        frame = tk.Frame(parent, bg=CARD, highlightbackground="#E2E8F0",
                         highlightthickness=1, bd=0)
        frame.grid(row=0, column=column, sticky="ew",
                   padx=(0 if column == 0 else 8, 0 if column == 2 else 8))
        parent.grid_columnconfigure(column, weight=1)
        tk.Label(frame, text=label, bg=CARD, fg=MUTED,
                 font=("Arial", 9, "bold")).pack(anchor="w", padx=18, pady=(15, 5))
        value = tk.Label(frame, text=initial, bg=CARD, fg=color,
                         font=("Arial", 20, "bold"))
        value.pack(anchor="w", padx=18, pady=(0, 15))
        return value

    def add_field_label(self, parent, text, row, col):
        tk.Label(parent, text=text, bg=CARD, fg=NAVY,
                 font=("Arial", 9, "bold")).grid(row=row, column=col, sticky="w")

    def update_categories(self, _event=None):
        values = CATEGORIES.get(self.kind_var.get(), [])
        self.category_box["values"] = values
        self.category_var.set(values[0] if values else "")

    def add_transaction(self):
        kind = self.kind_var.get()
        category = self.category_var.get()
        amount_text = self.amount_entry.get().strip().replace(",", ".")
        tx_date = self.date_entry.get().strip()
        note = self.note_entry.get().strip()
        try:
            amount = float(amount_text)
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректную сумму больше нуля.")
            return
        try:
            date.fromisoformat(tx_date)
        except ValueError:
            messagebox.showerror("Ошибка", "Введите дату в формате ГГГГ-ММ-ДД.")
            return
        self.conn.execute(
            "INSERT INTO transactions (kind, category, amount, tx_date, note) VALUES (?, ?, ?, ?, ?)",
            (kind, category, amount, tx_date, note))
        self.conn.commit()
        self.clear_form()
        self.refresh_all()
        messagebox.showinfo("Готово", "Операция успешно добавлена.")

    def delete_transaction(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Внимание", "Сначала выберите операцию в таблице.")
            return
        row_id = self.tree.item(selected[0], "values")[0]
        if messagebox.askyesno("Подтверждение", "Удалить выбранную операцию?"):
            self.conn.execute("DELETE FROM transactions WHERE id = ?", (row_id,))
            self.conn.commit()
            self.refresh_all()

    def clear_form(self):
        self.amount_entry.delete(0, tk.END)
        self.note_entry.delete(0, tk.END)
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, date.today().isoformat())

    def refresh_all(self):
        rows = self.conn.execute(
            "SELECT id, kind, category, amount, tx_date, note FROM transactions "
            "ORDER BY tx_date DESC, id DESC").fetchall()
        for item in self.tree.get_children():
            self.tree.delete(item)
        for row in rows:
            tag = "income" if row[1] == "Доход" else "expense"
            self.tree.insert("", tk.END,
                values=(row[0], row[1], row[2], f"{row[3]:.2f}", row[4], row[5] or ""),
                tags=(tag,))
        income = self.conn.execute(
            "SELECT COALESCE(SUM(amount), 0) FROM transactions WHERE kind='Доход'").fetchone()[0]
        expense = self.conn.execute(
            "SELECT COALESCE(SUM(amount), 0) FROM transactions WHERE kind='Расход'").fetchone()[0]
        self.income_value.config(text=f"{income:,.2f} ₽")
        self.expense_value.config(text=f"{expense:,.2f} ₽")
        self.balance_value.config(text=f"{income-expense:,.2f} ₽")

    def close(self):
        self.conn.close()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = HouseholdApp(root)
    root.protocol("WM_DELETE_WINDOW", app.close)
    root.mainloop()
