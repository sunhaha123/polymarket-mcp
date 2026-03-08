# Polymarket MCP 项目总结

## 项目概述

本项目将 Polymarket API 教程转化为一个完整的 **Model Context Protocol (MCP)** 服务器，使 AI Agent 能够通过标准化接口与 Polymarket 交易平台交互。

## 项目结构

```
polymarket-mcp/
├── server.py                  # MCP 服务器主程序（~400 行）
├── example_usage.py           # 使用示例和演示
├── test_server.py             # 单元测试套件
├── requirements.txt           # Python 依赖清单
├── .env.example               # 环境变量配置模板
├── mcp_config.json            # MCP 配置文件
├── README.md                  # 基本使用说明
├── INTEGRATION_GUIDE.md        # 详细集成指南
└── PROJECT_SUMMARY.md         # 本文件
```

## 核心功能

### 1. 市场查询工具 (get_markets)

**功能**: 获取 Polymarket 上的活跃市场列表，支持按主题搜索。

**参数**:
- `limit` (可选): 返回的市场数量，默认 10
- `query` (可选): 搜索关键词，用于按主题过滤

**返回**: 包含市场 ID、问题描述和对应代币 ID (YES/NO) 的列表

**使用场景**: 浏览市场、发现交易机会、查找特定事件的市场

### 2. 余额计算工具 (calculate_required_balance)

**功能**: 计算下达特定订单所需的 USDC 余额。

**参数**:
- `price` (必填): 代币价格，范围 0-1
- `size` (必填): 代币数量
- `side` (必填): 订单方向，"BUY" 或 "SELL"

**计算公式**:
- BUY: `required_balance = price × size`
- SELL: `required_balance = (1 - price) × size`

**返回**: 所需的 USDC 金额

**使用场景**: 风险管理、余额验证、订单前检查

### 3. 下单工具 (place_order)

**功能**: 在 Polymarket 上创建并提交订单。

**参数**:
- `token_id` (必填): 要交易的代币 ID
- `price` (必填): 订单价格，范围 0-1
- `size` (必填): 订单数量
- `side` (必填): "BUY" 或 "SELL"
- `order_type` (可选): "GTC" (默认)、"FOK" 或 "GTD"
- `negrisk` (可选): 负风险市场标志，默认 false

**返回**: 订单提交结果（成功/失败及详情）

**使用场景**: 执行交易、自动化交易策略、批量下单

## 技术架构

### 核心类设计

#### PolymarketConfig
配置数据类，存储连接参数：
- `host`: API 主机地址
- `private_key`: 用户私钥
- `proxy_address`: Polymarket 代理地址
- `signature_type`: 签名类型 (1 或 2)
- `chain_id`: Polygon 链 ID (默认 137)

#### PolymarketMCPServer
主服务器类，提供以下核心方法：
- `__init__()`: 初始化服务器和客户端
- `_init_client()`: 初始化 Polymarket CLOB 客户端
- `get_markets()`: 获取市场列表
- `calculate_required_balance()`: 计算所需余额
- `place_order()`: 下单
- `get_tools()`: 获取工具定义
- `handle_tool_call()`: 异步处理工具调用

### 依赖关系

```
PolymarketMCPServer
├── py-clob-client (Polymarket 官方客户端)
├── mcp (Model Context Protocol SDK)
├── pydantic (数据验证)
└── python-dotenv (环境变量管理)
```

### 工作流程

```
用户/AI Agent
    ↓
MCP 协议请求
    ↓
PolymarketMCPServer.handle_tool_call()
    ↓
工具处理函数
├── get_markets()
├── calculate_required_balance()
└── place_order()
    ↓
py-clob-client
    ↓
Polymarket API (https://clob.polymarket.com)
    ↓
返回结果 (JSON)
```

## 功能特性

### 支持的订单类型

| 类型 | 全称 | 说明 |
|------|------|------|
| GTC | Good-Till-Cancelled | 订单保持活跃直到成交或取消 |
| FOK | Fill-Or-Kill | 订单必须立即完全成交，否则取消 |
| GTD | Good-Till-Date | 订单保持活跃直到指定日期 |

### 支持的登录方式

1. **Magic/Email 账户** (signature_type=1)
   - 使用 Magic Link 登录
   - 私钥从 https://reveal.magic.link/polymarket 获取

2. **浏览器钱包** (signature_type=2)
   - MetaMask、Coinbase Wallet 等
   - 私钥从钱包扩展导出

3. **直接 EOA 交易** (无代理)
   - 高级用户选项
   - 不需要代理地址

### 错误处理

完整的错误处理机制，包括：
- 参数验证
- 网络错误捕获
- 签名错误诊断
- 余额不足提示
- 详细的错误消息

### 日志记录

