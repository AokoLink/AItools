# Python CLI 工具项目集合

这是一组使用 Python 开发的命令行工具，遵循最佳实践和设计模式，具有良好的代码结构、可维护性和可扩展性。

## 项目列表

### 1. Todo List CLI（待办事项列表工具）
位置：[`todo-list-cli/`](./todo-list-cli)

一个简单优雅的命令行待办事项应用程序。

**功能：**
- 创建、列出、完成、删除任务
- 任务优先级（低、中、高）
- 任务截止日期
- 过滤和排序任务
- 任务持久化存储
- 详细的任务展示

**设计模式：**
- 数据类 (Dataclass)
- 枚举 (Enum)
- 单一职责原则
- 命令模式

**文件：**
- [`todo.py`](./todo-list-cli/todo.py) - 主程序
- [`test_todo.py`](./todo-list-cli/test_todo.py) - 单元测试
- [`README.md`](./todo-list-cli/README.md) - 详细文档

---

### 2. Password Generator CLI（密码生成器工具）
位置：[`password-generator-cli/`](./password-generator-cli)

一个安全且多功能的命令行密码生成工具。

**功能：**
- 生成密码学上安全的密码
- 自定义字符类型、长度和复杂度
- 预设配置文件（简单、安全、强、超级、PIN）
- 密码强度分析
- PIN 生成
- 批量生成
- 剪贴板支持
- 字符过滤

**设计模式：**
- 策略模式 (Strategy Pattern)
- 抽象基类 (Abstract Base Classes)
- 数据类 (Dataclass)
- 枚举 (Enum)
- 工厂模式

**文件：**
- [`password_generator.py`](./password-generator-cli/password_generator.py) - 主程序
- [`test_password_generator.py`](./password-generator-cli/test_password_generator.py) - 单元测试
- [`README.md`](./password-generator-cli/README.md) - 详细文档

---

### 3. File Organizer CLI（文件整理工具）
位置：[`file-organizer-cli/`](./file-organizer-cli)

一个智能的文件整理和清理工具。

**功能：**
- 按类型、日期或扩展名组织文件
- 查找和删除重复文件
- 清理临时文件
- 预览操作
- 自定义文件类型映射
- 递归目录支持
- 干运行模式（安全测试）

**设计模式：**
- 单例模式
- 策略模式
- 数据类 (Dataclass)
- 枚举 (Enum)
- 工厂模式

**文件：**
- [`file_organizer.py`](./file-organizer-cli/file_organizer.py) - 主程序
- [`README.md`](./file-organizer-cli/README.md) - 详细文档

---

### 4. Weather CLI（天气查询工具）
位置：[`weather-cli/`](./weather-cli)

一个命令行天气查询应用程序。

**功能：**
- 获取当前天气
- 获取天气预报
- 多种温度单位（摄氏、华氏、开尔文）
- 详细的天气信息展示
- 可扩展的天气数据提供器

**设计模式：**
- 抽象基类 (Abstract Base Classes)
- 数据类 (Dataclass)
- 枚举 (Enum)
- 策略模式
- 工厂模式

**文件：**
- [`weather.py`](./weather-cli/weather.py) - 主程序
- [`README.md`](./weather-cli/README.md) - 详细文档

---

### 5. Markdown to HTML Converter（Markdown转HTML工具）
位置：[`markdown-converter-cli/`](./markdown-converter-cli)

一个命令行 Markdown 到 HTML 转换工具。

**功能：**
- Markdown 到 HTML 转换
- 单文件和批量转换
- 递归目录处理
- 基本的 Markdown 语法支持
- 样式化的 HTML 输出

**设计模式：**
- 数据类 (Dataclass)
- 枚举 (Enum)
- 策略模式
- 责任链模式

**文件：**
- [`markdown_converter.py`](./markdown-converter-cli/markdown_converter.py) - 主程序
- [`README.md`](./markdown-converter-cli/README.md) - 详细文档

---

## 设计原则和最佳实践

所有项目都遵循以下设计原则：

### SOLID 原则
1. **单一职责原则 (SRP)**: 每个类都有且只有一个改变的理由
2. **开闭原则 (OCP)**: 对扩展开放，对修改关闭
3. **里氏替换原则 (LSP)**: 子类可以替换它们的基类
4. **接口隔离原则 (ISP)**: 提供小而专注的接口
5. **依赖倒置原则 (DIP)**: 高层模块不依赖低层模块

### 最佳实践
- **类型提示**: 增强代码可读性和静态类型检查
- **数据类**: 简单和干净的数据结构
- **枚举**: 类型安全的常量
- **抽象基类**: 定义清晰的接口
- **错误处理**: 健壮的错误处理和验证
- **文档字符串**: 全面的类和方法文档
- **测试覆盖**: 核心功能的全面单元测试
- **安全默认**: 安全的默认配置

## 使用要求

- Python 3.6+
- 部分项目可能需要额外的依赖（见各项目的 requirements.txt）

## 运行项目

### 运行 Todo List CLI:
```bash
cd todo-list-cli
python todo.py --help
python todo.py add "购买 groceries" --priority high
python todo.py list
```

### 运行测试:
```bash
cd todo-list-cli
python test_todo.py -v
```

## 代码结构示例

每个项目都遵循类似的结构：

```
project-name/
├── main_script.py      # 主程序
├── test_main.py        # 单元测试
├── requirements.txt    # 依赖
└── README.md          # 详细文档
```

## 学习要点

这些项目展示了：

1. **如何设计良好的 CLI 应用程序**: 使用 argparse 进行参数解析
2. **如何实现设计模式**: 策略模式、工厂模式等
3. **如何编写可测试的代码**: 依赖注入、接口抽象
4. **如何处理文件和数据**: 安全的文件操作、数据持久化
5. **如何实现安全功能**: 密码学安全、输入验证
6. **如何组织代码结构**: 模块分离、职责清晰

## 贡献

欢迎提交 Issue 和 Pull Request！

## 许可证

MIT License
