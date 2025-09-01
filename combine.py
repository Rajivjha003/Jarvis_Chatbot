import os

def combine_code_files(root_dir: str, extensions: list, lines_per_file: int = 1500):
    root_dir = os.path.abspath(root_dir)
    output_dir = os.path.join(root_dir, 'CombinedFiles')
    os.makedirs(output_dir, exist_ok=True)

    print(f"📂 Scanning root directory: {root_dir}")
    file_count = 1
    line_count = 0
    content_buffer = []
    any_files_found = False

    for dirpath, dirnames, filenames in os.walk(root_dir):
        dirnames[:] = [d for d in dirnames if d not in ('migrations', 'CombinedFiles', '.venv', '__pycache__', 'logs', 'node_modules', '.next')]
        print(f"🔍 Checking directory: {dirpath}")

        for filename in filenames:
            if any(filename.endswith(ext) for ext in extensions):
                any_files_found = True
                filepath = os.path.join(dirpath, filename)
                print(f'📄 Reading file: {filepath}')

                try:
                    with open(filepath, 'r', encoding='utf-8') as infile:
                        header = f"\n\n// === File: {os.path.relpath(filepath, root_dir)} ===\n"
                        content_buffer.append(header)
                        line_count += header.count('\n')

                        for line in infile:
                            stripped = line.strip()
                            if not stripped or stripped.startswith(('#', '//')):
                                continue
                            content_buffer.append(line.rstrip())
                            line_count += 1

                            if line_count >= lines_per_file:
                                output_path = os.path.join(output_dir, f'combined_{file_count}.txt')
                                print(f'✏️ Writing to: {output_path}')
                                with open(output_path, 'w', encoding='utf-8') as outfile:
                                    outfile.write('\n'.join(content_buffer))
                                file_count += 1
                                line_count = 0
                                content_buffer = []

                except Exception as e:
                    print(f"❌ Error reading {filepath}: {e}")

    if content_buffer:
        output_path = os.path.join(output_dir, f'combined_{file_count}.txt')
        print(f'📄 Final write to: {output_path}')
        with open(output_path, 'w', encoding='utf-8') as outfile:
            outfile.write('\n'.join(content_buffer))

    if not any_files_found:
        print(f"⚠️ No matching files found in {root_dir}.")

# ✅ Example usage
if __name__ == "__main__":
    combine_code_files(
        root_dir=r'D:\AI WORK\Jarvis_Chatbot\jarvis-chat-ui',
        extensions=['.js', '.jsx', '.ts', '.tsx', '.py']  # Add more if needed
    )

# 'D:\AI WORK\Jarvis_Chatbot\jarvis_audio'
# D:\AI WORK\Jarvis_Chatbot\jarvis-chat-ui
# D:\AI WORK\Jarvis_Chatbot\app