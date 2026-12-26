"""Update the target file once a day, according to config.py."""

import os
import re
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

# Python puts this script's folder on the import path, so this works
# when you run "python scripts/updater.py" from the repository root.
import config

REPO_ROOT = Path(__file__).resolve().parent.parent
ENTRY_PATTERN = re.compile(r"^\[\d{4}-\d{2}-\d{2}\] ")
PROTECTED_FOLDERS = {".git", ".github", "scripts"}


def log(message):
    print(f"[updater] {message}", flush=True)


def resolve_target():
    """Return the target path, refusing unsafe locations."""
    target = (REPO_ROOT / config.TARGET_FILE).resolve()
    if not target.is_relative_to(REPO_ROOT) or target == REPO_ROOT:
        raise ValueError("TARGET_FILE must be a file inside the repository")
    if target.relative_to(REPO_ROOT).parts[0] in PROTECTED_FOLDERS:
        raise ValueError("TARGET_FILE cannot be inside .git, .github or scripts")
    return target


def build_entry(now):
    date = now.strftime("%Y-%m-%d")
    message = config.MESSAGE_TEMPLATE.format(
        date=date, time=now.strftime("%H:%M"), day=now.strftime("%A")
    )
    if "\n" in message:
        raise ValueError("MESSAGE_TEMPLATE must be a single line")
    return f"[{date}] {message}"


def build_content(old_content, entry):
    """Return what the file should contain after this run."""
    if config.UPDATE_MODE == "overwrite":
        return entry + "\n"

    if config.UPDATE_MODE != "append":
        raise ValueError('UPDATE_MODE must be "append" or "overwrite"')

    lines = old_content.splitlines()
    today_prefix = entry.split(" ", 1)[0] + " "
    if any(line.startswith(today_prefix) for line in lines):
        return old_content  # already updated today

    lines.append(entry)

    if config.MAX_ENTRIES > 0:
        dated = [i for i, line in enumerate(lines) if ENTRY_PATTERN.match(line)]
        old = set(dated[: -config.MAX_ENTRIES])
        lines = [line for i, line in enumerate(lines) if i not in old]

    return "\n".join(lines) + "\n"


def report_target(target):
    """Tell the workflow which file to commit."""
    output_file = os.environ.get("GITHUB_OUTPUT")
    if output_file:
        with open(output_file, "a", encoding="utf-8") as handle:
            handle.write(f"target_file={target.relative_to(REPO_ROOT).as_posix()}\n")


def main():
    now = datetime.now(ZoneInfo(config.TIMEZONE))
    log(f"Started at {now:%Y-%m-%d %H:%M %Z}")

    target = resolve_target()
    log(f"Target: {config.TARGET_FILE} (mode: {config.UPDATE_MODE})")

    old_content = target.read_text(encoding="utf-8") if target.exists() else ""
    new_content = build_content(old_content, build_entry(now))

    if new_content == old_content:
        log("Nothing to change. File left untouched.")
    else:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(new_content, encoding="utf-8")
        log("File updated.")

    report_target(target)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        log(f"ERROR: {type(error).__name__}: {error}")
        sys.exit(1)
