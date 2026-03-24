# Password Generator CLI

一个安全且多功能的命令行密码生成工具，可创建具有可自定义复杂度和长度选项的强密码。具备密码强度分析和验证功能。

## 功能特性

- **生成安全密码**：使用 Python 的 `secrets` 模块创建密码学安全的密码
- **可自定义选项**：配置字符类型、长度和复杂度
- **预设配置文件**：快速访问常见安全级别
- **密码强度分析**：通过详细反馈评估密码安全性
- **PIN 生成**：创建数字 PIN 码以便快速访问
- **批量生成**：一次性生成多个密码
- **剪贴板支持**：方便地将密码复制到剪贴板
- **字符过滤**：排除易混淆或特定字符
- **强度评分**：获取详细的安全评级和熵值度量

## 安装

1. 确保你已安装 Python 3.6 或更高版本：
   ```bash
   python3 --version
   ```

2. 克隆或下载此仓库。

3. 使脚本可执行（可选但推荐）：
   ```bash
   chmod +x password_generator.py
   ```

## 使用方法

### 基本命令

#### 生成密码
```bash
# 默认强密码（12字符）
python password_generator.py generate

# 自定义长度
python password_generator.py generate --length 20

# 包含特定字符类型
python password_generator.py generate --length 16 --uppercase --numbers --symbols

# 排除特定字符
python password_generator.py generate --length 12 --exclude "abc123!"

# 生成并复制到剪贴板
python password_generator.py generate --copy

# 跳过强度分析
python password_generator.py generate --no-analyze
```

#### 使用预设配置文件
```bash
# 简单密码（8字符，字母+数字）
python password_generator.py generate --profile simple

# 安全密码（12字符，除符号外的所有字符类型）
python password_generator.py generate --profile secure

# 强密码（16字符，所有字符类型）
python password_generator.py generate --profile strong

# 超级安全密码（32字符，所有字符类型）
python password_generator.py generate --profile super
```

#### 生成 PIN
```bash
# 默认4位 PIN
python password_generator.py pin

# 自定义长度 PIN
python password_generator.py pin 6

# PIN 并复制到剪贴板
python password_generator.py pin 8 --copy
```

#### 批量生成
```bash
# 使用默认设置生成5个密码
python password_generator.py batch 5

# 使用自定义选项批量生成
python password_generator.py batch 10 --length 16 --profile strong
```

#### 检查密码强度
```bash
python password_generator.py check "MyPassword123!"
```

#### 列出配置文件
```bash
python password_generator.py profiles
```

#### 查看帮助
```bash
python password_generator.py --help
python password_generator.py generate --help
```

### 使用示例

```bash
# 使用所有字符类型生成强密码
python password_generator.py generate --length 18 --uppercase --numbers --symbols --copy

# 检查密码强度
python password_generator.py check "Passw0rd!"

# 为你的手机生成 PIN
python password_generator.py pin 6 --copy

# 为不同账户生成5个安全密码
python password_generator.py batch 5 --profile secure
```

## 字符选项

### 字符类型
- **小写字母**：默认启用
- **大写字母**：添加大写字母 (--uppercase)
- **数字**：添加数字 (--numbers)
- **符号**：添加符号 (--symbols)

### 易混淆字符
默认情况下，易混淆字符会被排除以减少混淆：
- 'l'（小写字母 L）和 'I'（大写字母 i）
- '1'（数字一）
- 'O'（大写字母 O）和 '0'（数字零）

使用 `--ambiguous` 来包含它们。

### 排除字符
使用 `--exclude` 排除额外字符：
```bash
python password_generator.py generate --exclude "abc123!@"
```

## 密码配置文件

| 配置文件 | 长度 | 小写字母 | 大写字母 | 数字 | 符号 | 描述 |
|---------|--------|-----------|-----------|---------|---------|-------------|
| simple | 8 | ✔ | ❌ | ✔ | ❌ | 用于非敏感用途的基本安全 |
| secure | 12 | ✔ | ✔ | ✔ | ❌ | 用于一般用途的良好安全 |
| strong | 16 | ✔ | ✔ | ✔ | ✔ | 用于重要账户的高安全性 |
| pin | 4 | ❌ | ❌ | ✔ | ❌ | 用于快速访问的数字 PIN |
| super | 32 | ✔ | ✔ | ✔ | ✔ | 用于高度敏感数据的最大安全性 |

## 安全功能

### 强度分析
`check` 命令使用以下方法分析密码：
- 长度和复杂度
- 使用的字符类型
- 熵值计算
- 模式识别（常见单词、连续字符、重复模式）
- 0-100 的强度评分

### 强度级别
- **非常弱 (< 20)**：极易遭受暴力破解攻击
- **弱 (20-39)**：安全性差，容易被猜出
- **一般 (40-59)**：中等安全性，适用于低风险用途
- **强 (60-74)**：良好安全性，适用于大多数用途
- **非常强 (75-89)**：优秀的安全性
- **卓越 (90+)**：用于敏感账户的最大安全性

### 密码要求
- 推荐最小长度：8 个字符
- 强密码应使用至少 3 种不同的字符类型
- 为了最大安全性：使用所有 4 种字符类型且长度 ≥ 12

## 测试

使用以下命令运行测试：

```bash
python -m pytest test_password_generator.py -v
```

或

```bash
python test_password_generator.py -v
```

## 代码结构

```
password_generator.py
├── CharacterSet: 用于密码生成的字符集集合
├── PasswordStrength (Enum): 强度分类级别
├── StrengthAnalysis (dataclass): 全面的强度评估
├── SecurePasswordGenerator: 密码学安全的密码生成
├── CustomizedPasswordGenerator: 可配置的密码生成
├── PINGenerator: 数字 PIN 生成
├── PasswordAnalyzer: 强度分析和验证
├── PasswordProfile (Enum): 预配置的配置文件
└── PasswordGeneratorCLI: 命令行界面
```

## 设计原则

1. **策略模式**：具有通用接口的多个密码生成算法
2. **开闭原则**：无需修改现有代码即可扩展
3. **单一职责原则**：每个类专注于一个职责
4. **依赖倒置**：高层模块依赖于抽象
5. **安全默认**：排除易混淆字符，使用强默认值

## 遵循的最佳实践

- **密码学安全**：使用 `secrets` 模块获得真正的随机性
- **类型提示**：增强代码可读性和静态类型检查
- **防御性编程**：健壮的错误处理和验证
- **全面测试**：覆盖所有核心功能
- **用户友好**：清晰直观的命令行界面
- **安全建议**：上下文反馈和建议

## 安全注意事项

1. **永远不要重用密码**：始终为每个账户使用唯一密码
2. **密码管理器**：考虑使用密码管理器进行存储
3. **双因素认证**：尽可能启用 2FA
4. **避免常见模式**：避开字典单词和键盘模式
5. **定期更新**：为敏感账户定期更改密码

## 未来增强

- [ ] 密码短语生成（diceware）
- [ ] 密码历史记录跟踪
- [ ] 高级模式匹配和突变分析
- [ ] 与密码管理器集成
- [ ] 密码过期提醒
- [ ] 自定义配置文件创建和管理
- [ ] 密码复杂度策略配置
- [ ] 用于与其他工具集成的 API 访问
