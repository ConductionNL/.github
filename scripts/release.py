#!/usr/bin/env python3
"""
Cut a beta, release candidate or final release of an app on branch-model main
(ADR-122), with your own GitHub login.

The release workflow only publishes a release a person created; it never
raises the version or tags anything itself. This script does the two steps
that are left to you:

  prepare  works out the next version from the branch and its tags, and
           opens the pull request that writes it into appinfo/info.xml and
           openapi.json.
  publish  after that pull request is merged, publishes the GitHub release
           whose tag starts the release workflow.

The version follows from the branch. stableX.Y only takes patches, main
carries the next minor, and the -beta.N / -rc.N number is the last tag plus
one. A major is never computed: raise main's info.xml by hand for that.

Usage:
  scripts/release.py prepare beta   --repo ConductionNL/openregister --branch stable2.1
  scripts/release.py publish        --repo ConductionNL/openregister --branch stable2.1
  scripts/release.py prepare stable --repo ConductionNL/openregister --branch stable2.1 --dry-run

Needs: python3 and gh, logged in with write access to the repository.
"""
import argparse
import base64
import json
import re
import subprocess
import sys

TYPES = ("beta", "rc", "stable")
VERSION = re.compile(r"^(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?$")


def next_version(branch, info_version, tags, release_type):
    """Return the version the next `release_type` release from `branch` ships.

    `info_version` is the <version> in that branch's appinfo/info.xml and
    `tags` the repository's tag names. Raises ValueError when the branch may
    not ship that type.
    """
    match = VERSION.match(info_version)
    if not match:
        raise ValueError(f"appinfo/info.xml version '{info_version}' is not X.Y.Z[-suffix].")
    major, minor, patch = (int(part) for part in match.groups()[:3])

    line = re.fullmatch(r"stable(\d+)\.(\d+)", branch)
    if line:
        if (int(line.group(1)), int(line.group(2))) != (major, minor):
            raise ValueError(f"{branch} carries info.xml {info_version}, which is not on the {line.group(1)}.{line.group(2)} line.")
    elif branch != "main":
        raise ValueError(f"Releases come from main or stableX.Y, not from {branch}.")
    if release_type in ("rc", "stable") and not line:
        raise ValueError(f"A {release_type} release comes from stableX.Y. Cut stable{major}.{minor} first.")

    tag_set = set(tags)
    if f"v{major}.{minor}.{patch}" in tag_set:
        if not line:
            raise ValueError(f"v{major}.{minor}.{patch} is already released, but main still carries it. Raise main's info.xml to the next minor first.")
        patch += 1
    core = f"{major}.{minor}.{patch}"

    if release_type == "stable":
        return core
    numbers = [int(m.group(1)) for t in tag_set if (m := re.fullmatch(rf"v{re.escape(core)}-{release_type}\.(\d+)", t))]
    return f"{core}-{release_type}.{max(numbers, default=0) + 1}"


def set_info_version(xml, version):
    """Replace the first <version> in an info.xml document."""
    new, count = re.subn(r"<version>[^<]*</version>", f"<version>{version}</version>", xml, count=1)
    if count != 1:
        raise ValueError("appinfo/info.xml has no <version> element.")
    return new


def set_openapi_version(document, version):
    """Replace info.version in openapi.json without reformatting the rest."""
    start = document.index('"info"')
    match = re.search(r'"version"\s*:\s*"[^"]*"', document[start:])
    if match is None:
        raise ValueError('openapi.json has an "info" object with no "version".')
    new = document[:start + match.start()] + f'"version": "{version}"' + document[start + match.end():]
    if json.loads(new)["info"]["version"] != version:
        raise ValueError("openapi.json did not carry the new version after patching.")
    return new


def gh(*args, data=None):
    """Run `gh api` and return the parsed JSON response."""
    cmd = ["gh", "api", *args]
    if data is not None:
        cmd += ["--input", "-"]
    result = subprocess.run(cmd, input=json.dumps(data) if data is not None else None,
                            capture_output=True, text=True)
    if result.returncode != 0:
        sys.exit(f"gh api {' '.join(args)} failed: {result.stderr.strip()}")
    return json.loads(result.stdout) if result.stdout.strip() else None


def read_file(repo, branch, path):
    """Return a file's text on a branch, or None when it does not exist."""
    result = subprocess.run(["gh", "api", f"repos/{repo}/contents/{path}?ref={branch}"],
                            capture_output=True, text=True)
    if result.returncode != 0:
        if "Not Found" in result.stderr:
            return None
        sys.exit(f"Could not read {path} on {branch}: {result.stderr.strip()}")
    return base64.b64decode(json.loads(result.stdout)["content"]).decode("utf-8")


