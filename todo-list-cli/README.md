# Todo List CLI

一个用 Python 构建的简单优雅的命令行待办事项应用程序。

## 功能特性

- **创建任务**：添加带有描述、优先级和截止日期的任务
- **管理任务**：列出、完成和删除任务
- **组织**：按优先级筛选任务并隐藏已完成任务
- **排序**：按 ID、优先级或截止日期排序任务
- **持久化**：任务存储在 JSON 文件中以便持久化
- **用户友好**：清晰直观的命令行界面

## 安装

1. 确保你已安装 Python 3.6 或更高版本：
   ```bash
   python3 --version
   ```

2. 克隆或下载此仓库。

3. 使脚本可执行（可选但推荐）：
   ```bash
   chmod +x todo.py
   ```

## 使用方法

### 基本命令

#### 添加任务
```bash
# 基本任务
python todo.py add "购买食材"

# 带优先级的任务
python todo.py add "完成项目" --priority high

# 带截止日期的任务（YYYY-MM-DD格式）
python todo.py add "给妈妈打电话" --due 2026-03-25

# 同时设置优先级和截止日期的任务
python todo.py add "支付房租" --priority medium --due 2026-03-30
```

#### 列出任务
```bash
# 列出所有任务
python todo.py list

# 列出未完成的任务
python todo.py list --no-completed

# 按优先级筛选任务
python todo.py list --priority high

# 按截止日期排序任务
python todo.py list --sort due_date

# 按优先级排序任务
python todo.py list --sort priority
```

#### 管理任务
```bash
# 将任务标记为已完成
python todo.py complete <task_id>

# 删除任务
python todo.py delete <task_id>

# 显示任务详情
python todo.py show <task_id>

# 清除所有已完成任务
python todo.py clear-completed
```

#### 查看帮助
```bash
python todo.py --help
python todo.py add --help
```

### 使用示例
```bash
# 添加一些任务
python todo.py add "购买食材" --priority high --due 2026-03-25
python todo.py add "完成项目" --priority medium --due 2026-04-10
python todo.py add "给妈妈打电话" --priority low

# 列出任务
python todo.py list

# 将任务标记为已完成
python todo.py complete 1

# 列出按优先级排序的未完成任务
python todo.py list --no-completed --sort priority
```

## 任务优先级级别

- `low` (默认): 不急的任务
- `medium`: 需要尽快完成的任务
- `high`: 需要立即关注的紧急任务

## 任务存储

任务存储在 JSON 文件中：
- 默认位置: `~/.todo_list.json`（在你的主目录中）
- 如果你想使用自定义位置，可以修改 `TodoList` 类中的 `data_file` 参数。

## 配置

应用程序具有以下默认配置：
- 数据文件位置: `~/.todo_list.json`
- 优先级级别: low, medium, high（带颜色）
- 日期格式: YYYY-MM-DD

## 测试

使用以下命令运行测试：

```bash
python -m pytest test_todo.py -v
```

或

```bash
python test_todo.py -v
```

## 代码结构

```
todo.py
├── Priority (Enum): 任务优先级枚举
├── Task (dataclass): 单个任务的数据类
├── TodoList: 主要任务管理类
└── TodoCLI: 命令行界面处理程序
```

## 设计原则

1. **单一职责原则 (SRP)**: 每个类只有一个职责
2. **开闭原则 (OCP)**: 对扩展开放，对修改关闭
3. **里氏替换原则 (LSP)**: 子类可以替换基类
4. **接口隔离原则 (ISP)**: 接口小而聚焦
5. **依赖倒置原则 (DIP)**: 高层模块不依赖低层模块

## 遵循的最佳实践

- **类型提示**: 增强代码可读性和静态类型检查
- **文档字符串**: 所有类和方法的完整文档
- **数据类**: 简单而干净的数据结构
- **错误处理**: 健壮的错误处理和验证
- **配置管理**: 环境感知的配置
- **持久化**: 简单可靠的文件存储
- **测试覆盖**: 所有核心功能的全面单元测试

## 贡献

欢迎 fork、修改和提交 Pull Request 进行改进。

## 许可证

MIT License

## 未来增强

- [ ] 任务分类和标签
- [ ] 关键词搜索和筛选
- [ ] 周期性任务
- [ ] 提醒和通知
- [ ] 任务备注/描述扩展
- [ ] 与日历集成
- [ ] 导入/导出功能
- [ ] 按项目分组任务
- [ ] 进度跟踪
- [ ] 批量操作
