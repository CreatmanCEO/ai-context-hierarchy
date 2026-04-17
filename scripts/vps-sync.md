# /vps-sync — VPS Code Sync Command Template

Copy this to your AI agent's commands directory and customize the server map.

## Usage
- `/vps-sync` — sync all servers
- `/vps-sync server-1` — sync specific server
- `/vps-sync --diff` — show changes without replacing

## Server Map (customize this)

| Name | IP | SSH Key | Remote Dir | Local Mirror |
|------|-----|---------|-----------|-------------|
| server-1 | x.x.x.x | ~/.ssh/key1 | /root/project-a/ | ~/projects/a-vps/ |
| server-2 | y.y.y.y | ~/.ssh/key2 | /var/www/app/ | ~/projects/b-vps/ |

## Sync Procedure

For each server mapping:

1. Archive remote directory:
   ```bash
   ssh -i <KEY> root@<IP> "cd <REMOTE_DIR> && tar czf /tmp/<name>.tar.gz --exclude='__pycache__' --exclude='.git' --exclude='.venv' --exclude='node_modules' --exclude='*.db' --exclude='.env' ."
   ```

2. Download:
   ```bash
   scp -i <KEY> root@<IP>:/tmp/<name>.tar.gz /tmp/
   ```

3. Extract and replace local mirror

4. Clean up: `ssh ... "rm /tmp/<name>.tar.gz"`

## After Sync

Run graphify update to reflect changes in the knowledge graph:
```
/graphify <project-path> --update
```

## Rules
- NEVER modify files on VPS — read-only sync
- NEVER include .env or *.db in sync
- If server unreachable (timeout 10s) — skip and continue
