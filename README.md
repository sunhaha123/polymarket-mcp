# Polymarket MCP Server

一个基于 Model Context Protocol (MCP) 的 Polymarket 交易工具服务器，使 AI Agent 能够通过标准化接口与 Polymarket 交互。

## 功能特性

该 MCP 服务器提供以下核心功能：

- **市场查询** (`get_markets`): 获取活跃的 Polymarket 市场列表，支持按主题搜索
- **余额计算** (`calculate_required_balance`): 计算下达特定订单所需的 USDC 余额
- **下单操作** (`place_order`): 在 Polymarket 上创建并提交订单（支持 GTC、FOK、GTD 订单类型）

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置凭据

复制 `.env.example` 为 `.env` 并填入您的配置：

```bash
cp .env.example .env
```

编辑 `.env` 文件，填入以下信息：

- **POLYMARKET_PRIVATE_KEY**: 您的私钥
  - 如果使用 Magic/Email 登录，从 https://reveal.magic.link/polymarket 获取
  - 如果使用 Web3 钱包，从钱包扩展导出私钥

- **POLYMARKET_PROXY_ADDRESS**: 您的 Polymarket 代理地址
  - 登录 Polymarket 网站后，在个人资料图片下方显示

- **POLYMARKET_SIGNATURE_TYPE**: 签名类型
  - `1` 用于 Magic/Email 账户
  - `2` 用于浏览器钱包（MetaMask、Coinbase Wallet 等）

### 3. 运行服务器

```bash
python server.py
```

## 工具接口详解

### get_markets

获取 Polymarket 上的活跃市场列表。

**参数**:
- `limit` (可选，整数): 返回的市场数量限制，默认 10
- `query` (可选，字符串): 搜索关键词，用于按主题过滤市场（例如 "Trump"）

**返回示例**:
```json
{
  "markets": [
    {
      "id": "market_id_123",
      "question": "Will Trump win the 2024 election?",
      "tokens": [
        {
          "type": "YES",
          "token_id": "114304586861386186441621124384163963092522056897081085884483958561365015034812"
        },
        {
          "type": "NO",
          "token_id": "114304586861386186441621124384163963092522056897081085884483958561365015034813"
        }
      ]
    }
  ],
  "count": 1
}
```

### calculate_required_balance

计算下达特定订单所需的 USDC 余额。

**参数**:
- `price` (必填，浮点数): 代币价格，范围 0-1
- `size` (必填，浮点数): 购买或出售的代币数量
- `side` (必填，字符串): 订单方向，"BUY" 或 "SELL"

**计算公式**:
- 买入订单: `所需余额 = 价格 × 数量`
- 卖出订单: `所需余额 = (1 - 价格) × 数量`

**返回示例**:
```json
{
  "required_balance": 55.0,
  "currency": "USDC",
  "price": 0.55,
  "size": 100,
  "side": "BUY"
}
```

### place_order

在 Polymarket 上创建并提交订单。

**参数**:
- `token_id` (必填，字符串): 要交易的代币 ID
- `price` (必填，浮点数): 订单价格，范围 0-1
- `size` (必填，浮点数): 订单数量
- `side` (必填，字符串): 订单方向，"BUY" 或 "SELL"
- `order_type` (可选，字符串): 订单类型，默认 "GTC"
  - `GTC` (Good-Till-Cancelled): 订单保持活跃直到完全成交或手动取消
  - `FOK` (Fill-Or-Kill): 订单必须立即完全成交，否则被取消
  - `GTD` (Good-Till-Date): 订单保持活跃直到指定的到期时间
- `negrisk` (可选，布尔值): 是否为负风险市场，默认 false

**返回示例**:
```json
{
  "success": true,
  "order_result": {
    "order_id": "order_123456",
    "status": "accepted"
  },
  "details": {
    "token_id": "114304586861386186441621124384163963092522056897081085884483958561365015034812",
    "price": 0.01,
    "size": 5.0,
    "side": "BUY",
    "order_type": "GTC"
  }
}
```

## 常见错误及解决方案

| 错误 | 原因 | 解决方案 |
|------|------|--------|
| `invalid signature` | 错误的 Funder 和/或私钥 | 检查 POLYMARKET_PRIVATE_KEY 和 POLYMARKET_PROXY_ADDRESS 是否正确 |
| `invalid signature` | 错误的签名类型 | 确保 POLYMARKET_SIGNATURE_TYPE 与您的登录方式匹配 |
| `not enough balance` | USDC 余额不足 | 使用 `calculate_required_balance` 工具计算所需余额，并确保账户有足够的 USDC |
| `not enough allowance` | 未设置 USDC 额度 | 如果使用 MetaMask 或其他 Web3 钱包，需要在 Polymarket 网站上设置 USDC 额度 |

## 使用示例

### 示例 1: 查询市场

```python
from server import PolymarketMCPServer

server = PolymarketMCPServer()
markets = server.get_markets(limit=5, query="Trump")
print(markets)
```

### 示例 2: 计算所需余额

```python
from server import PolymarketMCPServer

server = PolymarketMCPServer()
balance = server.calculate_required_balance(price=0.55, size=100, side="BUY")
print(f"需要 {balance['required_balance']} USDC")
```

### 示例 3: 下单

```python
from server import PolymarketMCPServer

server = PolymarketMCPServer()
result = server.place_order(
    token_id="114304586861386186441621124384163963092522056897081085884483958561365015034812",
    price=0.01,
    size=5.0,
    side="BUY",
    order_type="GTC"
)
print(result)
```

## 架构设计

### 核心组件

1. **PolymarketMCPServer**: 主服务器类，管理 Polymarket 客户端和工具接口
2. **PolymarketConfig**: 配置数据类，存储连接参数
3. **Tool Handlers**: 三个工具的实现函数

### 工作流程

```
用户/AI Agent
    ↓
MCP 协议请求
    ↓
PolymarketMCPServer (handle_tool_call)
    ↓
工具处理函数 (get_markets / calculate_required_balance / place_order)
    ↓
py-clob-client
    ↓
Polymarket API
    ↓
返回结果
```

## 安全性建议

1. **不要在代码中硬编码私钥**，始终使用环境变量
2. **保护 .env 文件**，不要将其提交到版本控制系统
3. **定期轮换私钥**，特别是在共享环境中
4. **限制 API 访问权限**，仅在必要时启用交易功能
5. **验证订单参数**，在提交前检查价格、数量等信息

## 依赖项

- `py-clob-client`: Polymarket 官方 Python 客户端库
- `mcp`: Model Context Protocol 的 Python SDK
- `pydantic`: 数据验证和设置管理
- `python-dotenv`: 环境变量管理

## 许可证

MIT

## 支持

如有问题或建议，请参考以下资源：

- [Polymarket 官方文档](https://docs.polymarket.com/)
- [Polymarket 中文社区](https://polymarketcn.com/)
- [MCP 协议文档](https://modelcontextprotocol.io/)
- [py-clob-client GitHub](https://github.com/polymarket/py-clob-client)

## 更新日志

### v1.0.0 (2026-03-08)
- 初始版本发布
- 实现 get_markets、calculate_required_balance、place_order 三个核心工具
- 支持 GTC、FOK、GTD 订单类型
- 支持负风险市场
