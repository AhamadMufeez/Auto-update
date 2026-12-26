
"""Settings for the daily updater. Edit this file, not updater.py."""

# File to update, relative to the repository root.
TARGET_FILE = "data/data.txt"

# Timezone used for the date and time written into the file.
TIMEZONE = "Asia/Kolkata"

# "append"    : add one new line per day and keep existing content.
# "overwrite" : replace the WHOLE target file with one line.
UPDATE_MODE = "append"

# Text written after the date. Available placeholders: {date}, {time}, {day}
MESSAGE_TEMPLATE = "Automatic update on {day}"

# Append mode only: how many daily entries to keep (0 = keep all).
MAX_ENTRIES = 365
