# Polymarket MCP 集成指南

本指南说明如何将 Polymarket MCP 服务器集成到您的 AI Agent 或应用中。

## 目录

1. [快速集成](#快速集成)
2. [MCP 协议概述](#mcp-协议概述)
3. [工具接口详解](#工具接口详解)
4. [错误处理](#错误处理)
5. [最佳实践](#最佳实践)
6. [故障排查](#故障排查)

## 快速集成

### 步骤 1: 安装依赖

```bash
cd polymarket-mcp
pip install -r requirements.txt
```

### 步骤 2: 配置凭据

```bash
cp .env.example .env
# 编辑 .env 文件，填入您的 Polymarket 凭据
```

### 步骤 3: 启动 MCP 服务器

```bash
python server.py
```

### 步骤 4: 连接到 MCP 服务器

在您的应用中：

```python
from server import PolymarketMCPServer

# 初始化服务器
server = PolymarketMCPServer()

# 调用工具
markets = server.get_markets(limit=5)
balance = server.calculate_required_balance(price=0.5, size=100, side="BUY")
```

## MCP 协议概述

### 什么是 MCP？

Model Context Protocol (MCP) 是一种标准化协议，允许 AI 模型通过工具接口与外部系统交互。MCP 定义了以下核心概念：

- **工具 (Tools)**: 可调用的函数或操作
- **资源 (Resources)**: 可访问的数据或信息
- **提示 (Prompts)**: 预定义的消息模板

### MCP 工作流程

```
AI Agent
  ↓
MCP 客户端
  ↓
MCP 服务器 (Polymarket MCP)
  ↓
Polymarket API
  ↓
返回结果
```

## 工具接口详解

### 1. get_markets

**用途**: 获取 Polymarket 上的活跃市场列表。

**调用方式**:
```python
result = server.get_markets(limit=10, query="Trump")
```

**参数说明**:

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| limit | int | 否 | 10 | 返回的市场数量 |
| query | str | 否 | None | 搜索关键词 |

**返回值**:
```json
{
  "markets": [
    {
      "id": "market_id",
      "question": "Will Trump win?",
      "tokens": [
        {"type": "YES", "token_id": "token_id_yes"},
        {"type": "NO", "token_id": "token_id_no"}
      ]
    }
  ],
  "count": 1
}
```

**错误处理**:
```python
result = server.get_markets()
if "error" in result:
    print(f"Error: {result['error']}")
else:
    for market in result["markets"]:
        print(f"Market: {market['question']}")
```

### 2. calculate_required_balance

**用途**: 计算下达订单所需的 USDC 余额。

**调用方式**:
```python
result = server.calculate_required_balance(price=0.55, size=100, side="BUY")
```

**参数说明**:

| 参数 | 类型 | 必填 | 范围 | 说明 |
|------|------|------|------|------|
| price | float | 是 | 0-1 | 代币价格 |
| size | float | 是 | >0 | 代币数量 |
| side | str | 是 | BUY/SELL | 订单方向 |

**计算公式**:
- BUY: `required_balance = price × size`
- SELL: `required_balance = (1 - price) × size`

**返回值**:
```json
{
  "required_balance": 55.0,
  "currency": "USDC",
  "price": 0.55,
  "size": 100,
  "side": "BUY"
}
```

**使用示例**:
```python
# 检查余额是否足够
required = server.calculate_required_balance(price=0.5, size=200, side="BUY")
user_balance = get_user_balance()  # 获取用户余额

if user_balance >= required["required_balance"]:
    print("余额充足，可以下单")
else:
    print(f"余额不足，需要 {required['required_balance']} USDC")
```

### 3. place_order

**用途**: 在 Polymarket 上创建并提交订单。

**调用方式**:
```python
result = server.place_order(
    token_id="token_id_123",
    price=0.01,
    size=5.0,
    side="BUY",
    order_type="GTC",
    negrisk=False
)
```

**参数说明**:

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| token_id | str | 是 | - | 代币 ID |
| price | float | 是 | - | 订单价格 (0-1) |
| size | float | 是 | - | 订单数量 |
| side | str | 是 | - | BUY 或 SELL |
| order_type | str | 否 | GTC | GTC/FOK/GTD |
| negrisk | bool | 否 | false | 负风险市场标志 |

**订单类型说明**:

| 类型 | 全称 | 说明 |
|------|------|------|
| GTC | Good-Till-Cancelled | 订单保持活跃直到成交或取消 |
| FOK | Fill-Or-Kill | 订单必须立即完全成交，否则取消 |
| GTD | Good-Till-Date | 订单保持活跃直到指定日期 |

**返回值**:
```json
{
  "success": true,
  "order_result": {
    "order_id": "order_123",
    "status": "accepted"
  },
  "details": {
    "token_id": "token_id_123",
    "price": 0.01,
    "size": 5.0,
    "side": "BUY",
    "order_type": "GTC"
  }
}
```

**错误返回**:
```json
{
  "error": "not enough balance / allowance",
  "details": {
    "token_id": "token_id_123",
    "side": "BUY"
  }
}
```

## 错误处理

### 常见错误及解决方案

#### 1. `invalid signature` 错误

**原因**: 私钥或代理地址配置错误

**解决方案**:
```python
# 检查环境变量
import os
print("Private Key:", os.getenv("POLYMARKET_PRIVATE_KEY")[:10] + "...")
print("Proxy Address:", os.getenv("POLYMARKET_PROXY_ADDRESS"))
print("Signature Type:", os.getenv("POLYMARKET_SIGNATURE_TYPE"))
```

#### 2. `not enough balance` 错误

**原因**: USDC 余额不足

**解决方案**:
```python
# 先计算所需余额
required = server.calculate_required_balance(
    price=0.5,
    size=100,
    side="BUY"
)
print(f"需要 {required['required_balance']} USDC")

# 确保账户有足够的 USDC
# 从交易所充值或转账
```

#### 3. `not enough allowance` 错误

**原因**: 未设置 USDC 额度（仅限 Web3 钱包）

**解决方案**:
```
1. 登录 Polymarket 网站
2. 连接您的 Web3 钱包
3. 在 "Settings" 中设置 USDC 额度
4. 批准交易
```

#### 4. 客户端未初始化

**原因**: 缺少必要的环境变量

**解决方案**:
```python
from server import PolymarketMCPServer

server = PolymarketMCPServer()

if server.client is None:
    print("错误：客户端未初始化")
    print("请设置以下环境变量：")
    print("  - POLYMARKET_PRIVATE_KEY")
    print("  - POLYMARKET_PROXY_ADDRESS")
```

## 最佳实践

### 1. 错误处理

始终检查返回值中的错误：

```python
def safe_place_order(token_id, price, size, side):
    result = server.place_order(
        token_id=token_id,
        price=price,
        size=size,
        side=side
    )
    
    if "error" in result:
        print(f"订单失败: {result['error']}")
        return None
    
    if result.get("success"):
        print(f"订单成功: {result['order_result']}")
        return result
    
    return None
```

### 2. 验证参数

在提交订单前验证所有参数：

```python
def validate_order_params(token_id, price, size, side):
    errors = []
    
    if not token_id:
        errors.append("token_id 不能为空")
    
    if not (0 <= price <= 1):
        errors.append("price 必须在 0-1 之间")
    
    if size <= 0:
        errors.append("size 必须大于 0")
    
    if side not in ["BUY", "SELL"]:
        errors.append("side 必须是 BUY 或 SELL")
    
    return errors

# 使用
errors = validate_order_params(token_id, 0.5, 100, "BUY")
if errors:
    for error in errors:
        print(f"验证错误: {error}")
else:
    result = server.place_order(token_id, 0.5, 100, "BUY")
```

### 3. 日志记录

记录所有重要操作：

```python
import logging

logger = logging.getLogger(__name__)

def place_order_with_logging(token_id, price, size, side):
    logger.info(f"尝试下单: {side} {size} @ {price}")
    
    result = server.place_order(token_id, price, size, side)
    
    if "error" in result:
        logger.error(f"下单失败: {result['error']}")
    else:
        logger.info(f"下单成功: {result['order_result']}")
    
    return result
```

### 4. 重试机制

对于临时性错误实现重试：

```python
import time

def place_order_with_retry(token_id, price, size, side, max_retries=3):
    for attempt in range(max_retries):
        try:
            result = server.place_order(token_id, price, size, side)
            
            if "error" not in result:
                return result
            
            # 如果是临时错误，重试
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt  # 指数退避
                logger.warning(f"下单失败，{wait_time}秒后重试...")
                time.sleep(wait_time)
        
        except Exception as e:
            logger.error(f"异常: {e}")
            if attempt == max_retries - 1:
                raise
    
    return {"error": "Max retries exceeded"}
```

## 故障排查

### 问题 1: 模块导入错误

**症状**: `ImportError: No module named 'py_clob_client'`

**解决方案**:
```bash
pip install -r requirements.txt
```

### 问题 2: 环境变量未读取

**症状**: "Polymarket client not initialized"

**解决方案**:
```bash
# 检查 .env 文件是否存在
ls -la .env

# 检查环境变量是否设置
echo $POLYMARKET_PRIVATE_KEY
echo $POLYMARKET_PROXY_ADDRESS

# 手动设置环境变量
export POLYMARKET_PRIVATE_KEY="your_key"
export POLYMARKET_PROXY_ADDRESS="your_address"
```

### 问题 3: 网络连接问题

**症状**: 连接超时或无法访问 API

**解决方案**:
```bash
# 检查网络连接
ping clob.polymarket.com

# 检查 API 状态
curl https://clob.polymarket.com/health
```

### 问题 4: 订单被拒绝

**症状**: "invalid signature" 或其他拒绝错误

**解决方案**:
1. 验证私钥和代理地址是否正确
2. 检查签名类型是否与登录方式匹配
3. 确保账户有足够的 USDC 和额度
4. 查看详细错误日志

## 高级用法

### 异步调用

```python
import asyncio

async def async_place_order():
    result = await server.handle_tool_call(
        "place_order",
        {
            "token_id": "token_id_123",
            "price": 0.5,
            "size": 100,
            "side": "BUY"
        }
    )
    return result

# 运行
result = asyncio.run(async_place_order())
```

### 批量操作

```python
def place_multiple_orders(orders):
    results = []
    for order in orders:
        result = server.place_order(
            token_id=order["token_id"],
            price=order["price"],
            size=order["size"],
            side=order["side"]
        )
        results.append(result)
    return results

# 使用
orders = [
    {"token_id": "id1", "price": 0.5, "size": 100, "side": "BUY"},
    {"token_id": "id2", "price": 0.3, "size": 50, "side": "SELL"},
]
results = place_multiple_orders(orders)
```

## 支持和反馈

如有问题，请参考：

- [README.md](README.md) - 基本使用说明
- [Polymarket 官方文档](https://docs.polymarket.com/)
- [MCP 协议文档](https://modelcontextprotocol.io/)
