import os
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
from torrent_renamer import TorrentRenamer

class TorrentRenamerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Torrent文件重命名工具")
        self.root.geometry("600x500")
        self.root.resizable(True, True)

        # 设置中文字体支持
        self.font = ("Microsoft YaHei UI", 10)

        # 创建TorrentRenamer实例
        self.renamer = TorrentRenamer()

        # 创建文件路径选择部分
        self.create_file_selection()

        # 创建处理按钮
        self.create_process_buttons()

        # 创建日志显示区域
        self.create_log_area()

    def create_file_selection(self):
        # 文件选择框架
        file_frame = tk.LabelFrame(self.root, text="文件/文件夹选择", font=self.font)
        file_frame.pack(fill="x", expand=False, padx=10, pady=5)

        # 单个文件选择
        tk.Label(file_frame, text="单个文件:", font=self.font).grid(row=0, column=0, sticky="w", padx=5, pady=5)

        self.file_path_var = tk.StringVar()
        tk.Entry(file_frame, textvariable=self.file_path_var, width=40, font=self.font).grid(row=0, column=1, padx=5, pady=5, sticky="ew")

        tk.Button(file_frame, text="浏览...", command=self.browse_file, font=self.font).grid(row=0, column=2, padx=5, pady=5)

        # 文件夹选择
        tk.Label(file_frame, text="文件夹:", font=self.font).grid(row=1, column=0, sticky="w", padx=5, pady=5)

        self.folder_path_var = tk.StringVar()
        tk.Entry(file_frame, textvariable=self.folder_path_var, width=40, font=self.font).grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        tk.Button(file_frame, text="浏览...", command=self.browse_folder, font=self.font).grid(row=1, column=2, padx=5, pady=5)

        # 设置列权重，使输入框可拉伸
        file_frame.columnconfigure(1, weight=1)

    def create_process_buttons(self):
        # 按钮框架
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(fill="x", expand=False, padx=10, pady=5)

        tk.Button(btn_frame, text="处理单个文件", command=self.process_file, font=self.font, width=15).pack(side="left", padx=5)
        tk.Button(btn_frame, text="处理文件夹", command=self.process_folder, font=self.font, width=15).pack(side="left", padx=5)
        tk.Button(btn_frame, text="清除日志", command=self.clear_log, font=self.font, width=15).pack(side="left", padx=5)
        tk.Button(btn_frame, text="退出", command=self.root.quit, font=self.font, width=15).pack(side="right", padx=5)

    def create_log_area(self):
        # 日志框架
        log_frame = tk.LabelFrame(self.root, text="处理日志", font=self.font)
        log_frame.pack(fill="both", expand=True, padx=10, pady=5)

        self.log_area = scrolledtext.ScrolledText(log_frame, font=self.font, wrap=tk.WORD)
        self.log_area.pack(fill="both", expand=True, padx=5, pady=5)
        self.log_area.config(state=tk.DISABLED)

    def browse_file(self):
        file_path = filedialog.askopenfilename(
            title="选择torrent文件",
            filetypes=[("Torrent文件", "*.torrent"), ("所有文件", "*.*")]
        )
        if file_path:
            self.file_path_var.set(file_path)
            # 清除文件夹路径
            self.folder_path_var.set("")

    def browse_folder(self):
        folder_path = filedialog.askdirectory(title="选择文件夹")
        if folder_path:
            self.folder_path_var.set(folder_path)
            # 清除文件路径
            self.file_path_var.set("")

    def log(self, message):
        """向日志区域添加消息"""
        self.log_area.config(state=tk.NORMAL)
        self.log_area.insert(tk.END, message + "\n")
        self.log_area.see(tk.END)
        self.log_area.config(state=tk.DISABLED)
        # 更新UI
        self.root.update_idletasks()

    def process_file(self):
        """处理单个文件"""
        file_path = self.file_path_var.get().strip()
        if not file_path:
            messagebox.showwarning("警告", "请选择一个torrent文件")
            return

        if not os.path.isfile(file_path) or not file_path.lower().endswith('.torrent'):
            messagebox.showerror("错误", f"'{file_path}' 不是有效的torrent文件")
            return

        self.log(f"开始处理文件: {file_path}")
        success, message = self.renamer.rename_torrent_file(file_path)
        self.log(f"处理结果: {message}")

        if success:
            messagebox.showinfo("成功", message)
        else:
            messagebox.showerror("失败", message)

    def process_folder(self):
        """处理文件夹"""
        folder_path = self.folder_path_var.get().strip()
        if not folder_path:
            messagebox.showwarning("警告", "请选择一个文件夹")
            return

        if not os.path.isdir(folder_path):
            messagebox.showerror("错误", f"'{folder_path}' 不是有效的目录")
            return

        self.log(f"开始处理文件夹: {folder_path}")
        # 重写process_folder方法以捕获输出
        torrent_files = [f for f in os.listdir(folder_path) if f.lower().endswith('.torrent')]
        total = len(torrent_files)
        success_count = 0
        fail_count = 0

        self.log(f"找到 {total} 个torrent文件")

        for i, file_name in enumerate(torrent_files, 1):
            file_path = os.path.join(folder_path, file_name)
            self.log(f"处理文件 {i}/{total}: {file_name}")

            success, message = self.renamer.rename_torrent_file(file_path)
            self.log(f"  {message}")

            if success:
                success_count += 1
            else:
                fail_count += 1

        self.log(f"处理完成: {success_count} 成功, {fail_count} 失败")
        messagebox.showinfo("完成", f"处理完成: {success_count} 成功, {fail_count} 失败")

    def clear_log(self):
        """清除日志区域"""
        self.log_area.config(state=tk.NORMAL)
        self.log_area.delete(1.0, tk.END)
        self.log_area.config(state=tk.DISABLED)

if __name__ == "__main__":
    root = tk.Tk()
    app = TorrentRenamerGUI(root)
    root.mainloop()