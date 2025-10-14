#!/usr/bin/env bash

set -euo pipefail
IFS=$'\n\t'

# ----------------------
# Global Argument Parsing
# ----------------------
parse_global_args() {
    # Parse arguments to set WHIPTAIL mode and collect remaining args
    while [[ $# -gt 0 ]]; do
        case "$1" in
            --whiptail)
                WHIPTAIL=true
                shift
                ;;
            --help|-h)
                show_help
                exit 0
                ;;
            *)
                ARGS+=("$1")
                shift
                ;;
        esac
    done
}

show_help() {
    cat << EOF
git-utility - Git Repository Management Tool

USAGE:
    git-utility [OPTIONS] [COMMAND] [ARGS...]

OPTIONS:
    --whiptail          Launch interactive whiptail menu
    --help, -h          Show this help message

COMMANDS:
    install-repo <owner> <repo>     Install a GitHub repository
    pull-repo <repo>                Pull updates for a repository
    push-repo <repo>                Push changes for a repository
    config-git [username] [email] [pat]  Configure Git settings
    clean-history <repo> [desc]     Clean repository history
    delete                          Uninstall git-utility

EXAMPLES:
    # Launch interactive menu
    git-utility --whiptail

    # Install a repository
    git-utility install-repo theYockaman git-utility

    # Pull repository updates
    git-utility pull-repo git-utility

    # Configure Git
    git-utility config-git

BACKUP INTEGRATION:
    git-utility can integrate with the centralized backup system:
    - BACKUP_DIR is configured via /etc/nas-utility.conf
    - Repositories can be registered in /etc/backup_dirs.list
    - Each installed repository in /opt/github can be backed up

EOF
}

# ----------------------
# Command Functions
# ----------------------
install_repository(){
    source /usr/local/lib/git-utility/install_repository.sh
}

pull_repository(){
    source /usr/local/lib/git-utility/pull_repository.sh
}

push_repository(){
    source /usr/local/lib/git-utility/push_repository.sh
}

exit_program() {
    echo "Exiting program."
    exit 0
}

config_git() {
    source /usr/local/lib/git-utility/config_git.sh
}

delete_app() {
    source /usr/local/lib/git-utility/delete_app.sh
}

clean_history() {
    source /usr/local/lib/git-utility/clean_history.sh
}

# ----------------------
# Utility Functions
# ----------------------
log_info() {
    echo "[INFO] $*"
}

log_error() {
    echo "[ERROR] $*" >&2
}