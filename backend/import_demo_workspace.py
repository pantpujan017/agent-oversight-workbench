import argparse
import os
import shutil
import stat
from pathlib import Path, PureWindowsPath

from workspace_paths import get_user_workspace_root


DEMO_WORKSPACE = Path(__file__).resolve().parent / "agent_workspace"


def _is_link_or_junction(path: Path) -> bool:
    return path.is_symlink() or (
        hasattr(path, "is_junction") and path.is_junction()
    )


def _safe_component(name: str) -> bool:
    windows_path = PureWindowsPath(name)
    return (
        name not in {"", ".", ".."}
        and "\x00" not in name
        and "/" not in name
        and "\\" not in name
        and ":" not in name
        and not windows_path.is_absolute()
        and not windows_path.drive
    )


def _ensure_directory(path: Path, workspace_root: Path) -> bool:
    current = workspace_root
    for component in path.relative_to(workspace_root).parts:
        if not _safe_component(component):
            return False

        current = current / component
        if current.is_symlink() or (
            hasattr(current, "is_junction") and current.is_junction()
        ):
            return False

        try:
            current.mkdir(exist_ok=True)
        except (FileExistsError, NotADirectoryError, OSError):
            return False

        if not current.is_dir():
            return False
        try:
            if not current.resolve(strict=True).is_relative_to(workspace_root):
                return False
        except (OSError, RuntimeError):
            return False

    return True


def copy_demo_workspace(
    source_root: Path,
    destination_root: Path,
) -> tuple[list[str], list[tuple[str, str]]]:
    source_root = Path(source_root)
    destination_root = Path(destination_root).resolve()
    copied: list[str] = []
    skipped: list[tuple[str, str]] = []

    if _is_link_or_junction(source_root) or not source_root.is_dir():
        raise ValueError("The demo workspace must be an existing, non-link directory.")

    def report_skipped_tree(directory: Path, relative_directory: Path) -> None:
        with os.scandir(directory) as entries:
            for entry in sorted(entries, key=lambda item: item.name.casefold()):
                relative_path = relative_directory / entry.name
                display_path = relative_path.as_posix()
                if not _safe_component(entry.name):
                    skipped.append((display_path, "unsafe path"))
                elif _is_link_or_junction(Path(entry.path)):
                    skipped.append((display_path, "symbolic link or junction"))
                elif entry.is_dir(follow_symlinks=False):
                    report_skipped_tree(Path(entry.path), relative_path)
                else:
                    skipped.append((display_path, "destination directory is not safe"))

    def visit(source_directory: Path, relative_directory: Path) -> None:
        with os.scandir(source_directory) as entries:
            for entry in sorted(entries, key=lambda item: item.name.casefold()):
                relative_path = relative_directory / entry.name
                display_path = relative_path.as_posix()

                if not _safe_component(entry.name):
                    skipped.append((display_path, "unsafe path"))
                    continue

                if _is_link_or_junction(Path(entry.path)):
                    skipped.append((display_path, "symbolic link or junction"))
                    continue

                source_path = Path(entry.path)
                if entry.is_dir(follow_symlinks=False):
                    destination_directory = destination_root / relative_path
                    if not _ensure_directory(destination_directory, destination_root):
                        report_skipped_tree(source_path, relative_path)
                        continue
                    visit(source_path, relative_path)
                    continue

                if not entry.is_file(follow_symlinks=False):
                    skipped.append((display_path, "not a regular file"))
                    continue

                destination_path = destination_root / relative_path
                if not _ensure_directory(destination_path.parent, destination_root):
                    skipped.append((display_path, "destination directory is not safe"))
                    continue

                source_flags = os.O_RDONLY | getattr(os, "O_BINARY", 0)
                source_flags |= getattr(os, "O_NOFOLLOW", 0)
                destination_flags = (
                    os.O_WRONLY
                    | os.O_CREAT
                    | os.O_EXCL
                    | getattr(os, "O_BINARY", 0)
                    | getattr(os, "O_NOFOLLOW", 0)
                )
                destination_fd = None
                destination_created = False
                try:
                    source_fd = os.open(source_path, source_flags)
                    with os.fdopen(source_fd, "rb") as source_file:
                        if not stat.S_ISREG(os.fstat(source_file.fileno()).st_mode):
                            skipped.append((display_path, "not a regular file"))
                            continue
                        try:
                            destination_fd = os.open(destination_path, destination_flags)
                        except FileExistsError:
                            skipped.append((display_path, "destination already exists"))
                            continue
                        destination_created = True
                        with os.fdopen(destination_fd, "wb") as destination_file:
                            destination_fd = None
                            shutil.copyfileobj(source_file, destination_file)
                    copied.append(display_path)
                except OSError as error:
                    if destination_fd is not None:
                        os.close(destination_fd)
                    if destination_created:
                        try:
                            destination_path.unlink(missing_ok=True)
                        except OSError:
                            pass
                    skipped.append((display_path, f"copy failed: {error}"))

    visit(source_root, Path())
    return copied, skipped


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Copy demo workspace files into one user's private workspace."
    )
    parser.add_argument("user_id", help="Supabase user UUID")
    arguments = parser.parse_args()

    try:
        destination_root = get_user_workspace_root(arguments.user_id)
        copied, skipped = copy_demo_workspace(DEMO_WORKSPACE, destination_root)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    print(f"Copied files ({len(copied)}):")
    for path in copied:
        print(f"  {path}")
    if not copied:
        print("  (none)")

    print(f"Skipped files ({len(skipped)}):")
    for path, reason in skipped:
        print(f"  {path} ({reason})")
    if not skipped:
        print("  (none)")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())