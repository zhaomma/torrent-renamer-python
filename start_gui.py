#!/usr/bin/env python
# -*- coding: utf-8 -*-

import os
import sys
import tkinter as tk

# 将当前目录添加到Python路径
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.append(current_dir)

# 导入并运行GUI应用
try:
    from torrent_renamer_gui import TorrentRenamerGUI
    if __name__ == "__main__":
        root = tk.Tk()
        app = TorrentRenamerGUI(root)
        root.mainloop()
except ImportError as e:
    print(f"导入错误: {e}")
    print("请确保torrent_renamer_gui.py文件存在于同一目录下")
    input("按Enter键退出...")