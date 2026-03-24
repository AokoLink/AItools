# File Organizer CLI

一个智能的文件整理和清理工具。

## 功能特性

- **按类型组织文件**：将文件分类到类别文件夹中
- **按日期组织文件**：将文件分类到基于日期的文件夹中
- **按扩展名组织文件**：将文件分类到基于扩展名的文件夹中
- **查找重复文件**：识别和显示重复文件
- **删除重复文件**：删除重复文件，保留指定的副本
- **清理临时文件**：删除临时文件和系统生成的文件
- **干运行模式**：在实际执行操作前预览结果
- **递归处理**：处理子目录中的文件
- **自定义类型映射**：可配置文件类型分类

## 安装

1. 确保你已安装 Python 3.6 或更高版本：
   ```bash
   python3 --version
   ```

2. 克隆或下载此仓库。

3. 使脚本可执行（可选但推荐）：
   ```bash
   chmod +x file_organizer.py
   ```

## 使用方法

### 基本命令

#### 按类型组织文件
```bash
# 基本使用
python file_organizer.py organize-by-type --source ./downloads --dest ./organized

# 仅复制，不移动文件
python file_organizer.py organize-by-type --source ./downloads --dest ./organized --copy

# 不处理子目录
python file_organizer.py organize-by-type --source ./downloads --dest ./organized --no-recursive

# 预览操作（不实际执行）
python file_organizer.py organize-by-type --source ./downloads --dest ./organized --dry-run
```

#### 按日期组织文件
```bash
# 使用默认格式 (%Y/%m - 年/月)
python file_organizer.py organize-by-date --source ./photos --dest ./sorted

# 自定义日期格式
python file_organizer.py organize-by-date --source ./photos --dest ./sorted --format "%Y/%m/%d"

# 使用创建日期而非修改日期
python file_organizer.py organize-by-date --source ./photos --dest ./sorted --created
```

#### 按扩展名组织文件
```bash
python file_organizer.py organize-by-extension --source ./documents --dest ./by-ext
```

#### 查找重复文件
```bash
python file_organizer.py find-duplicates --path ./downloads

# 只检查大于指定大小的文件
python file_organizer.py find-duplicates --path ./downloads --min-size 1024
```

#### 删除重复文件
```bash
# 保留第一个找到的文件
python file_organizer.py delete-duplicates --path ./downloads --keep first

# 保留最新的文件
python file_organizer.py delete-duplicates --path ./downloads --keep newest

# 保留最旧的文件
python file_organizer.py delete-duplicates --path ./downloads --keep oldest
```

#### 清理临时文件
```bash
python file_organizer.py clean-temp --path ./

# 预览将要删除的文件
python file_organizer.py clean-temp --path ./ --dry-run
```

#### 查看帮助
```bash
python file_organizer.py --help
python file_organizer.py organize-by-type --help
```

### 文件类型分类

默认情况下，文件会按以下类别分类：

| 类别 | 扩展名示例 |
|------|------------|
| 图片 | .jpg, .jpeg, .png, .gif, .bmp, .svg, .webp |
| 视频 | .mp4, .avi, .mov, .wmv, .mkv, .flv, .webm |
| 音频 | .mp3, .wav, .flac, .aac, .ogg, .m4a |
| 文档 | .pdf, .doc, .docx, .txt, .xls, .xlsx, .csv, .ppt, .md |
| 压缩包 | .zip, .rar, .7z, .tar, .gz, .bz2, .xz, .iso |
| 代码 | .py, .js, .ts, .java, .c, .cpp, .go, .rs, .rb, .php |
| 可执行文件 | .exe, .msi, .dmg, .pkg, .deb, .rpm |
| 数据 | .db, .sqlite, .json, .xml, .csv, .parquet |
| 其他 | 所有其他未分类的文件 |

## 临时文件清理

会被识别并清理的临时文件包括：

- 以 `~$` 开头的文件
- 以 `~` 结尾的文件
- `.tmp` 和 `.temp` 文件
- `.bak` 和 `.backup` 文件
- `.DS_Store`（macOS）
- `Thumbs.db` 和 `desktop.ini`（Windows）

## 代码结构

```
file_organizer.py
├── FileTypeCategory (Enum): 文件类型分类
├── FileInfo (dataclass): 文件信息数据类
├── FileOperation (dataclass): 文件操作数据类
├── FileAnalyzer: 文件分析器
├── FileScanner: 文件扫描器
├── DuplicateFinder: 重复文件查找器
├── FileOrganizer: 文件组织器
└── FileOrganizerCLI: 命令行界面
```

## 设计原则

1. **单一职责原则**：每个类专注于一个职责
2. **策略模式**：不同的组织策略
3. **数据类**：简洁的数据表示
4. **错误处理**：健壮的文件操作错误处理

## 最佳实践

- **类型提示**：增强代码可读性
- **文档字符串**：完整的文档
- **安全文件操作**：先检查后操作
- **干运行支持**：安全预览所有操作
- **递归处理**：灵活的目录遍历

## 注意事项

- 在执行实际操作前，建议先使用 `--dry-run` 预览结果
- 删除操作不可撤销，请谨慎操作
- 大型目录可能需要较长的处理时间
- 确保你有足够的权限来读取和写入文件

## 未来增强

- [ ] 支持正则表达式匹配
- [ ] 自定义文件类型映射配置文件
- [ ] 文件内容预览
- [ ] 更智能的重复文件检测（考虑元数据）
- [ ] 文件大小统计报告
- [ ] 自动备份选项
- [ ] 基于规则的文件重命名
