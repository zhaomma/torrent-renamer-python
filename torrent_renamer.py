import os
import os
import argparse

# 不需要re模块，已移除

class TorrentRenamer:
    def __init__(self):
        pass

    def get_torrent_task_name(self, file_path):
        """从torrent文件中提取任务名"""
        try:
            with open(file_path, 'rb') as f:
                content = f.read()

                # 查找info字典的起始位置
                info_start = content.find(b'4:info')
                if info_start == -1:
                    print(f"在文件 {file_path} 中未找到info部分")
                    return "未知任务名"

                # 跳过'4:info'标记
                info_start += 6

                # 尝试查找任务名
                # 查找各种可能的name字段格式
                possible_name_fields = [b'6:name', b'5:name', b'4:name']
                task_name = None

                for name_field in possible_name_fields:
                    name_start = content.find(name_field, info_start)
                    if name_start != -1:
                        # 跳过name字段标记
                        name_start += len(name_field)

                        # 读取名称长度
                        len_start = name_start
                        while len_start < len(content) and content[len_start] in b'0123456789':
                            len_start += 1

                        if len_start > name_start and len_start < len(content) and content[len_start] == ord(b':'):
                            try:
                                len_str = content[name_start:len_start].decode('ascii')
                                if len_str.isdigit():
                                    name_length = int(len_str)
                                    name_start = len_start + 1
                                    name_end = name_start + name_length
                                    if name_end <= len(content):
                                        task_name = content[name_start:name_end].decode('utf-8', errors='replace')
                                        break
                            except Exception as e:
                                print(f"解析名称长度时出错: {e}")

                # 如果找到了任务名
                if task_name:
                    # 过滤无效字符
                    invalid_chars = '<>:\"/|?*'
                    for char in invalid_chars:
                        task_name = task_name.replace(char, '_')
                    # 限制长度
                    if len(task_name) > 100:
                        task_name = task_name[:97] + '...'
                    return task_name
                else:
                    print(f"在文件 {file_path} 中未找到name字段")
                    return "未知任务名"
        except Exception as e:
            print(f"读取torrent文件时出错: {e}")
            return "未知任务名"

    def calculate_crc32(self, file_path):
        """计算文件的CRC32值"""
        try:
            crc = 0xFFFFFFFF
            with open(file_path, 'rb') as f:
                while True:
                    chunk = f.read(4096)
                    if not chunk:
                        break
                    for byte in chunk:
                        crc ^= byte
                        for _ in range(8):
                            if crc & 1:
                                crc = (crc >> 1) ^ 0xEDB88320
                            else:
                                crc = crc >> 1
            crc ^= 0xFFFFFFFF
            return f"{crc:08x}"
        except Exception as e:
            print(f"计算CRC32时出错: {e}")
            return "error"

    def rename_torrent_file(self, file_path):
        """重命名torrent文件"""
        # 获取任务名
        task_name = self.get_torrent_task_name(file_path)
        if task_name == "未知任务名":
            return False, "无法获取任务名"

        # 计算CRC32
        crc32 = self.calculate_crc32(file_path)
        if crc32 == "error":
            return False, "CRC32计算失败"

        # 创建新文件名
        new_file_name = f"{task_name} [{crc32}].torrent"
        new_file_path = os.path.join(os.path.dirname(file_path), new_file_name)

        # 确保文件名不重复
        counter = 1
        while os.path.exists(new_file_path):
            new_file_name = f"{task_name} [{crc32}] ({counter}).torrent"
            new_file_path = os.path.join(os.path.dirname(file_path), new_file_name)
            counter += 1

        try:
            # 重命名文件
            os.rename(file_path, new_file_path)
            return True, f"重命名成功: {new_file_name}"
        except Exception as e:
            return False, f"重命名失败: {e}"

    def process_folder(self, folder_path):
        """处理文件夹中的所有torrent文件"""
        if not os.path.exists(folder_path):
            print(f"错误: 文件夹 '{folder_path}' 不存在。")
            return

        torrent_files = [f for f in os.listdir(folder_path) if f.lower().endswith('.torrent')]
        total = len(torrent_files)
        success_count = 0
        fail_count = 0

        print(f"找到 {total} 个torrent文件")

        for i, file_name in enumerate(torrent_files, 1):
            file_path = os.path.join(folder_path, file_name)
            print(f"处理文件 {i}/{total}: {file_name}")

            success, message = self.rename_torrent_file(file_path)
            print(f"  {message}")

            if success:
                success_count += 1
            else:
                fail_count += 1

        print(f"处理完成: {success_count} 成功, {fail_count} 失败")


def main():
    parser = argparse.ArgumentParser(description='Torrent文件重命名工具')
    parser.add_argument('-f', '--file', help='单个torrent文件路径')
    parser.add_argument('-d', '--directory', help='包含torrent文件的目录路径')
    args = parser.parse_args()

    renamer = TorrentRenamer()

    if args.file:
        if os.path.isfile(args.file) and args.file.lower().endswith('.torrent'):
            success, message = renamer.rename_torrent_file(args.file)
            print(f"处理结果: {message}")
        else:
            print(f"错误: '{args.file}' 不是有效的torrent文件")
    elif args.directory:
        if os.path.isdir(args.directory):
            renamer.process_folder(args.directory)
        else:
            print(f"错误: '{args.directory}' 不是有效的目录")
    else:
        parser.print_help()


if __name__ == '__main__':
    main()