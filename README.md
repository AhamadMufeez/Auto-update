# Auto-Updating Repository

A GitHub Actions workflow runs a Python script every day at 9:30 AM IST,
updates a file, then commits and pushes it. Your computer can be off.
It needs no server, personal access token or secret.

## Folder structure

```text
auto-updating-repository/
├── .github/workflows/daily-update.yml   # Schedule and commit steps
├── scripts/config.py                    # Settings
├── scripts/updater.py                   # Update logic
├── data/data.txt                        # File that gets updated
├── requirements.txt                     # Dependencies (none)
└── README.md
```

## Upload

On github.com, create a repository. For each file, choose
**Add file → Create new file**, type the full path (each `/` creates a
folder), paste the contents and commit to the default branch.

## Permissions

The workflow requests `contents: write`. If the push is still refused, go to
**Settings → Actions → General → Workflow permissions**, select
**Read and write permissions** and save.

## Run manually

Open **Actions → Daily Update → Run workflow**, choose the default branch
and confirm. A second run on the same day creates no commit in append mode.

## Change the schedule

Edit `cron` in `.github/workflows/daily-update.yml`.
The order is minute, hour, day, month, weekday.

| Cron | Runs (Asia/Kolkata) |
|---|---|
| `30 9 * * *` | Daily at 9:30 AM |
| `0 18 * * *` | Daily at 6:00 PM |
| `30 9 * * 1-5` | Monday to Friday at 9:30 AM |

The script adds at most one line per day in append mode.

## Change the target file

Edit `TARGET_FILE` in `scripts/config.py`, for example `"data/log.txt"`.
The workflow picks it up automatically, and a missing file is created.
**`overwrite` mode replaces the whole file**, so never point it at a file
you want to keep. The file must not be listed in `.gitignore`.

## Run locally (optional)

```bash
python scripts/updater.py
```

On Windows, you may first need `pip install tzdata`.

## Troubleshooting

Open **Actions**, click the failed run, then expand the red step.
Script errors start with `[updater] ERROR:`.

| Problem | Fix |
|---|---|
| Workflow not listed | Check the path is exactly `.github/workflows/daily-update.yml` on the default branch |
| `403` or `Permission denied` on push | Enable read and write permissions (above) |
| Push rejected by branch rules | Allow the workflow to push, or use a repository without that rule |
| Job shows "Skipped" | Run it from the default branch |
| Run is late or missing | GitHub can delay or drop scheduled runs when busy; run it manually |
| Schedule stopped after long inactivity | Re-enable the workflow in the Actions tab |
| `No changes to commit` | Normal if today's update already exists |
