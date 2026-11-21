"""
package_submission.py - Packages the project cleanly into Code.zip,
excluding .env, virtual environments, cache files, and git directories.
"""

import os
import zipfile

ZIP_FILENAME = "Code.zip"

EXCLUDE_DIRS = {
    ".git",
    "venv",
    ".venv",
    "env",
    "__pycache__",
    ".pytest_cache",
    ".idea",
    ".vscode",
    "temp_renders"
}

EXCLUDE_FILES = {
    ".env",
    "test_pil.png",
    "Code.zip"
}


def package_project():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    zip_path = os.path.join(base_dir, ZIP_FILENAME)

    if os.path.exists(zip_path):
        os.remove(zip_path)

    print(f"Creating {ZIP_FILENAME} from {base_dir}...")
    file_count = 0

    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(base_dir):
            # Prune excluded directories
            dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]

            for file in files:
                if file in EXCLUDE_FILES or file.endswith(".pyc") or file.endswith(".zip"):
                    continue
                
                full_path = os.path.join(root, file)
                rel_path = os.path.relpath(full_path, base_dir)
                zipf.write(full_path, rel_path)
                file_count += 1

    size_kb = os.path.getsize(zip_path) / 1024
    print(f"Successfully packaged {file_count} files into {ZIP_FILENAME} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    package_project()
