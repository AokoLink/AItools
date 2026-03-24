# Weather CLI

一个命令行天气查询应用程序。

## 功能特性

- **当前天气**：获取指定位置的实时天气信息
- **天气预报**：获取未来几天的天气预报
- **温度单位**：支持摄氏度、华氏度和开尔文温度单位
- **详细信息**：包括温度、体感温度、湿度、压力、风速、方向、能见度、UV 指数等
- **直观输出**：使用颜色和图标增强可读性
- **可扩展架构**：支持多个天气数据源

## 安装

1. 确保你已安装 Python 3.6 或更高版本：
   ```bash
   python3 --version
   ```

2. 克隆或下载此仓库。

3. 使脚本可执行（可选但推荐）：
   ```bash
   chmod +x weather.py
   ```

## 使用方法

### 基本命令

#### 获取当前天气
```bash
# 使用默认位置（纽约）
python weather.py current "New York"

# 使用摄氏度显示
python weather.py current "London" --unit celsius

# 使用华氏度显示
python weather.py current "Tokyo" --unit fahrenheit

# 使用开尔文显示
python weather.py current "Paris" --unit kelvin
```

#### 获取天气预报
```bash
# 获取未来 5 天的天气预报
python weather.py forecast "北京"

# 获取未来 7 天的天气预报
python weather.py forecast "上海" --days 7

# 使用指定温度单位
python weather.py forecast "广州" --days 3 --unit fahrenheit
```

#### 查看帮助
```bash
python weather.py --help
python weather.py current --help
python weather.py forecast --help
```

### 使用示例

```bash
# 获取当前天气
python weather.py current "New York"

# 获取未来 5 天的天气预报
python weather.py forecast "London"

# 使用摄氏度获取天气
python weather.py current "Tokyo" --unit celsius
```

## 输出格式示例

### 当前天气
```
🌍 Weather for New York
--------------------------------------------------
☀️  晴天

温度:      22.5°C
体感温度:  21.8°C
湿度:      65%
压力:      1013 hPa
风速:      3.2 m/s, 120°
能见度:    10.5 km
UV 指数:   5.2
```

### 天气预报
```
🌍 5-Day Forecast for London
----------------------------------------------------------------------
日期        天气           温度         湿度      风速
----------------------------------------------------------------------
2026-03-21  🌧️  雨天      18.2°C      85%      12.5 m/s
2026-03-22  ⛅  多云      17.5°C      78%      8.3 m/s
2026-03-23  ☀️  晴天      20.8°C      65%      4.1 m/s
2026-03-24  🌥️  多云      19.4°C      72%      6.7 m/s
2026-03-25  🌦️  阵雨      16.9°C      88%      10.2 m/s
```

## 温度单位

| 单位 | 符号 | 转换公式 |
|------|------|----------|
| 摄氏度 | °C | 默认 |
| 华氏度 | °F | °F = °C × 9/5 + 32 |
| 开尔文 | K | K = °C + 273.15 |

## 代码结构

```
weather.py
├── TemperatureUnit (Enum): 温度单位
├── WeatherCondition (dataclass): 天气条件数据类
├── WeatherData (dataclass): 完整天气数据类
├── WeatherProvider (ABC): 天气数据源抽象基类
├── MockWeatherProvider: 模拟天气数据源
├── WeatherCLI: 命令行界面
└── Utility functions: 工具函数
```

## 设计原则

1. **策略模式**：支持多个天气数据源
2. **抽象基类**：定义统一接口
3. **数据类**：简洁的天气数据表示
4. **枚举**：类型安全的常量定义
5. **单一职责**：每个类专注于一个职责

## 最佳实践

- **类型提示**：增强代码可读性和类型检查
- **文档字符串**：完整的类和方法文档
- **错误处理**：健壮的异常处理
- **测试覆盖**：核心功能的单元测试
- **用户体验**：美观的输出格式

## 数据源

### 当前支持的数据源

1. **MockWeatherProvider**：内置的模拟数据源，用于演示和测试目的
   - 生成真实的天气值范围
   - 包含各种天气条件（晴天、多云、雨天等）
   - 支持所有所需的天气参数

### 扩展数据源

未来计划添加的数据源：

- **OpenWeatherMap**：免费和付费的天气 API
- **Weather.com**：AccuWeather 数据源
- **Weather Underground**：详细的气象数据
- **MetOffice**：英国气象局数据
- **NOAA**：美国国家海洋和大气管理局数据

## 测试

使用以下命令运行测试：

```bash
python -m pytest test_weather.py -v
```

或

```bash
python test_weather.py -v
```

## 注意事项

- 当前版本使用模拟数据进行演示
- 真实的天气数据需要集成外部天气 API
- 免费 API 通常有请求限制
- 建议使用付费 API 以获得无限制访问

## 未来增强

- [ ] 集成真实的天气 API（OpenWeatherMap, Weather.com 等）
- [ ] 支持位置自动检测
- [ ] 历史天气数据查询
- [ ] 天气警报和通知
- [ ] 图表可视化
- [ ] 自定义单位和格式
- [ ] 批量位置查询