def tags_of(repo):
    """Return every tag name in the repository."""
    pages = subprocess.run(["gh", "api", "--paginate", f"repos/{repo}/git/matching-refs/tags/v",
                            "--jq", ".[].ref"], capture_output=True, text=True)
    if pages.returncode != 0:
        sys.exit(f"Could not list the tags of {repo}: {pages.stderr.strip()}")
    return [ref.removeprefix("refs/tags/") for ref in pages.stdout.split()]


def info_version_of(xml):
    match = re.search(r"<version>([^<]*)</version>", xml)
    if match is None:
        sys.exit("appinfo/info.xml has no <version> element.")
    return match.group(1).strip()


def prepare(args):
    info_xml = read_file(args.repo, args.branch, "appinfo/info.xml")
    if info_xml is None:
        sys.exit(f"{args.repo} has no appinfo/info.xml on {args.branch}.")
    current = info_version_of(info_xml)
    try:
        version = next_version(args.branch, current, tags_of(args.repo), args.type)
    except ValueError as error:
        sys.exit(str(error))

    files = {"appinfo/info.xml": set_info_version(info_xml, version)}
    openapi = read_file(args.repo, args.branch, "openapi.json")
    if openapi is not None and '"info"' in openapi:
        files["openapi.json"] = set_openapi_version(openapi, version)

    bump_branch = f"release/v{version}"
    print(f"{args.repo} {args.branch}: {current} -> {version}")
    print(f"Files: {', '.join(files)}")
    if args.dry_run:
        print("Dry run: nothing was written.")
        return

    head = gh(f"repos/{args.repo}/git/ref/heads/{args.branch}")["object"]["sha"]
    base_tree = gh(f"repos/{args.repo}/git/commits/{head}")["tree"]["sha"]
    tree = gh(f"repos/{args.repo}/git/trees", data={
        "base_tree": base_tree,
        "tree": [{"path": path, "mode": "100644", "type": "blob", "content": text} for path, text in files.items()],
    })["sha"]
    commit = gh(f"repos/{args.repo}/git/commits", data={
        "message": f"chore(release): {version}",
        "tree": tree,
        "parents": [head],
    })["sha"]
    gh(f"repos/{args.repo}/git/refs", data={"ref": f"refs/heads/{bump_branch}", "sha": commit})

    pr = gh(f"repos/{args.repo}/pulls", data={
        "title": f"chore(release): {version}",
        "head": bump_branch,
        "base": args.branch,
        "body": (f"Sets the version to `{version}` in {', '.join(f'`{p}`' for p in files)}.\n\n"
                 f"After the merge, publish the release:\n\n"
                 f"```\nscripts/release.py publish --repo {args.repo} --branch {args.branch}\n```\n"),
    })
    print(f"Pull request: {pr['html_url']}")
    print(f"After the merge: scripts/release.py publish --repo {args.repo} --branch {args.branch}")


def publish(args):
    info_xml = read_file(args.repo, args.branch, "appinfo/info.xml")
    if info_xml is None:
        sys.exit(f"{args.repo} has no appinfo/info.xml on {args.branch}.")
    version = info_version_of(info_xml)
    match = VERSION.match(version)
    suffix = match.group(4) if match else None
    if match is None or (suffix and not re.fullmatch(r"(beta|rc)\.\d+", suffix)):
        sys.exit(f"{args.branch} carries {version}, which is not a beta, rc or final version. Merge the bump pull request first.")
    tag = f"v{version}"
    if tag in tags_of(args.repo):
        sys.exit(f"{tag} already exists. Merge the bump pull request first, or prepare the next version.")

    print(f"{args.repo} {args.branch}: publish {tag} ({'pre-release' if suffix else 'final release'})")
    if args.dry_run:
        print("Dry run: nothing was published.")
        return
    release = gh(f"repos/{args.repo}/releases", data={
        "tag_name": tag,
        "target_commitish": args.branch,
        "name": f"{'Beta' if suffix and suffix.startswith('beta') else 'Release candidate' if suffix else 'Release'} {version}",
        "prerelease": bool(suffix),
        "generate_release_notes": True,
    })
    print(f"Release: {release['html_url']}")
    print("The release workflow now builds, signs and uploads it to the App Store.")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("prepare", "publish"):
        cmd = sub.add_parser(name)
        if name == "prepare":
            cmd.add_argument("type", choices=TYPES)
        cmd.add_argument("--repo", required=True, help="owner/name, e.g. ConductionNL/openregister")
        cmd.add_argument("--branch", required=True, help="main or stableX.Y")
        cmd.add_argument("--dry-run", action="store_true", help="show what would happen, write nothing")
    args = parser.parse_args()
    (prepare if args.command == "prepare" else publish)(args)


if __name__ == "__main__":
    main()
