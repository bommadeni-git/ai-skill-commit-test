---
name: commit-msg
description: Generate conventional commit
 message from staged changes.
---
# Commit Message Generator
1. Run git diff --staged --stat
2. Run git diff --staged for details
3. Generate: <type>(<scope>): <subject>
 Types: feat fix refactor docs test chore
4. Subject under 50 chars, body = WHY