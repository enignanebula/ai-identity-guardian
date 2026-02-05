#!/bin/bash
# Example cron job setup for AI Identity Guardian
# Add this to your crontab to run backups automatically

# Run backup every 4 hours
0 */4 * * * cd /path/to/your/ai/workspace && python ai_identity_guardian/quick_start.py >> /var/log/ai_identity_backup.log 2>&1

# Or with specific configuration:
0 */4 * * * cd /path/to/your/ai/workspace && python ai_identity_guardian/ai_identity_guardian.py --backup-name scheduled --framework openclaw >> /var/log/ai_identity_backup.log 2>&1
