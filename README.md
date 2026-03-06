# FortiGate 防火墙监控技能

[![OpenClaw 技能](https://img.shields.io/badge/OpenClaw-技能-blue.svg)](https://openclaw.ai)
[![许可证：MIT](https://img.shields.io/badge/许可证-MIT-yellow.svg)](LICENSE)
[![Python 3.7+](https://img.shields.io/badge/Python-3.7+-green.svg)](https://www.python.org)

一个完整的 OpenClaw 技能，用于监控 FortiGate 防火墙状态、健康度和性能指标。

## 📋 功能特性

- ✅ **系统健康监控**：CPU、内存、磁盘使用率、运行时间
- ✅ **网络接口状态**：接口状态、流量统计、错误计数
- ✅ **会话统计**：活动会话、会话速率、峰值
- ✅ **防火墙策略**：策略列表、命中数、状态
- ✅ **VPN 监控**：IPsec/SSL VPN 隧道状态
- ✅ **双认证方式**：API Token 和用户名密码
- ✅ **多设备支持**：配置多个 FortiGate 设备
- ✅ **中文命令**：支持中文自然语言查询

## 🚀 快速开始

### 先决条件

- Python 3.7+
- OpenClaw 已安装
- FortiGate 防火墙启用 API 访问

### 安装

技能已内置在 OpenClaw 中，只需配置设备信息即可使用。

### 配置

**在 `TOOLS.md` 中添加设备配置：**

```markdown
### FortiGate 设备
- **office**: 192.168.1.1, admin, password, token(可选)
- **branch**: 10.0.1.1, admin, password
```

**或使用环境变量：**

```bash
export FORTIGATE_HOST=192.168.1.1
export FORTIGATE_USER=admin
export FORTIGATE_PASSWORD=your_password
export FORTIGATE_API_TOKEN=your_api_token  # 可选，优先使用
```

## 📖 用法

### 自然语言命令

```bash
# 查看设备状态
fortigate 状态
fortigate office 状态

# 查看接口
fortigate 接口
fortigate 查看 wan 接口

# 查看会话
fortigate 会话
fortigate 会话统计

# 查看防火墙
fortigate 防火墙
fortigate 策略

# 查看 VPN
fortigate vpn
fortigate ipsec

# 健康检查
fortigate 健康
fortigate 健康检查
```

### 可用命令

| 命令 | 说明 | 示例 |
|------|------|------|
| `状态` | 查看设备状态 | `fortigate 状态` |
| `接口` | 查看网络接口 | `fortigate 接口` |
| `会话` | 查看会话统计 | `fortigate 会话` |
| `防火墙` | 查看防火墙策略 | `fortigate 防火墙` |
| `VPN` | 查看 VPN 状态 | `fortigate vpn` |
| `健康` | 健康检查 | `fortigate 健康` |

## 📊 示例输出

### 设备状态

```
🛡️  FortiGate 防火墙设备状态
============================================================
  主机名：FGT60F3X19000000
  序列号：FGT60F3X19000000
  型号：FortiGate-60F
  版本：v7.2.5
  运行时间：15 天 3 小时 20 分钟
  CPU 使用率：15%
  内存使用率：45%
============================================================
```

### 接口状态

```
🔌 网络接口
============================================================
  ✅ wan (physical)
      状态：up | IP: 203.0.113.1
  ✅ lan (physical)
      状态：up | IP: 192.168.1.1
  ❌ dmz (physical)
      状态：down | IP: 10.0.1.1
============================================================
```

### 会话统计

```
📊 会话统计
============================================================
  活动会话：1250
  峰值会话：2500
  新建速率：15 会话/秒
============================================================
```

### 防火墙策略

```
🔥 防火墙策略
============================================================
  总策略数：25

  前 10 条策略:
  1. [✅] policy1: wan → lan (accept)
  2. [✅] policy2: lan → wan (accept)
  3. [❌] policy3: dmz → wan (deny)
============================================================
```

## 🔐 API Token 获取

1. 登录 FortiGate Web 界面
2. 进入 **系统管理** → **管理员** → **API Token**
3. 点击 **创建 Token**
4. 设置权限（建议只读）
5. 复制 Token 并保存到安全位置

## 🛠️ 故障排除

### 连接失败

```bash
# 检查网络连通性
ping 192.168.1.1

# 检查 HTTPS 端口
telnet 192.168.1.1 443

# 检查 API 是否启用
# 在 FortiGate CLI 执行：
config system api
    show
end
```

### 认证失败

- 验证用户名/密码是否正确
- 检查 API Token 是否有效
- 确认用户有监控权限（至少 Read 权限）

### SSL 证书问题

如使用自签名证书，在配置中添加：
```python
verify_ssl = False
```

## 📁 项目结构

```
fortigate/
├── SKILL.md                    # OpenClaw 技能定义
├── README.md                   # 本文件
├── handler.py                  # 命令处理器
└── fortigate-api/              # Python API 客户端
    ├── __init__.py
    ├── client.py               # 核心 API 客户端
    └── commands.py             # 常用命令封装
```

## 🔒 安全建议

1. **使用 API Token**：优先使用 Token 而非用户名密码
2. **只读账户**：创建专用的只读监控账户
3. **限制访问**：在 FortiGate 上限制 API 访问源 IP
4. **定期轮换**：定期更换 API Token
5. **加密存储**：配置文件不要明文存储密码

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License

## 🔗 相关链接

- [OpenClaw 文档](https://docs.openclaw.ai)
- [FortiGate API 文档](https://docs.fortinet.com/document/fortigate)
- [Fortinet 官方支持](https://support.fortinet.com)

## 👨‍💻 作者

虾哥 🤖

---

**注意**: 此技能与 Fortinet 无官方关联。使用时请自行承担风险，并确保符合组织的安全策略。
