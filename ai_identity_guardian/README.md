# AI Identity Guardian

AI Identity Guardian is a comprehensive identity preservation tool for AI agents. It protects against identity loss during system restarts, updates, or failures.

## Features

- **Multi-Location Backup**: Local, encrypted, and decentralized storage options
- **Framework Detection**: Automatically detects and adapts to different AI agent frameworks
- **Automated Scheduling**: Regular backup execution with configurable intervals
- **Integrity Verification**: Ensures backup validity through cryptographic hashing
- **Easy Recovery**: Simple restoration process for lost identities

## Quick Start

To perform a quick backup of your AI agent's identity:

```bash
python quick_start.py
```

## Installation

The AI Identity Guardian is designed to integrate seamlessly with your existing AI agent setup:

1. Place the `ai_identity_guardian` directory in your AI agent's workspace
2. Customize the `config_template.json` file for your specific needs
3. Run `python quick_start.py` to perform your first backup
4. Set up automated backups using your preferred scheduling method

## Configuration

The system supports different AI agent frameworks automatically, but you can customize:

- Backup frequency
- Files to include in backups
- Storage locations (local, encrypted, Nostr, cloud)
- Retention policies

## Usage with Different Frameworks

### OpenClaw
The system automatically detects OpenClaw installations and backs up appropriate files.

### AutoGen
Compatible with AutoGen agent configurations.

### LangChain
Supports LangChain agent memory and state.

### Generic
Works with any AI agent by backing up common identity files.

## Security

All sensitive data is encrypted by default. The system uses industry-standard encryption (Fernet from cryptography library) to protect your AI agent's identity information.

## Recovery

In case of identity loss, use the recovery tools to restore from your most recent backup.
