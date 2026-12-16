"""Set Git's identity and store a GitHub personal access token for HTTPS."""

from __future__ import annotations

from dataclasses import dataclass

from .runner import Runner

__all__ = ["GitIdentity", "configure_git"]

GITHUB_HOST = "github.com"
TOKEN_USER = "x-access-token"


@dataclass(frozen=True, slots=True)
class GitIdentity:
    """Who commits, and the token Git sends to GitHub over HTTPS."""

    username: str
    email: str
    token: str

    def __repr__(self) -> str:
        return f"GitIdentity(username={self.username!r}, email={self.email!r}, token='****')"


def configure_git(identity: GitIdentity, *, runner: Runner) -> str:
    """Set ``user.name`` and ``user.email`` globally and store the token for github.com.

    If no credential helper is set, it sets ``store``, which keeps the token unencrypted in
    ``~/.git-credentials``. Any other helper (manager, osxkeychain, libsecret) is kept. The token
    goes to the helper on standard input, never on a command line, and is masked in the output.

    Returns:
        The credential helper in use.
    """
    for field, value in (("username", identity.username), ("email", identity.email)):
        if not value:
            raise ValueError(f"config-git needs a {field}")
    if not identity.token:
        raise ValueError("config-git needs a GitHub personal access token")

    runner.run(["git", "config", "--global", "user.name", identity.username])
    runner.run(["git", "config", "--global", "user.email", identity.email])

    _, helper = runner.capture(["git", "config", "--global", "credential.helper"])
    if not helper:
        helper = "store"
        runner.run(["git", "config", "--global", "credential.helper", helper])
        runner.say(
            "Credential helper set to 'store': the token is saved unencrypted in "
            "~/.git-credentials. Set another helper (manager, osxkeychain) to change that."
        )

    entry = (
        f"protocol=https\nhost={GITHUB_HOST}\nusername={TOKEN_USER}\npassword={identity.token}\n\n"
    )
    runner.run(["git", "credential", "approve"], stdin=entry)
    return helper
