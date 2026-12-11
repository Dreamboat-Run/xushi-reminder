"""图形界面：用 Tkinter 搭窗口，并每秒检查一次有没有到点的任务。"""

import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime

from task_store import TaskStore, TIME_FORMAT


class ReminderApp:
    """把界面和数据粘在一起的主程序。"""

    def __init__(self, root):
        self.root = root
        self.store = TaskStore()
        self.tasks = self.store.load()   # 启动时读入上次保存的任务
        self._visible = []               # 当前列表框里任务的顺序

        root.title("序时任务提醒基础软件 V1.0")
        root.geometry("560x420")
        root.resizable(False, False)

        self._build_widgets()
        self._refresh_list()
        self._tick()   # 启动定时检查

    def _build_widgets(self):
        """搭界面：上面输入，中间列表，下面按钮。"""
        top = ttk.Frame(self.root, padding=12)
        top.pack(fill="x")

        ttk.Label(top, text="任务名称：").grid(row=0, column=0, sticky="w", pady=4)
        self.title_var = tk.StringVar()
        ttk.Entry(top, textvariable=self.title_var, width=32).grid(row=0, column=1, pady=4)

        ttk.Label(top, text="提醒时间：").grid(row=1, column=0, sticky="w", pady=4)
        self.time_var = tk.StringVar()
        ttk.Entry(top, textvariable=self.time_var, width=32).grid(row=1, column=1, pady=4)
        ttk.Label(top, text="格式：2026-12-25 09:30").grid(row=1, column=2, sticky="w", padx=8)

        ttk.Button(top, text="添加任务", command=self.add_task).grid(row=2, column=1, pady=8, sticky="w")

        middle = ttk.Frame(self.root, padding=(12, 0))
        middle.pack(fill="both", expand=True)
        self.listbox = tk.Listbox(middle, height=12)
        self.listbox.pack(side="left", fill="both", expand=True)
        scrollbar = ttk.Scrollbar(middle, command=self.listbox.yview)
        scrollbar.pack(side="right", fill="y")
        self.listbox.config(yscrollcommand=scrollbar.set)

        bottom = ttk.Frame(self.root, padding=12)
        bottom.pack(fill="x")
        ttk.Button(bottom, text="删除选中任务", command=self.delete_task).pack(side="left", padx=(0, 8))
        ttk.Button(bottom, text="刷新列表", command=self._refresh_list).pack(side="left")

        self.status = tk.StringVar(value="就绪")
        ttk.Label(bottom, textvariable=self.status, foreground="#555555").pack(side="right")

    def add_task(self):
        """读取输入、做校验，然后添加任务。"""
        title = self.title_var.get().strip()
        raw_time = self.time_var.get().strip()

        if not title:
            messagebox.showwarning("输入有误", "请先填写任务名称。")
            return

        try:
            parsed = datetime.strptime(raw_time, TIME_FORMAT)
        except ValueError:
            messagebox.showerror(
                "时间格式错误",
                "请按 YYYY-MM-DD HH:MM 填写，例如 2026-12-25 09:30",
            )
            return

        if parsed <= datetime.now():
            messagebox.showwarning("时间有误", "提醒时间必须晚于当前时间。")
            return

        self.store.add(self.tasks, title, raw_time)
        self.title_var.set("")
        self.time_var.set("")
        self._refresh_list()
        self.status.set(f"已添加：{title}")

    def delete_task(self):
        """删掉列表里选中的那一条。"""
        selected = self.listbox.curselection()
        if not selected:
            messagebox.showinfo("提示", "请先在列表里选中一条任务。")
            return

        task = self._visible[selected[0]]
        if self.store.delete(self.tasks, task.id):
            self._refresh_list()
            self.status.set("已删除该任务")

    def _refresh_list(self):
        """按提醒时间排序后，重新画一遍列表框。"""
        self.listbox.delete(0, "end")
        self._visible = sorted(self.tasks, key=lambda t: t.remind_at)
        for task in self._visible:
            self.listbox.insert("end", task.display())

    def _tick(self):
        """每秒检查一次：到点且没提醒过的任务，弹窗并标记。"""
        now = datetime.now()
        changed = False

        for task in self.tasks:
            if task.notified:
                continue
            if datetime.strptime(task.remind_at, TIME_FORMAT) <= now:
                messagebox.showinfo("任务提醒", f"时间到！\n\n{task.title}")
                task.notified = True
                changed = True

        if changed:
            self.store.save(self.tasks)   # 记住“已经提醒过”，下次不再弹
            self._refresh_list()

        self.root.after(1000, self._tick)  # 1 秒后再来检查
