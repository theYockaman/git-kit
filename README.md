# git-utility

A Git repository management tool that simplifies installation, configuration, and management of GitHub repositories on Ubuntu/Debian systems.

## Features

- **Dual-Mode Operation**: Interactive whiptail menu or direct CLI commands
- **Repository Management**: Install, pull, push, and delete GitHub repositories
- **Git Configuration**: Easy setup of Git credentials and settings
- **History Cleanup**: Clean and reset repository history when needed
- **Backup Integration**: Works with centralized backup system using `/etc/nas-utility.conf`
- **Safe Operations**: Built-in error handling and user confirmations

## Installation 

### Ubuntu/Debian
```bash
sudo curl -s https://raw.githubusercontent.com/theYockaman/git-utility/main/ubuntu/install.sh | sudo bash
```

After installation, the `git-utility` command will be available system-wide.

## Usage

### Interactive Menu Mode

Launch the interactive whiptail menu:

```bash
git-utility --whiptail
```

The menu provides the following options:
- **Install Repository**: Clone a GitHub repository to `/opt/github`
- **Pull Repository**: Pull latest changes from a repository
- **Push Repository**: Push local changes to remote
- **Config Git**: Configure Git username, email, and Personal Access Token
- **Clean History**: Reset repository history (creates fresh orphan branch)
- **Delete**: Uninstall git-utility from the system
- **Exit**: Close the menu

### CLI Mode

Run commands directly without the interactive menu:

```bash
# Show help
git-utility --help

# Install a repository
git-utility install-repo <owner> <repo>
git-utility install-repo theYockaman git-utility

# Pull repository updates
git-utility pull-repo <repo>
git-utility pull-repo git-utility

# Push repository changes
git-utility push-repo <repo>
git-utility push-repo git-utility

# Configure Git settings
git-utility config-git [username] [email] [pat]
git-utility config-git "John Doe" "john@example.com" "ghp_token123"

# Clean repository history
git-utility clean-history <repo> [description]
git-utility clean-history git-utility "Initial commit"

# Uninstall git-utility
git-utility delete
```

### Default Behavior

Running `git-utility` without arguments shows the help message. Use `--whiptail` flag to launch the interactive menu.

## Backup Integration

git-utility integrates with the centralized backup system used by nas-utility:

### Configuration

The backup system uses:
- **`/etc/nas-utility.conf`**: Contains `BACKUP_DIR` configuration
- **`/etc/backup_dirs.list`**: Registry of directories to backup

### Repository Backup

Repositories installed via git-utility are stored in `/opt/github/` and can be added to the backup system:

```bash
# Add repository to backup list
echo "/opt/github/my-repo" | sudo tee -a /etc/backup_dirs.list

# The backup system will include this directory in scheduled backups
```

### Backup Workflow

1. Install repositories using git-utility
2. Register repository paths in `/etc/backup_dirs.list`
3. The centralized backup system (nas-utility) backs up registered paths to `BACKUP_DIR`
4. Repositories are safely backed up along with other system data

## Repository Structure

- `/opt/github/`: Default location for installed repositories
- `/usr/local/bin/git-utility`: Main executable script
- `/usr/local/lib/git-utility/`: Library functions and utilities

## Requirements

- Ubuntu/Debian Linux
- Git (automatically installed if missing)
- Whiptail (automatically installed if missing)
- Sudo privileges for installation and repository management

## Development

### Running from Source

The script supports running from the repository without installation:

```bash
cd /path/to/git-utility
./ubuntu/bin/git-utility --help
```

### Testing

Tests are located in `ubuntu/tests/`:

```bash
bash ubuntu/tests/test_install_git.sh
```

## Future Enhancements

- [ ] Support for additional Git hosting platforms
- [ ] Automated backup scheduling integration
- [ ] Repository status dashboard
- [ ] Batch operations for multiple repositories
- [ ] Advanced history management options
