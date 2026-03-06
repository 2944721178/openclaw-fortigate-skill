---
name: fortigate
description: 监控 FortiGate 防火墙运行状态，包括系统健康、接口状态、会话统计和 VPN 状态。支持 API Token 和用户名密码两种认证方式。当用户需要检查 FortiGate 防火墙状态、获取系统指标或监控网络安全时使用此技能。
---

# FortiGate 防火墙监控技能

本技能提供 FortiGate 防火墙运行状态的监控功能，支持通过 REST API 获取防火墙状态信息。

## 快速开始

### 1. 配置访问信息

首先需要配置 FortiGate 防火墙的访问信息。有三种方式：

**方式一：环境变量（推荐）**
```bash
export FORTIGATE_HOST=192.168.1.1
export FORTIGATE_USER=admin
export FORTIGATE_PASSWORD=your_password
# 或使用 API Token（更安全）
export FORTIGATE_API_TOKEN=your_api_token
```

**方式二：配置文件（TOOLS.md）**
在 `~/.openclaw/workspace/TOOLS.md` 中添加：
```markdown
### FortiGate 设备
- **office**: 192.168.1.1, admin, password, token(可选)
- **branch**: 10.0.1.1, admin, password
```

**方式三：直接命令中使用**
```
fortigate 192.168.1.1 状态
```

### 2. 使用示例

```bash
# 查看设备状态
fortigate 状态
fortigate office 状态

# 查看接口
fortigate 接口

# 查看会话统计
fortigate 会话

# 查看防火墙策略
fortigate 防火墙

# 查看 VPN 状态
fortigate vpn

# 健康检查
fortigate 健康
```

## 支持命令

| 命令 | 说明 |
|------|------|
| `状态` / `status` | 查看设备状态（主机名、版本、运行时间） |
| `接口` / `interface` | 查看网络接口列表和状态 |
| `会话` / `session` | 查看会话统计（活动会话、速率） |
| `防火墙` / `firewall` | 查看防火墙策略 |
| `VPN` | 查看 IPsec/SSL VPN 状态 |
| `健康` / `health` | 健康检查（CPU、内存、告警） |

## 示例输出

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
  ✅ dmz (physical)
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

## API Token 获取

1. 登录 FortiGate Web 界面
2. 进入 **系统管理** → **管理员** → **API Token**
3. 点击 **创建 Token**
4. 设置权限（建议只读）
5. 复制 Token 并保存

## 安全注意事项

1. **使用 API Token**：优先使用 Token 而非用户名密码
2. **只读账户**：创建专用的只读监控账户
3. **限制访问**：在 FortiGate 上限制 API 访问源 IP
4. **定期轮换**：定期更换 API Token

## 故障排除

### 常见问题

1. **连接失败**
   - 检查网络连通性：`ping <fortigate_ip>`
   - 验证 HTTPS 端口：`telnet <fortigate_ip> 443`
   - 确认 API 已启用

2. **认证失败**
   - 验证用户名/密码
   - 检查 API Token 有效性
   - 确认用户有监控权限

3. **SSL 证书错误**
   - 自签名证书需设置 `verify_ssl=false`
   - 或使用环境变量跳过验证

### 调试模式

```bash
# 启用详细输出
export FORTIGATE_DEBUG=1
```

## 参考文档

- [FortiGate API 文档](https://docs.fortinet.com/document/fortigate)
- [OpenClaw 技能指南](https://docs.openclaw.ai)
