# Duplicate File Finder

一个简单的重复文件查找工具。扫描指定目录，按文件大小初筛、再用 SHA-256 哈希确认内容完全相同的文件，适合清理 NAS、下载目录或照片备份前先盘点。

**只报告，不删除任何文件。**

## 功能

- 递归扫描目录
- 先按大小分组，只对同大小文件计算哈希，速度较快
- 按可释放空间从大到小排序输出
- 支持 JSON 输出
- 可设置最小文件大小，跳过小文件

## 使用方法

只需要 Python 3.10 或更高版本，无第三方依赖。

```bash
python duplicate_finder.py /path/to/folder
```

只看 1 MB 以上的文件：

```bash
python duplicate_finder.py /path/to/folder --min-size 1048576
```

输出示例：

```text
第 1 组：2 个文件，每个 5.0 MB，可释放约 5.0 MB
  /path/to/folder/movie.mp4
  /path/to/folder/backup/movie-copy.mp4

共 1 组重复文件，保留每组一份可释放约 5.0 MB。
本工具只报告，不会删除任何文件。
```

## 运行测试

```bash
python -m unittest
```
