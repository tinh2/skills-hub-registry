# automation-builder templates

## Cron translations

   | User says | Cron expression | Explanation |
   |---|---|---|
   | "Every hour" | `0 * * * *` | "Runs at the start of every hour (1:00, 2:00, 3:00...)" |
   | "Every Monday at 9am" | `0 9 * * 1` | "Runs every Monday at exactly 9:00 AM" |
   | "Every 5 minutes" | `*/5 * * * *` | "Runs every 5 minutes, around the clock" |
   | "Every day at midnight" | `0 0 * * *` | "Runs once a day at midnight" |
   | "Every weekday at 8am" | `0 8 * * 1-5` | "Runs Monday through Friday at 8:00 AM" |
   | "Twice a day" | `0 9,17 * * *` | "Runs at 9:00 AM and 5:00 PM every day" |

## macOS LaunchAgent plist

   ```xml
   <?xml version="1.0" encoding="UTF-8"?>
   <!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
   <plist version="1.0">
   <dict>
       <key>Label</key>
       <string>com.user.automation-name</string>
       <key>ProgramArguments</key>
       <array>
           <string>/bin/bash</string>
           <string>/Users/username/automations/automation-name/run.sh</string>
       </array>
       <key>StartInterval</key>
       <integer>3600</integer>
       <key>StandardOutPath</key>
       <string>/Users/username/automations/automation-name/logs/stdout.log</string>
       <key>StandardErrorPath</key>
       <string>/Users/username/automations/automation-name/logs/stderr.log</string>
       <key>RunAtLoad</key>
       <true/>
   </dict>
   </plist>
   ```

## Shell script template (error handling, lockfile, retry)

   ```bash
   #!/usr/bin/env bash
   set -euo pipefail

   SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
   LOCK_FILE="$SCRIPT_DIR/logs/.lock"
   LOG_FILE="$SCRIPT_DIR/logs/execution.log"

   # Load configuration
   source "$SCRIPT_DIR/config.env"

   # Logging helper
   log() { echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" >> "$LOG_FILE"; }

   # Lockfile guard -- prevents double-runs
   if [ -f "$LOCK_FILE" ]; then
       log "SKIPPED: Already running (lockfile exists)"
       exit 0
   fi
   trap 'rm -f "$LOCK_FILE"' EXIT
   touch "$LOCK_FILE"

   # Retry helper -- tries a command up to N times
   retry() {
       local max_attempts=$1; shift
       local attempt=1
       while [ $attempt -le $max_attempts ]; do
           if "$@"; then
               return 0
           fi
           log "RETRY: Attempt $attempt/$max_attempts failed, waiting 5s..."
           sleep 5
           attempt=$((attempt + 1))
       done
       return 1
   }

   # === YOUR AUTOMATION LOGIC GOES HERE ===

   log "SUCCESS: Automation completed"
   ```

## Jargon translations

| Technical term | Say this instead |
|---|---|
| Cron / cron job | A built-in scheduler on your computer (like a recurring alarm) |
| Webhook | A URL that receives notifications (like a digital mailbox) |
| API | A way for apps to talk to each other (like a translator between services) |
| Shell script | A list of instructions your computer follows step by step |
| Environment variable | A setting stored outside the script (like a sticky note with a password) |
| SMTP | The system that delivers emails (like a post office for the internet) |
| curl | A built-in tool that can visit any website from the command line |
| Lockfile | A "do not disturb" sign that prevents the automation from running twice at once |
| Daemon / service | A program that runs quietly in the background |
| Pipe | Passing data from one step to the next (like a conveyor belt) |
| Exit code | A thumbs-up or thumbs-down signal that tells you if a step worked |
| Log file | A diary where the automation writes down what it did |
| Token / API key | A password that lets your automation talk to another service |
| Regex | A pattern for finding specific text (like a word search puzzle) |
| JSON | A format for structured data (like a neatly organized form) |
| Timeout | How long to wait before giving up (like hanging up after too many rings) |
| Retry | Trying again after a failure (like redialing a busy phone number) |

## Monitoring cheatsheet

3. **A monitoring cheatsheet** -- Quick commands the user can copy-paste:
   > "Here are some handy commands you can run anytime:
   >
   > **Check if the automation is running:**
   > `launchctl list | grep com.user.automation-name`
   >
   > **View the last 20 log entries:**
   > `tail -20 ~/automations/automation-name/logs/execution.log`
   >
   > **Pause the automation:**
   > `launchctl unload ~/Library/LaunchAgents/com.user.automation-name.plist`
   >
   > **Resume the automation:**
   > `launchctl load ~/Library/LaunchAgents/com.user.automation-name.plist`
   >
   > **Run it manually right now:**
   > `bash ~/automations/automation-name/run.sh`
   >
   > **Change settings (like URL or schedule):**
   > Edit `~/automations/automation-name/config.env` in any text editor"
