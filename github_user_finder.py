import tkinter as tk
from tkinter import ttk, messagebox
import requests
import json
import os
from functools import partial

class GitHubUserFinder:
    def __init__(self, root):
        self.root = root
        self.root.title("GitHub User Finder")
        self.root.geometry("700x500")
        self.root.resizable(False, False)

        # Файл для хранения избранных
        self.favorites_file = "favorites.json"
        self.favorites = self.load_favorites()

        # API URL
        self.api_url = "https://api.github.com/search/users"

        # Создание интерфейса
        self.create_widgets()

        # Обновить список избранных при запуске
        self.update_favorites_list()

    def create_widgets(self):
        # Рамка для поиска
        search_frame = ttk.LabelFrame(self.root, text="Поиск пользователя GitHub", padding=10)
        search_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(search_frame, text="Логин пользователя:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.search_entry = ttk.Entry(search_frame, width=40)
        self.search_entry.grid(row=0, column=1, padx=5, pady=5)
        self.search_entry.bind("<Return>", lambda event: self.search_user())

        self.search_button = ttk.Button(search_frame, text="Поиск", command=self.search_user)
        self.search_button.grid(row=0, column=2, padx=5, pady=5)

        # Рамка для результатов поиска
        results_frame = ttk.LabelFrame(self.root, text="Результаты поиска", padding=10)
        results_frame.pack(fill="both", expand=True, padx=10, pady=5)

        # Список результатов
        self.results_listbox = tk.Listbox(results_frame, height=8)
        self.results_listbox.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(results_frame, orient="vertical", command=self.results_listbox.yview)
        scrollbar.pack(side="right", fill="y")
        self.results_listbox.config(yscrollcommand=scrollbar.set)

        # Кнопка добавления в избранное под результатами
        self.add_fav_button = ttk.Button(self.root, text="★ Добавить выбранного в избранное", command=self.add_to_favorites)
        self.add_fav_button.pack(pady=5)

        # Рамка для избранного
        favorites_frame = ttk.LabelFrame(self.root, text="Избранные пользователи", padding=10)
        favorites_frame.pack(fill="both", expand=True, padx=10, pady=5)

        self.favorites_listbox = tk.Listbox(favorites_frame, height=8)
        self.favorites_listbox.pack(side="left", fill="both", expand=True)

        scrollbar_fav = ttk.Scrollbar(favorites_frame, orient="vertical", command=self.favorites_listbox.yview)
        scrollbar_fav.pack(side="right", fill="y")
        self.favorites_listbox.config(yscrollcommand=scrollbar_fav.set)

        # Кнопка удаления из избранного
        self.remove_fav_button = ttk.Button(self.root, text="☆ Удалить из избранного", command=self.remove_from_favorites)
        self.remove_fav_button.pack(pady=5)

        # Статусная строка
        self.status_label = ttk.Label(self.root, text="Готов", relief="sunken", anchor="w")
        self.status_label.pack(side="bottom", fill="x")

    def search_user(self):
        query = self.search_entry.get().strip()
        if not query:
            messagebox.showwarning("Ошибка", "Поле поиска не должно быть пустым!")
            self.status_label.config(text="Ошибка: пустой поисковый запрос")
            return

        self.status_label.config(text="Поиск...")
        self.results_listbox.delete(0, tk.END)

        try:
            response = requests.get(self.api_url, params={"q": query, "per_page": 20})
            if response.status_code == 200:
                data = response.json()
                items = data.get("items", [])
                if items:
                    for user in items:
                        login = user["login"]
                        user_url = user["html_url"]
                        self.results_listbox.insert(tk.END, f"{login} — {user_url}")


		    self.status_label.config(text=f"Найдено пользователей: {len(items)}")
                else:
                    self.status_label.config(text="Пользователи не найдены")
            else:
                self.status_label.config(text=f"Ошибка API: {response.status_code}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось выполнить запрос:\n{e}")
            self.status_label.config(text="Ошибка соединения")

    def add_to_favorites(self):
        selection = self.results_listbox.curselection()
        if not selection:
            messagebox.showwarning("Внимание", "Сначала выберите пользователя из результатов поиска.")
            return

        selected = self.results_listbox.get(selection[0])
        # Формат: "username — https://github.com/username"
        login = selected.split(" — ")[0]
        url = selected.split(" — ")[1]

        if login in self.favorites:
            messagebox.showinfo("Информация", f"Пользователь {login} уже в избранном.")
            return

        self.favorites[login] = url
        self.save_favorites()
        self.update_favorites_list()
        self.status_label.config(text=f"Добавлен: {login}")

    def remove_from_favorites(self):
        selection = self.favorites_listbox.curselection()
        if not selection:
            messagebox.showwarning("Внимание", "Выберите пользователя из списка избранного.")
            return

        selected = self.favorites_listbox.get(selection[0])
        login = selected.split(" — ")[0]

        if login in self.favorites:
            del self.favorites[login]
            self.save_favorites()
            self.update_favorites_list()
            self.status_label.config(text=f"Удалён: {login}")

    def update_favorites_list(self):
        self.favorites_listbox.delete(0, tk.END)
        for login, url in self.favorites.items():
            self.favorites_listbox.insert(tk.END, f"{login} — {url}")

    def load_favorites(self):
        if os.path.exists(self.favorites_file):
            try:
                with open(self.favorites_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except:
                return {}
        return {}

    def save_favorites(self):
        with open(self.favorites_file, "w", encoding="utf-8") as f:
            json.dump(self.favorites, f, indent=4, ensure_ascii=False)

if __name__ == "__main__":
    root = tk.Tk()
    app = GitHubUserFinder(root)
    root.mainloop()