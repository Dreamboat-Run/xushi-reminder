"""任务数据层：定义任务的结构，并负责把它存进本地 JSON 文件。"""

from dataclasses import dataclass, asdict
from datetime import datetime
import json
import os
import uuid


DATA_FILE = "tasks.json"        # 默认数据文件名
TIME_FORMAT = "%Y-%m-%d %H:%M"  # 全项目统一的时间格式


@dataclass
class Task:
    """一条任务提醒。"""
    id: str                 # 用来区分任务的短编号
    title: str              # 任务名称
    remind_at: str          # 提醒时间（字符串，方便直接写进 JSON）
    created_at: str         # 创建时间
    notified: bool = False  # 是否已经弹过提醒，防止重复弹窗

    def display(self):
        """返回列表框里显示的那一行文字。"""
        tag = " [已提醒]" if self.notified else ""
        return f"{self.remind_at}  {self.title}{tag}"


class TaskStore:
    """只做一件事：读写 tasks.json。界面不直接碰文件。"""

    def __init__(self, path=DATA_FILE):
        self.path = path

    def load(self):
        """启动时把任务读回来。文件不存在或坏了，就当没有任务。"""
        if not os.path.exists(self.path):
            return []
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return [Task(**item) for item in data]
        except (json.JSONDecodeError, TypeError):
            return []

    def save(self, tasks):
        """把整个任务列表写回文件。"""
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump([asdict(t) for t in tasks], f, ensure_ascii=False, indent=2)

    def add(self, tasks, title, remind_at):
        """新建一条任务，加进列表并立刻存盘。"""
        task = Task(
            id=uuid.uuid4().hex[:8],
            title=title,
            remind_at=remind_at,
            created_at=datetime.now().strftime(TIME_FORMAT),
        )
        tasks.append(task)
        self.save(tasks)
        return task

    def delete(self, tasks, task_id):
        """按编号删除任务，返回是否真的删掉了一条。"""
        old_count = len(tasks)
        tasks[:] = [t for t in tasks if t.id != task_id]
        if len(tasks) < old_count:
            self.save(tasks)
            return True
        return False
