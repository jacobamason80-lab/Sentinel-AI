"""Restore the bundled main branch to its one authorized public destination."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile

OWNER = "jacobamason80-lab"
REPO = OWNER + "/Sentinel-AI"
URL = "https://github.com/" + REPO + ".git"
BASE = "4134a6b2fa167581c074415cc8ee4eec27d9ffdc"


def run(*args, cwd=None):
    return subprocess.run(args, cwd=cwd, check=True, text=True, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE).stdout.strip()


def check_remote():
    info = json.loads(run("gh", "api", "--hostname", "github.com", "repos/" + REPO))
    if (info.get("full_name") != REPO or info.get("private") is not False
            or info.get("visibility") != "public" or info.get("fork") is not False
            or info.get("archived") is not False or info.get("permissions", {}).get("push") is not True):
        raise ValueError("Expected a writable public non-fork owned by " + OWNER)
    return info["id"]


def sync(bundle, create=False):
    if run("gh", "api", "--hostname", "github.com", "user", "--jq", ".login") != OWNER:
        raise ValueError("Wrong GitHub account")
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "checkout"
        run("git", "clone", "--no-checkout", "-b", "main", str(bundle.resolve(strict=True)), str(work))
        def git(*args):
            return run("git", "-c", "credential.helper=", "-c",
                       "credential.helper=!gh auth git-credential", "-c", "push.followTags=false",
                       *args, cwd=work)
        git("fsck", "--full")
        git("merge-base", "--is-ancestor", BASE, "main")
        revision = git("rev-parse", "main")
        git("remote", "add", "sentinel-public", URL)
        if (git("remote", "get-url", "--all", "sentinel-public") != URL
                or git("remote", "get-url", "--push", "--all", "sentinel-public") != URL):
            raise ValueError("Unexpected Git URL rewrite")
        if create:
            # GitHub rejects name collisions. Never fall back to another destination.
            run("gh", "api", "--hostname", "github.com", "--method", "POST", "user/repos",
                "-f", "name=Sentinel-AI", "-F", "private=false", "-F", "auto_init=false")
        identity = check_remote()
        refs = git("ls-remote", "--refs", URL)
        expected = revision + "\trefs/heads/main"
        if expected not in refs.splitlines():
            if refs:
                heads = [line.split("\t")[0] for line in refs.splitlines()
                         if line.endswith("\trefs/heads/main")]
                # Only advance a checkpoint in this bundle's pinned history.
                history = git("rev-list", "--ancestry-path", BASE + "..main").splitlines()
                if len(heads) != 1 or heads[0] not in [BASE, *history]:
                    raise ValueError("Remote has existing work. Reconcile it separately.")
            if check_remote() != identity or git("ls-remote", "--refs", URL) != refs:
                raise ValueError("Repository changed")
            git("push", "--no-follow-tags", URL, "refs/heads/main:refs/heads/main")
        if check_remote() != identity or git("ls-remote", "--refs", URL, "refs/heads/main") != expected:
            raise ValueError("Remote verification failed")
        return revision


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--create-public", action="store_true", help="Create new public repository and push")
    mode.add_argument("--sync-existing", action="store_true", help="Use empty public repository, advance a prior checkpoint or verify matching main")
    args = parser.parse_args()
    try:
        print("Verified", REPO, sync(Path(__file__).resolve().parent.parent / "Sentinel-AI.bundle",
                                     args.create_public))
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        parser.exit(1, "Sync stopped. " + (str(exc) if isinstance(exc, ValueError) else
                    "Check Git, bundle, GitHub CLI sign-in and repository permissions. Verify remote before retrying.") + "\n")
