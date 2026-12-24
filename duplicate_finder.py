"""重复文件查找工具。

扫描一个目录，按文件大小和 SHA-256 哈希找出内容完全相同的文件。
只报告、不删除，适合清理 NAS 或下载目录前先盘点。
只使用 Python 标准库。
"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import defaultdict
from pathlib import Path


def file_sha256(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(chunk_size):
            digest.update(chunk)
    return digest.hexdigest()


def find_duplicates(root: Path, min_size: int = 1) -> list[dict]:
    """返回重复文件组列表，每组包含大小、哈希和文件路径。"""
    by_size: dict[int, list[Path]] = defaultdict(list)
    for path in root.rglob("*"):
        if path.is_file() and not path.is_symlink():
            try:
                size = path.stat().st_size
            except OSError:
                continue
            if size >= min_size:
                by_size[size].append(path)

    groups: list[dict] = []
    for size, paths in by_size.items():
        if len(paths) < 2:
            continue
        by_hash: dict[str, list[Path]] = defaultdict(list)
        for path in paths:
            try:
                by_hash[file_sha256(path)].append(path)
            except OSError:
                continue
        for digest, same_files in by_hash.items():
            if len(same_files) > 1:
                groups.append(
                    {
                        "size_bytes": size,
                        "sha256": digest,
                        "files": [str(p) for p in sorted(same_files)],
                        "wasted_bytes": size * (len(same_files) - 1),
                    }
                )
    groups.sort(key=lambda group: group["wasted_bytes"], reverse=True)
    return groups


def format_size(num_bytes: int) -> str:
    size = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if size < 1024 or unit == "TB":
            return f"{size:.1f} {unit}" if unit != "B" else f"{int(size)} B"
        size /= 1024
    return f"{size:.1f} TB"


def main() -> int:
    parser = argparse.ArgumentParser(description="查找目录中的重复文件（只报告不删除）")
    parser.add_argument("directory", help="要扫描的目录")
    parser.add_argument(
        "--min-size",
        type=int,
        default=1,
        help="忽略小于该字节数的文件，默认 1",
    )
    parser.add_argument("--json", action="store_true", help="以 JSON 格式输出")
    args = parser.parse_args()

    root = Path(args.directory).expanduser()
    if not root.is_dir():
        parser.error(f"目录不存在：{root}")

    groups = find_duplicates(root, min_size=args.min_size)
    if args.json:
        print(json.dumps(groups, ensure_ascii=False, indent=2))
        return 0

    if not groups:
        print("没有发现重复文件。")
        return 0

    total_wasted = sum(group["wasted_bytes"] for group in groups)
    for index, group in enumerate(groups, start=1):
        print(
            f"\n第 {index} 组：{len(group['files'])} 个文件，"
            f"每个 {format_size(group['size_bytes'])}，"
            f"可释放约 {format_size(group['wasted_bytes'])}"
        )
        for file_path in group["files"]:
            print(f"  {file_path}")
    print(
        f"\n共 {len(groups)} 组重复文件，"
        f"保留每组一份可释放约 {format_size(total_wasted)}。"
    )
    print("本工具只报告，不会删除任何文件。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
