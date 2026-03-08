# Polymarket MCP 快速开始指南

## 5 分钟快速上手

### 步骤 1: 安装

```bash
# 进入项目目录
cd polymarket-mcp

# 安装依赖
pip install -r requirements.txt
```

### 步骤 2: 配置

```bash
# 复制配置模板
cp .env.example .env

# 编辑 .env 文件，填入您的凭据
nano .env
```

**需要填入的信息**:
- `POLYMARKET_PRIVATE_KEY`: 您的私钥
- `POLYMARKET_PROXY_ADDRESS`: 您的代理地址
- `POLYMARKET_SIGNATURE_TYPE`: 1 (Magic/Email) 或 2 (钱包)

### 步骤 3: 运行

```bash
# 启动 MCP 服务器
python server.py
```

## 常见任务

### 查询市场

```python
from server import PolymarketMCPServer

server = PolymarketMCPServer()

# 获取最新的 5 个市场
markets = server.get_markets(limit=5)
print(markets)

# 搜索特定主题
trump_markets = server.get_markets(query="Trump", limit=3)
```

### 计算所需余额

```python
# 计算买入 100 个代币所需的 USDC（价格 0.55）
balance = server.calculate_required_balance(
    price=0.55,
    size=100,
    side="BUY"
)
print(f"需要 {balance['required_balance']} USDC")
```

### 下单

```python
# 下一个 BUY 订单
result = server.place_order(
    token_id="114304586861386186441621124384163963092522056897081085884483958561365015034812",
    price=0.01,
    size=5.0,
    side="BUY",
    order_type="GTC"
)

if result.get("success"):
    print("✓ 订单成功")
else:
    print(f"✗ 订单失败: {result['error']}")
```

## 获取私钥

### 方式 1: Magic Link (推荐)

1. 访问 https://reveal.magic.link/polymarket
2. 使用您的 Polymarket 账户登录
3. 复制显示的私钥

### 方式 2: Web3 钱包

1. 打开 MetaMask 或其他钱包
2. 点击账户菜单 → 账户详情
3. 点击"导出私钥"
4. 确认并复制私钥

## 获取代理地址

1. 登录 Polymarket 网站
2. 点击您的个人资料图片
3. 在下拉菜单中找到您的代理地址
4. 复制并粘贴到 `.env` 文件

## 常见错误

| 错误 | 解决方案 |
|------|--------|
| `ModuleNotFoundError: No module named 'dotenv'` | 运行 `pip install -r requirements.txt` |
| `invalid signature` | 检查私钥和代理地址是否正确 |
| `not enough balance` | 确保账户有足够的 USDC |
| `Polymarket client not initialized` | 检查 `.env` 文件中的凭据 |

## 下一步

- 查看 [README.md](README.md) 了解详细的工具接口
- 查看 [INTEGRATION_GUIDE.md](INTEGRATION_GUIDE.md) 了解高级用法
- 查看 [example_usage.py](example_usage.py) 了解完整示例

## 需要帮助？

- 查看 [Polymarket 官方文档](https://docs.polymarket.com/)
- 访问 [Polymarket 中文社区](https://polymarketcn.com/)
- 查看项目中的 README.md 和 INTEGRATION_GUIDE.md

---

**提示**: 第一次使用时，建议先用小额订单测试系统是否正常工作。
