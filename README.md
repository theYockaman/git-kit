# git-utility
> A git utility package for easier installation and management of GitHub repositories.

## Installation 

### Ubuntu/Debian
```bash
sudo curl -s https://raw.githubusercontent.com/theYockaman/git-utility/main/ubuntu/install.sh | sudo bash
```

## Usage

git-utility supports two modes of operation: interactive (whiptail) mode and CLI mode.

### Interactive Mode (Whiptail)

Launch the interactive menu by running without arguments or with the `--whiptail` flag:

```bash
git-utility
# or
git-utility --whiptail
```

This will present a menu with the following options:
- Install Repository
- Pull Repository
- Push Repository
- Config Git
- Clean History
- Delete
- Exit

### CLI Mode

Use git-utility from the command line with the following commands:

```bash
# Install a repository
git-utility install-repo [owner] [repo]

# Pull changes from a repository
git-utility pull-repo [repo]

# Push changes to a repository
git-utility push-repo [repo]

# Configure Git credentials
git-utility config-git [username] [email] [PAT]

# Clean repository history
git-utility clean-history [repo] [description]

# Delete git-utility
git-utility delete

# Exit
git-utility quit
```

**Note:** When arguments are not provided, the utility will prompt for them interactively using whiptail dialogs.

## Features

- **Dual Mode Operation**: Choose between interactive menu or command-line interface
- **Git Configuration**: Easy setup of Git credentials using Personal Access Tokens (PAT)
- **Repository Management**: Clone, pull, and push repositories with ease
- **History Cleaning**: Reset repository history with a single command
- **Safe Operations**: Interactive prompts when arguments are missing

## Development

### Testing

Run the test suite:
```bash
bash ubuntu/tests/test_install_git.sh
```

## Functions to be Added
- [ ] Deletion of a Repository
- [ ] Double Check Parameter Runs 
- [ ] Make Better Tests