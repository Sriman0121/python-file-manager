"""
Smart File Organizer
A small Python utility to organize files inside a folder.
Sorts files into categories based on extension, allows a dry-run
preview, and logs operations during real runs.
"""

from pathlib import Path
import shutil
from datetime import datetime

# Basic mapping of file types to folders.
# This can be adjusted anytime depending on user needs.
FILE_CATEGORIES = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp"],
    "Documents": [".pdf", ".doc", ".docx", ".txt", ".ppt", ".pptx", ".xls", ".xlsx"],
    "Videos": [".mp4", ".mkv", ".avi", ".mov", ".flv", ".wmv"],
    "Music": [".mp3", ".wav", ".aac", ".flac", ".ogg"],
    "Archives": [".zip", ".rar", ".7z", ".tar", ".gz"],
    "Code": [".py", ".java", ".c", ".cpp", ".js", ".html", ".css", ".php", ".rb"]
}

def get_category_for_extension(extension: str) -> str:
    """
    Check which category a file belongs to based on its extension.
    If nothing matches, the file goes to the 'Others' category.
    """
    for category, extensions in FILE_CATEGORIES.items():
        if extension in extensions:
            return category
    return "Others"


def organize_folder(folder_path: Path, dry_run: bool) -> None:
    """
    Goes through every file in the given folder and places it
    inside a category-specific subfolder. In dry-run mode, only
    prints actions without performing any changes.
    """
    print(f"\n[INFO] Scanning folder: {folder_path}")
    print(f"[INFO] Mode: {'DRY RUN (no changes made)' if dry_run else 'NORMAL RUN (files will be moved)'}\n")

    # Store script name so the organizer doesn't move itself.
    try:
        script_name = Path(__file__).name
    except NameError:
        script_name = None

    file_count = 0

    # Keep track of how many files were moved under each category.
    moved_counts = {category: 0 for category in FILE_CATEGORIES.keys()}
    moved_counts["Others"] = 0

    # Prepare the log file (real run only).
    log_file_path = folder_path / "organizer_log.txt"
    log_file = None
    if not dry_run:
        log_file = open(log_file_path, "a", encoding="utf-8")
        log_file.write(f"\n=== Run at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ===\n")

    try:
        for item in folder_path.iterdir():

            # Ignore directories entirely.
            if item.is_dir():
                print(f"  SKIP : {item.name}  (not a file)")
                continue

            # Skip the Python script itself.
            if script_name and item.name == script_name:
                print(f"  SKIP : {item.name}  (this is the organizer script)")
                continue

            file_count += 1
            file_extension = item.suffix.lower()

            # Decide which category the file belongs to.
            category = get_category_for_extension(file_extension) if file_extension else "Others"

            printable_ext = file_extension if file_extension else "<no extension>"

            # Prepare the destination folder and path.
            target_dir = folder_path / category
            target_path = target_dir / item.name

            if dry_run:
                # Only show details; do not actually move anything.
                print(f"  FILE : {item.name}   (ext: {printable_ext})   (category: {category})")
                print(f"         -> Would move to: {target_path}")
            else:
                # Create category folder if it doesn't exist yet.
                target_dir.mkdir(exist_ok=True)

                # Move the file to its new location.
                shutil.move(str(item), str(target_path))
                moved_counts[category] += 1

                # Record the operation in the log file.
                if log_file is not None:
                    log_file.write(
                        f"MOVED: {item.name} | EXT: {printable_ext} | CAT: {category} | DEST: {target_path}\n"
                    )

                print(f"  FILE : {item.name}   (ext: {printable_ext})   (category: {category})")
                print(f"         -> Moved to: {target_path}")

    finally:
        # Close the log file safely.
        if log_file is not None:
            log_file.close()

    # Print summary after all files are processed.
    if file_count == 0:
        print("\n[INFO] No files found in this folder.")
    else:
        if dry_run:
            print(f"\n[INFO] Dry run completed. Files that would be organized: {file_count}")
        else:
            print("\n[INFO] Summary:")
            for category, count in moved_counts.items():
                if count > 0:
                    print(f"  {category:<9}: {count} file(s)")

            print(f"\n[INFO] Total files organized: {file_count}")
            print(f"[INFO] Details logged to: {log_file_path}")


def main() -> None:
    """
    Collects folder path from the user, verifies it, and
    decides whether to run in preview mode or full mode.
    """
    print("=== Smart File Organizer ===")
    folder_input = input("Enter the path of the folder you want to organize:\n> ").strip()

    if not folder_input:
        print("[ERROR] No folder path provided. Exiting.")
        return

    folder_path = Path(folder_input).expanduser().resolve()

    # Verify the folder exists and is valid.
    if not folder_path.exists():
        print(f"[ERROR] The path does not exist: {folder_path}")
        return

    if not folder_path.is_dir():
        print(f"[ERROR] The path is not a folder: {folder_path}")
        return

    # Ask whether user wants preview or actual run.
    mode_input = input("Do you want a dry run (preview only, no changes)? [y/n]: ").strip().lower()
    dry_run = mode_input == "y"

    organize_folder(folder_path, dry_run)


if __name__ == "__main__":
    main()
