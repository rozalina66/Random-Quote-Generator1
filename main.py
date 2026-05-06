import json
import random
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

# ====== Файл для хранения данных ======
DATA_FILE = "quotes.json"

# ====== Данные по умолчанию ======
DEFAULT_QUOTES = [
    {"text": "Будь изменением, которое ты хочешь видеть в мире.", "author": "Махатма Ганди", "topic": "мотивация"},
    {"text": "Жизнь — это то, что с тобой происходит, пока ты строишь планы.", "author": "Джон Леннон", "topic": "жизнь"},
    {"text": "Воображение важнее знания.", "author": "Альберт Эйнштейн", "topic": "творчество"},
    {"text": "Трудности делают нас сильнее.", "author": "Неизвестный", "topic": "мотивация"},
    {"text": "Не бойся ошибаться, бойся повторять ошибки.", "author": "Теодор Рузвельт", "topic": "мудрость"},
]

# ====== Загрузка данных ======
def load_data():
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data.get("quotes", DEFAULT_QUOTES[:]), data.get("history", [])
    except FileNotFoundError:
        return DEFAULT_QUOTES[:], []

# ====== Сохранение данных ======
def save_data(quotes, history):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump({"quotes": quotes, "history": history}, f, ensure_ascii=False, indent=4)

# ====== Основное приложение ======
class QuoteApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Random Quote Generator")
        self.root.geometry("700x550")
        self.quotes, self.history = load_data()

        # Виджеты
        self.create_widgets()
        self.update_filters()
        self.update_history_display()

    def create_widgets(self):
        # Рамка для генерации
        gen_frame = ttk.LabelFrame(self.root, text="Генератор цитат", padding=10)
        gen_frame.pack(fill="x", padx=10, pady=5)

        self.quote_label = tk.Text(gen_frame, height=4, wrap="word", font=("Arial", 12))
        self.quote_label.pack(fill="x", pady=5)

        self.generate_btn = ttk.Button(gen_frame, text="🎲 Сгенерировать цитату", command=self.generate_quote)
        self.generate_btn.pack(pady=5)

        # Рамка добавления новой цитаты
        add_frame = ttk.LabelFrame(self.root, text="➕ Добавить новую цитату", padding=10)
        add_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(add_frame, text="Текст:").grid(row=0, column=0, sticky="w")
        self.new_text = tk.Text(add_frame, height=3, width=50)
        self.new_text.grid(row=0, column=1, padx=5)

        ttk.Label(add_frame, text="Автор:").grid(row=1, column=0, sticky="w")
        self.new_author = ttk.Entry(add_frame, width=40)
        self.new_author.grid(row=1, column=1, padx=5)

        ttk.Label(add_frame, text="Тема:").grid(row=2, column=0, sticky="w")
        self.new_topic = ttk.Entry(add_frame, width=30)
        self.new_topic.grid(row=2, column=1, padx=5)

        ttk.Button(add_frame, text="Сохранить цитату", command=self.add_quote).grid(row=3, column=1, pady=5, sticky="e")

        # Рамка фильтрации
        filter_frame = ttk.LabelFrame(self.root, text="🔍 Фильтрация истории", padding=10)
        filter_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(filter_frame, text="По автору:").grid(row=0, column=0, sticky="w")
        self.filter_author = ttk.Combobox(filter_frame, width=30)
        self.filter_author.grid(row=0, column=1, padx=5)
        self.filter_author.bind("<<ComboboxSelected>>", self.apply_filters)

        ttk.Label(filter_frame, text="По теме:").grid(row=1, column=0, sticky="w")
        self.filter_topic = ttk.Combobox(filter_frame, width=30)
        self.filter_topic.grid(row=1, column=1, padx=5)
        self.filter_topic.bind("<<ComboboxSelected>>", self.apply_filters)

        ttk.Button(filter_frame, text="Сбросить фильтры", command=self.reset_filters).grid(row=2, column=1, pady=5, sticky="e")

        # История
        history_frame = ttk.LabelFrame(self.root, text="📜 История цитат", padding=5)
        history_frame.pack(fill="both", expand=True, padx=10, pady=5)

        self.history_listbox = tk.Listbox(history_frame, height=12)
        self.history_listbox.pack(fill="both", expand=True)

    def generate_quote(self):
        if not self.quotes:
            messagebox.showwarning("Нет цитат", "Добавьте хотя бы одну цитату!")
            return
        quote = random.choice(self.quotes)
        self.quote_label.delete(1.0, tk.END)
        self.quote_label.insert(tk.END, f"«{quote['text']}»\n\n— {quote['author']} (тема: {quote['topic']})")
        # Сохраняем в историю с временной меткой
        history_entry = {
            "text": quote["text"],
            "author": quote["author"],
            "topic": quote["topic"],
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self.history.append(history_entry)
        save_data(self.quotes, self.history)
        self.update_filters()
        self.update_history_display()

    def add_quote(self):
        text = self.new_text.get(1.0, tk.END).strip()
        author = self.new_author.get().strip()
        topic = self.new_topic.get().strip()

        if not text or not author or not topic:
            messagebox.showerror("Ошибка", "Все поля должны быть заполнены!")
            return

        new_quote = {"text": text, "author": author, "topic": topic}
        self.quotes.append(new_quote)
        save_data(self.quotes, self.history)
        self.new_text.delete(1.0, tk.END)
        self.new_author.delete(0, tk.END)
        self.new_topic.delete(0, tk.END)
        self.update_filters()
        messagebox.showinfo("Успех", "Цитата добавлена!")

    def update_filters(self):
        authors = sorted(set(q["author"] for q in self.quotes))
        topics = sorted(set(q["topic"] for q in self.quotes))
        self.filter_author["values"] = ["Все"] + authors
        self.filter_topic["values"] = ["Все"] + topics
        if not self.filter_author.get():
            self.filter_author.set("Все")
        if not self.filter_topic.get():
            self.filter_topic.set("Все")

    def apply_filters(self, event=None):
        self.update_history_display()

    def reset_filters(self):
        self.filter_author.set("Все")
        self.filter_topic.set("Все")
        self.update_history_display()

    def update_history_display(self):
        self.history_listbox.delete(0, tk.END)
        author_filter = self.filter_author.get()
        topic_filter = self.filter_topic.get()

        for entry in reversed(self.history):  # новые сверху
            if author_filter != "Все" and entry["author"] != author_filter:
                continue
            if topic_filter != "Все" and entry["topic"] != topic_filter:
                continue
            display = f"[{entry['timestamp']}] {entry['author']}: «{entry['text'][:60]}…» (тема: {entry['topic']})"
            self.history_listbox.insert(tk.END, display)

# ====== Запуск ======
if __name__ == "__main__":
    root = tk.Tk()
    app = QuoteApp(root)
    root.mainloop()