使用 Python 标准库 `logging` 模块：
- INFO: 正常操作日志
- WARNING: 配置警告
- ERROR: 错误信息

## 安全特性

1. **环境变量管理**: 私钥和敏感信息通过 `.env` 文件管理
2. **无硬编码凭据**: 所有配置参数从环境变量读取
3. **参数验证**: 所有输入参数都经过验证
4. **错误隔离**: 异常被捕获并返回为 JSON 错误响应

## 测试覆盖

单元测试套件 (`test_server.py`) 包含 14 个测试用例，覆盖：
- 配置管理
- 余额计算（正常情况和边界情况）
- 参数验证
- 错误处理
- 数据结构验证

**测试结果**: ✓ 全部通过

## 使用示例

### 示例 1: 查询市场
```python
from server import PolymarketMCPServer

server = PolymarketMCPServer()
markets = server.get_markets(limit=5, query="Trump")
for market in markets["markets"]:
    print(f"Market: {market['question']}")
```

### 示例 2: 计算所需余额
```python
balance = server.calculate_required_balance(
    price=0.55,
    size=100,
    side="BUY"
)
print(f"需要 {balance['required_balance']} USDC")
```

### 示例 3: 下单
```python
result = server.place_order(
    token_id="114304586861386186441621124384163963092522056897081085884483958561365015034812",
    price=0.01,
    size=5.0,
    side="BUY",
    order_type="GTC"
)
if result.get("success"):
    print(f"订单成功: {result['order_result']}")
else:
    print(f"订单失败: {result['error']}")
```

## 文档

### 主要文档

1. **README.md** (6.5 KB)
   - 快速开始指南
   - 工具接口详解
   - 常见错误及解决方案
   - 安全性建议

2. **INTEGRATION_GUIDE.md** (12 KB)
   - 详细集成指南
   - MCP 协议概述
   - 错误处理最佳实践
   - 高级用法示例

3. **PROJECT_SUMMARY.md** (本文件)
   - 项目概览
   - 技术架构
   - 功能特性

### 代码文档

- **server.py**: 详细的代码注释和 docstring
- **example_usage.py**: 5 个完整的使用示例
- **test_server.py**: 14 个单元测试用例

## 部署指南

### 本地开发

```bash
# 1. 克隆或下载项目
cd polymarket-mcp

# 2. 安装依赖
pip install -r requirements.txt

# 3. 配置凭据
cp .env.example .env
# 编辑 .env 文件

# 4. 运行测试
python test_server.py

# 5. 启动服务器
python server.py
```

### 生产部署

建议使用容器化部署（Docker）或云平台（AWS Lambda、Google Cloud Functions 等）。

## 扩展功能

可以添加以下功能来增强 MCP：

1. **订单管理**
   - 取消订单
   - 修改订单
   - 查询订单状态

2. **账户管理**
   - 获取账户余额
   - 获取交易历史
   - 获取持仓信息

3. **市场分析**
   - 获取市场价格历史
   - 计算市场流动性
   - 分析价格趋势

4. **WebSocket 支持**
   - 实时价格更新
   - 实时订单状态
   - 事件流处理

## 许可证

MIT License

## 支持和反馈

### 相关资源

- [Polymarket 官方文档](https://docs.polymarket.com/)
- [Polymarket 中文社区](https://polymarketcn.com/)
- [MCP 协议文档](https://modelcontextprotocol.io/)
- [py-clob-client GitHub](https://github.com/polymarket/py-clob-client)

### 常见问题

**Q: 如何获取私钥？**
A: 如果使用 Magic/Email 登录，从 https://reveal.magic.link/polymarket 获取。如果使用 Web3 钱包，从钱包扩展导出。

**Q: 支持哪些钱包？**
A: 支持 MetaMask、Coinbase Wallet、WalletConnect 等 EIP-191 兼容的钱包。

**Q: 如何处理负风险市场？**
A: 在 `place_order` 调用中设置 `negrisk=True`。

**Q: 可以同时下多个订单吗？**
A: 可以，通过循环调用 `place_order` 或使用异步处理。

## 版本信息

- **项目版本**: 1.0.0
- **创建日期**: 2026-03-08
- **Python 版本**: 3.7+
- **主要依赖版本**:
  - py-clob-client >= 0.1.0
  - mcp >= 0.1.0
  - pydantic >= 2.0.0
  - python-dotenv >= 1.0.0

## 更新日志

### v1.0.0 (2026-03-08)
- 初始版本发布
- 实现三个核心工具：get_markets、calculate_required_balance、place_order
- 支持 GTC、FOK、GTD 订单类型
- 支持负风险市场
- 完整的单元测试套件
- 详细的文档和集成指南

---

**项目作者**: Manus AI  
**最后更新**: 2026-03-08
