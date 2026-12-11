"""序时任务提醒基础软件 V1.0 —— 程序入口。"""

import tkinter as tk

from app import ReminderApp


def main():
    """创建主窗口，把界面交给 ReminderApp，然后进入事件循环。"""
    root = tk.Tk()
    ReminderApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
