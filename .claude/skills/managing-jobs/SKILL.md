---
name: managing-jobs
description: Install, pause, resume, revoke or check Demi Lena's background jobs (hourly journal email check, daily 21:03 reminder, daily 13:17 human-content study) that run headlessly via macOS launchd. Use when the user says "jobs status", "pause jobs", "stop the schedules", "revoke", "run the journal check now" or "show job logs".
disable-model-invocation: false
---

# Managing background jobs

The jobs run through macOS launchd, so they survive closing Claude and rebooting. Each run is a headless `claude -p` started by `tools/jobs/run-job.sh`. It runs with `--permission-mode dontAsk` and a per-job tool allowlist, so anything outside the list is denied without prompting.

| Job | When | Allowed to |
|---|---|---|
| `journal-check` | hourly at :23, 08:00–01:00 | read Demi's Gmail, label processed mail, write `inbox/` and `journal/`. **Cannot send email.** |
| `journal-reminder` | daily 21:03 | the above, plus send **one** reminder to `send_reminders_to` |
| `study` | daily 13:17 | Chrome (look-only Instagram study), write the research log and skill |

## Commands

Run these from the repo root. They take effect immediately.

```
tools/jobs/jobs.sh status                 # installed? paused? last log
tools/jobs/jobs.sh pause                  # kill switch: jobs stay scheduled but exit at once
tools/jobs/jobs.sh resume
tools/jobs/jobs.sh revoke [job]           # remove launchd agent(s) completely
tools/jobs/jobs.sh install [job]          # (re)install agent(s)
tools/jobs/jobs.sh run <job>              # run once now, print the log tail
tools/jobs/jobs.sh logs <job> [lines]     # today's log
```

- **Pause** is the quick, reversible stop. **Revoke** deletes the agents from `~/Library/LaunchAgents/com.demilena.*.plist`.
- Installing or revoking changes persistent system configuration, so confirm with the user before doing either, unless they asked for that exact action.

## Notes

- **Auth.** Unattended runs need a long-lived token. The user runs `claude setup-token` and adds `CLAUDE_CODE_OAUTH_TOKEN=…` to `.env` (gitignored). Never handle or print the token yourself.
- **Sleep.** If the Mac is asleep at a scheduled time, launchd runs the missed calendar job once on wake.
- **Logs.** Logs go to `logs/<job>/YYYY-MM-DD.log` (gitignored). Check them first when something seems off.
- **Cost.** Each run is a Claude call. An empty `journal-check` takes about 15 s and few tokens.
- **Duplicates.** Session-only `CronCreate` jobs for the same work duplicate the launchd jobs. Delete them once launchd is installed.
