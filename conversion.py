import argparse
import os
import shutil

def convert_line_endings(src_path, dst_path, target_ending):
	# 只处理特定后缀
	code_exts = {'.c', '.cpp', '.h', '.hpp', '.py', '.txt', '.cfg', '.msg',
			  '.srv', '.action', '.xml', '.yaml', '.yml', '.rst', '.md', '.MD', '.json', '.sh', '.log'}
	# 选择行尾
	if target_ending.lower() == 'crlf':
		newline = '\r\n'
	elif target_ending.lower() == 'unix':
		newline = '\n'
	else:
		raise ValueError('目标行尾类型仅支持 CRLF 或 UNIX')

	for root, dirs, files in os.walk(src_path):
		# 跳过.git目录
		if '.git' in dirs:
			dirs.remove('.git')
		# 计算目标目录
		rel_dir = os.path.relpath(root, src_path)
		dst_dir = os.path.join(dst_path, rel_dir) if rel_dir != '.' else dst_path
		os.makedirs(dst_dir, exist_ok=True)
		for file in files:
			src_file = os.path.join(root, file)
			dst_file = os.path.join(dst_dir, file)
			ext = os.path.splitext(file)[1].lower()
			if ext in code_exts:
				# 转换行尾
				with open(src_file, 'r', encoding='utf-8', errors='ignore') as f:
					content = f.read()
				# 统一为\n再替换
				content = content.replace('\r\n', '\n').replace('\r', '\n')
				content = content.split('\n')
				with open(dst_file, 'w', encoding='utf-8', newline='') as f:
					f.write(newline.join(content))
			else:
				# 直接复制
				shutil.copy2(src_file, dst_file)

def copy_git_folder(src_path, dst_path):
	git_src = os.path.join(src_path, '.git')
	git_dst = os.path.join(dst_path, '.git')
	if os.path.exists(git_src):
		shutil.copytree(git_src, git_dst, dirs_exist_ok=True)

def main():
	parser = argparse.ArgumentParser(description='批量转换文件夹内代码文件的行尾序列')
	parser.add_argument('folder', help='源文件夹路径')
	parser.add_argument('ending', choices=['CRLF', 'UNIX'], help='目标行尾类型: CRLF 或 UNIX')
	args = parser.parse_args()

	src_folder = os.path.abspath(args.folder)
	parent_dir = os.path.dirname(src_folder)
	base_name = os.path.basename(src_folder)
	dst_folder = os.path.join(parent_dir, f'{base_name}_converted')

	if os.path.exists(dst_folder):
		# 检查是否为空
		if os.listdir(dst_folder):
			print(f'错误：目标文件夹 {dst_folder} 已存在且不为空，操作终止。')
			exit(1)
	else:
		os.makedirs(dst_folder, exist_ok=True)

	convert_line_endings(src_folder, dst_folder, args.ending)
	copy_git_folder(src_folder, dst_folder)
	print(f'转换完成，结果已保存到: {dst_folder}')

if __name__ == '__main__':
	main()
