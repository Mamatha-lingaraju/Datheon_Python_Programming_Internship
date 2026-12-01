import argparse
import logging
import os
import shutil
from pathlib import Path

# Map category folder names to the file extensions they hold
CATEGORIES = {
    "Documents": [".pdf", ".doc", ".docx", ".txt", ".md", ".csv", ".xls", ".xlsx", ".ppt", ".pptx"],
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp"],
    "Videos": [".mp4", ".mkv", ".avi", ".mov", ".wmv"],
    "Archives": [".zip", ".rar", ".7z", ".tar", ".gz"],
    "Code": [".py", ".js", ".html", ".css", ".java", ".cpp", ".c", ".json"],
}

# Reverse lookup: ".pdf" -> "Documents"
EXTENSION_MAP = {ext: folder for folder, exts in CATEGORIES.items() for ext in exts}

SCRIPT_NAME = Path(__file__).name
LOG_FILE = Path(__file__).with_name("organizer.log")  # saved next to the script
SKIP_NAMES = {SCRIPT_NAME, LOG_FILE.name}

logger = logging.getLogger("organizer")


def setup_logging():
    """Send log messages to both the console and organizer.log."""
    logger.setLevel(logging.INFO)
    fmt = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")

    file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    file_handler.setFormatter(fmt)
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(fmt)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)


def unique_path(dest_dir, filename):
    """Return a path that doesn't exist yet, such as 'report (1).pdf'."""
    candidate = dest_dir / filename
    stem, suffix = Path(filename).stem, Path(filename).suffix
    counter = 1
    while candidate.exists():
        candidate = dest_dir / f"{stem} ({counter}){suffix}"
        counter += 1
    return candidate


def organize(folder, dry_run=False):
    """Move each top-level file in folder into its category subfolder."""
    categories = list(CATEGORIES) + ["Others"]
    summary = {category: 0 for category in categories}
    stats = {"moved": 0, "errors": 0}

    try:
        with os.scandir(folder) as it:
            entries = [e for e in it if e.is_file() and e.name not in SKIP_NAMES]
    except PermissionError:
        logger.error("Cannot read %s (permission denied)", folder)
        stats["errors"] += 1
        return summary, stats

    for entry in entries:
        ext = Path(entry.name).suffix.lower()
        category = EXTENSION_MAP.get(ext, "Others")
        dest_dir = folder / category

        try:
            if dry_run:
                logger.info("[DRY RUN] Would move %s -> %s/", entry.name, category)
            else:
                dest_dir.mkdir(exist_ok=True)
                target = unique_path(dest_dir, entry.name)
                shutil.move(entry.path, target)
                if target.name != entry.name:
                    logger.info("Name collision: saved %s as %s", entry.name, target.name)
                logger.info("Moved %s -> %s/", entry.name, category)

            summary[category] += 1
            stats["moved"] += 1

        except PermissionError:
            logger.error("Permission denied, skipped %s", entry.name)
            stats["errors"] += 1
        except FileExistsError:
            logger.error("A file or folder already exists at the destination, skipped %s", entry.name)
            stats["errors"] += 1
        except OSError as error:
            logger.error("Could not move %s: %s", entry.name, error)
            stats["errors"] += 1

    return summary, stats


def print_summary(summary, stats, dry_run):
    logger.info("=" * 40)
    logger.info("DRY RUN SUMMARY" if dry_run else "EXECUTION SUMMARY")
    logger.info("=" * 40)
    for category, count in summary.items():
        if count:
            logger.info("  %-10s %d file(s)", category, count)
    logger.info("Total files %s: %d", "to relocate" if dry_run else "relocated", stats["moved"])
    logger.info("Errors: %d", stats["errors"])
    logger.info("=" * 40)


def main():
    parser = argparse.ArgumentParser(description="Sort files into category subfolders by extension.")
    parser.add_argument("folder", nargs="?", default=str(Path.home() / "Downloads"),
                        help="folder to organize (default: your Downloads folder)")
    parser.add_argument("--dry-run", action="store_true",
                        help="show what would be moved without moving anything")
    args = parser.parse_args()

    folder = Path(args.folder).expanduser().resolve()
    if not folder.is_dir():
        print(f"Error: {folder} is not a folder.")
        return

    setup_logging()
    logger.info("Organizing %s (dry run: %s)", folder, args.dry_run)
    summary, stats = organize(folder, args.dry_run)
    print_summary(summary, stats, args.dry_run)


if __name__ == "__main__":
    main()
