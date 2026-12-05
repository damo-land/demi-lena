#!/bin/zsh
# Manage Demi Lena background jobs (macOS launchd).
# Usage: tools/jobs/jobs.sh install|revoke|pause|resume|status|run <job>|logs <job>
set -u
REPO="/Users/damo/code/demi-lena"
AGENTS="$HOME/Library/LaunchAgents"
PREFIX="com.demilena"
JOBS=(journal-check journal-reminder study draft engage)
RUNNER="$REPO/tools/jobs/run-job.sh"
UID_=$(id -u)
SEL=("${@:2}"); (( ${#SEL} == 0 )) && SEL=($JOBS)

calendar() { # job -> StartCalendarInterval XML
  case "$1" in
    journal-check)   # hourly at :23, 08:00-01:00 London-local
      echo "<array>"; for h in 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 0 1; do
        echo "<dict><key>Hour</key><integer>$h</integer><key>Minute</key><integer>23</integer></dict>"; done; echo "</array>" ;;
    journal-reminder) echo "<dict><key>Hour</key><integer>21</integer><key>Minute</key><integer>3</integer></dict>" ;;
    draft)            # Tue, Thu, Sat 12:41 -> drafts ready for evening approval
      echo "<array>"; for d in 2 4 6; do echo "<dict><key>Weekday</key><integer>$d</integer><key>Hour</key><integer>12</integer><key>Minute</key><integer>41</integer></dict>"; done; echo "</array>" ;;
    engage)           echo "<dict><key>Hour</key><integer>19</integer><key>Minute</key><integer>7</integer></dict>" ;;  # + random 0-90 min delay in run-job.sh
    study)            echo "<dict><key>Hour</key><integer>13</integer><key>Minute</key><integer>17</integer></dict>" ;;
  esac
}

plist() { # job -> path
  echo "$AGENTS/$PREFIX.$1.plist"
}

write_plist() {
  local job=$1
  cat > "$(plist $job)" <<P
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>$PREFIX.$job</string>
  <key>ProgramArguments</key><array><string>/bin/zsh</string><string>$RUNNER</string><string>$job</string></array>
  <key>WorkingDirectory</key><string>$REPO</string>
  <key>StartCalendarInterval</key>$(calendar $job)
  <key>StandardOutPath</key><string>$REPO/logs/launchd-$job.out</string>
  <key>StandardErrorPath</key><string>$REPO/logs/launchd-$job.err</string>
  <key>RunAtLoad</key><false/>
</dict></plist>
P
}

case "${1:-status}" in
  install)
    mkdir -p "$AGENTS" "$REPO/logs"
    for j in $SEL; do
      launchctl bootout gui/$UID_/$PREFIX.$j 2>/dev/null
      write_plist $j && launchctl bootstrap gui/$UID_ "$(plist $j)" && echo "installed $j"
    done ;;
  revoke|uninstall)
    for j in $SEL; do
      launchctl bootout gui/$UID_/$PREFIX.$j 2>/dev/null
      rm -f "$(plist $j)" && echo "revoked $j"
    done ;;
  pause)  touch "$REPO/.claude/jobs.paused" && echo "all jobs paused (still scheduled, they exit immediately)" ;;
  resume) rm -f "$REPO/.claude/jobs.paused" && echo "jobs resumed" ;;
  status)
    [[ -f "$REPO/.claude/jobs.paused" ]] && echo "STATE: PAUSED" || echo "STATE: active"
    for j in $JOBS; do
      if launchctl print gui/$UID_/$PREFIX.$j >/dev/null 2>&1; then
        last=$(ls -t "$REPO/logs/$j" 2>/dev/null | head -1)
        echo "$j: installed · last log: ${last:-none}"
      else echo "$j: not installed"; fi
    done ;;
  run)  "$RUNNER" "${2:?job}" && tail -20 "$REPO/logs/$2/$(date +%Y-%m-%d).log" ;;
  logs) tail -${3:-40} "$REPO/logs/${2:?job}/$(date +%Y-%m-%d).log" ;;
  *) echo "usage: $0 install|revoke|pause|resume|status|run <job>|logs <job>"; exit 2 ;;
esac
