import json
from datetime import datetime
from pathlib import Path
from uuid import uuid4
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog


class Notebook:
    def __init__(self, path):
        self.path = Path(path)
        self.groups = ["Без группы"]
        self.notes = []
        if self.path.exists():
            data = json.loads(self.path.read_text(encoding="utf-8"))
            self.groups = data["groups"]
            self.notes = data["notes"]

    def save(self):
        data = {"groups": self.groups, "notes": self.notes}
        self.path.write_text(json.dumps(data, ensure_ascii=False,
                                        indent=2), encoding="utf-8")

    def add_group(self, name):
        name = name.strip()
        if not name or name in self.groups or name == "Все":
            raise ValueError("Укажите уникальное название группы.")
        self.groups.append(name)
        self.save()

    def save_note(self, note_id, title, text, group):
        title = title.strip()
        if not title or group not in self.groups:
            raise ValueError("Введите заголовок и выберите группу.")
        note = {"id": note_id or uuid4().hex, "title": title,
                "text": text, "group": group,
                "date": datetime.now().isoformat(timespec="seconds")}
        self.notes = [n for n in self.notes if n["id"] != note["id"]]
        self.notes.append(note)
        self.save()
        return note["id"]

    def delete_note(self, note_id):
        self.notes = [n for n in self.notes if n["id"] != note_id]
        self.save()

    def get_notes(self, group="Все", newest=True):
        notes = [n for n in self.notes
                 if group == "Все" or n["group"] == group]
        return sorted(notes, key=lambda n: n["date"], reverse=newest)


class NotebookApp:
    def __init__(self, root, notebook):
        self.root = root
        self.notebook = notebook
        self.selected = None
        root.title("Книга заметок")
        root.geometry("820x500")
        root.minsize(720, 420)

        panel = ttk.Frame(root, padding=12)
        panel.pack(fill="both", expand=True)
        sidebar = ttk.Frame(panel)
        sidebar.pack(side="left", fill="y", padx=(0, 12))
        editor = ttk.Frame(panel)
        editor.pack(side="left", fill="both", expand=True)

        ttk.Label(sidebar, text="Группа").pack(anchor="w")
        self.filter = ttk.Combobox(sidebar, state="readonly")
        self.filter.pack(fill="x")
        self.filter.set("Все")
        self.filter.bind("<<ComboboxSelected>>", self.refresh)

        self.sort = ttk.Combobox(sidebar, state="readonly",
                                 values=["Сначала новые", "Сначала старые"])
        self.sort.current(0)
        self.sort.pack(fill="x", pady=6)
        self.sort.bind("<<ComboboxSelected>>", self.refresh)

        self.listbox = tk.Listbox(sidebar, width=38, exportselection=False)
        self.listbox.pack(fill="both", expand=True)
        self.listbox.bind("<<ListboxSelect>>", self.open_note)
        ttk.Button(sidebar, text="Новая заметка",
                   command=self.clear).pack(fill="x", pady=6)
        ttk.Button(sidebar, text="Добавить группу",
                   command=self.new_group).pack(fill="x")

        ttk.Label(editor, text="Заголовок").pack(anchor="w")
        self.title = ttk.Entry(editor)
        self.title.pack(fill="x")
        ttk.Label(editor, text="Группа заметки").pack(anchor="w", pady=(8, 0))
        self.group = ttk.Combobox(editor, state="readonly")
        self.group.pack(fill="x")
        ttk.Label(editor, text="Текст").pack(anchor="w", pady=(8, 0))
        self.text = tk.Text(editor, wrap="word")
        self.text.pack(fill="both", expand=True)
        actions = ttk.Frame(editor)
        actions.pack(fill="x", pady=(8, 0))
        ttk.Button(actions, text="Сохранить",
                   command=self.save_note).pack(side="left")
        ttk.Button(actions, text="Удалить",
                   command=self.delete).pack(side="left", padx=8)

        self.update_groups()
        self.clear()
        self.refresh()

    def update_groups(self):
        self.filter["values"] = ["Все"] + self.notebook.groups
        self.group["values"] = self.notebook.groups

    def refresh(self, event=None):
        self.visible = self.notebook.get_notes(
            self.filter.get(), self.sort.current() == 0)
        self.listbox.delete(0, tk.END)
        for note in self.visible:
            date = note["date"].replace("T", " ")
            self.listbox.insert(tk.END, f"{note['title']} | {date}")

    def clear(self):
        self.selected = None
        self.listbox.selection_clear(0, tk.END)
        self.title.delete(0, tk.END)
        self.text.delete("1.0", tk.END)
        current_group = self.filter.get()
        self.group.set(current_group if current_group != "Все"
                       else "Без группы")

    def open_note(self, event=None):
        selection = self.listbox.curselection()
        if not selection:
            return
        note = self.visible[selection[0]]
        self.selected = note["id"]
        self.title.delete(0, tk.END)
        self.title.insert(0, note["title"])
        self.text.delete("1.0", tk.END)
        self.text.insert("1.0", note["text"])
        self.group.set(note["group"])

    def save_note(self):
        try:
            self.selected = self.notebook.save_note(
                self.selected, self.title.get(),
                self.text.get("1.0", "end-1c"), self.group.get())
            self.refresh()
        except (ValueError, OSError) as error:
            messagebox.showerror("Ошибка", str(error))

    def delete(self):
        if self.selected and messagebox.askyesno(
                "Удаление", "Удалить заметку?"):
            try:
                self.notebook.delete_note(self.selected)
                self.clear()
                self.refresh()
            except OSError as error:
                messagebox.showerror("Ошибка", str(error))

    def new_group(self):
        name = simpledialog.askstring("Новая группа", "Название группы:")
        if name is None:
            return
        try:
            self.notebook.add_group(name)
            self.update_groups()
        except (ValueError, OSError) as error:
            messagebox.showerror("Ошибка", str(error))


if __name__ == "__main__":
    root = tk.Tk()
    notebook = Notebook(Path(__file__).with_name("notes.json"))
    NotebookApp(root, notebook)
    root.mainloop()
