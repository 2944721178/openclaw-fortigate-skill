#!/usr/bin/env python3
"""
FortiGate Firewall Skill - 命令处理器
支持通过 API 连接和管理 FortiGate 防火墙设备
"""

import sys
import os
import re

# 添加 API 库路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'fortigate-api'))

from client import FortiGateAPI
from commands import QuickCommands


def get_device_config(device_name=None):
    """
    获取设备配置（从 TOOLS.md 或环境变量）
    
    优先级：环境变量 > TOOLS.md > 默认值
    """
    devices = {}
    
    # 1. 首先尝试从环境变量读取（最高优先级）
    env_host = os.environ.get('FORTIGATE_HOST')
    env_user = os.environ.get('FORTIGATE_USER', 'admin')
    env_pass = os.environ.get('FORTIGATE_PASSWORD', '')
    env_token = os.environ.get('FORTIGATE_API_TOKEN', '')
    
    if env_host:
        devices['default'] = {
            'host': env_host,
            'username': env_user,
            'password': env_pass,
            'api_token': env_token
        }
    
    # 2. 从 TOOLS.md 读取配置
    tools_md_path = os.path.expanduser('~/.openclaw/workspace/TOOLS.md')
    if os.path.exists(tools_md_path):
        try:
            with open(tools_md_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 解析 FortiGate 设备配置
            # 格式：- **名称**：IP, 用户名，密码，Token(可选)
            fortigate_section = re.search(r'###\s*FortiGate 设备.*?\n(.*?)(?=\n###|\Z)', content, re.DOTALL | re.IGNORECASE)
            if fortigate_section:
                section_text = fortigate_section.group(1)
                
                # 提取每个设备配置
                device_pattern = r'-\s*\*\*([^*]+)\*\*[:：]\s*([^,\n]+),\s*([^,\n]+),\s*([^,\n]+)(?:,\s*(.+?))?\s*$'
                matches = re.findall(device_pattern, section_text, re.MULTILINE)
                
                for name, host, username, password, token in matches:
                    device_key = name.strip().lower()
                    devices[device_key] = {
                        'host': host.strip(),
                        'username': username.strip(),
                        'password': password.strip(),
                        'api_token': token.strip() if token else ''
                    }
        except Exception as e:
            print(f"⚠️ 读取 TOOLS.md 失败：{e}")
    
    # 3. 返回请求的设备配置
    if device_name:
        if device_name.lower() in ['default', '默认'] and 'default' in devices:
            return devices['default']
        return devices.get(device_name.lower())
    
    # 没有指定设备时，返回第一个可用的
    if 'default' in devices:
        return devices['default']
    if devices:
        return list(devices.values())[0]
    
    return None


def format_status(api, quick):
    """格式化设备状态"""
    status = quick.system.get_status()
    resource = quick.system.get_resource()
    
    lines = [
        "🛡️  FortiGate 防火墙设备状态",
        "=" * 60,
    ]
    
    if 'results' in status:
        result = status['results']
        lines.append(f"  主机名：{result.get('hostname', 'N/A')}")
        lines.append(f"  序列号：{result.get('serial', 'N/A')}")
        lines.append(f"  型号：{result.get('model', 'N/A')}")
        lines.append(f"  版本：{result.get('version', 'N/A')}")
        lines.append(f"  运行时间：{result.get('uptime', 'N/A')}")
    
    if 'results' in resource:
        res = resource['results']
        lines.append(f"  CPU 使用率：{res.get('cpu', 'N/A')}%")
        lines.append(f"  内存使用率：{res.get('memory', 'N/A')}%")
    
    lines.append("=" * 60)
    return "\n".join(lines)


def format_interfaces(api, quick):
    """格式化网络接口列表"""
    lines = [
        "🔌 网络接口",
        "=" * 60,
    ]
    
    interfaces = quick.network.get_interfaces()
    if interfaces:
        for iface in interfaces:
            name = iface.get('name', 'N/A')
            status = iface.get('status', 'N/A')
            ip = iface.get('ip', 'N/A')
            type_ = iface.get('type', 'N/A')
            
            status_icon = "✅" if status == 'up' else "❌"
            lines.append(f"  {status_icon} {name} ({type_})")
            lines.append(f"      状态：{status} | IP: {ip}")
    else:
        lines.append("  (无接口信息)")
    
    return "\n".join(lines)


def format_sessions(api, quick):
    """格式化会话统计"""
    lines = [
        "📊 会话统计",
        "=" * 60,
    ]
    
    sessions = quick.security.get_sessions()
    if sessions and 'results' in sessions:
        result = sessions['results']
        lines.append(f"  活动会话：{result.get('count', 'N/A')}")
        lines.append(f"  峰值会话：{result.get('peak', 'N/A')}")
        lines.append(f"  新建速率：{result.get('rate', 'N/A')} 会话/秒")
    else:
        lines.append("  (无会话信息)")
    
    return "\n".join(lines)


def format_firewall(api, quick):
    """格式化防火墙策略"""
    lines = [
        "🔥 防火墙策略",
        "=" * 60,
    ]
    
    policy = quick.security.get_policy()
    if policy and 'results' in policy:
        result = policy['results']
        lines.append(f"  总策略数：{len(result)}")
        lines.append(f"\n  前 10 条策略:")
        
        for i, p in enumerate(result[:10], 1):
            name = p.get('name', f"policy-{p.get('policyid', 'N/A')}")
            src = p.get('srcintf', 'N/A')
            dst = p.get('dstintf', 'N/A')
            action = p.get('action', 'N/A')
            status = p.get('status', 'N/A')
            
            status_icon = "✅" if status == 'enable' else "❌"
            lines.append(f"  {i}. [{status_icon}] {name}: {src} → {dst} ({action})")
    else:
        lines.append("  (无策略信息)")
    
    return "\n".join(lines)


def format_vpn(api, quick):
    """格式化 VPN 状态"""
    lines = [
        "🔐 VPN 状态",
        "=" * 60,
    ]
    
    # IPsec VPN
    ipsec = quick.vpn.get_ipsec()
    if ipsec and 'results' in ipsec:
        lines.append(f"\n📡 IPsec VPN:")
        for tunnel in ipsec['results'][:5]:
            name = tunnel.get('name', 'N/A')
            status = tunnel.get('status', 'N/A')
            status_icon = "✅" if status == 'up' else "❌"
            lines.append(f"  {status_icon} {name}: {status}")
    
    # SSL VPN
    ssl = quick.vpn.get_ssl()
    if ssl and 'results' in ssl:
        lines.append(f"\n🌐 SSL VPN:")
        result = ssl['results']
        lines.append(f"  在线用户：{result.get('users', 'N/A')}")
        lines.append(f"  隧道状态：{result.get('status', 'N/A')}")
    
    return "\n".join(lines)


def format_health(api, quick):
    """格式化健康检查"""
    lines = [
        "💚 健康检查",
        "=" * 60,
    ]
    
    status = quick.system.get_status()
    resource = quick.system.get_resource()
    
    issues = []
    
    # 检查 CPU
    if 'results' in resource:
        cpu = resource['results'].get('cpu', 0)
        if cpu > 80:
            issues.append(f"⚠️  CPU 使用率高：{cpu}%")
        else:
            lines.append(f"✅ CPU: {cpu}%")
    
    # 检查内存
    if 'results' in resource:
        mem = resource['results'].get('memory', 0)
        if mem > 85:
            issues.append(f"⚠️  内存使用率高：{mem}%")
        else:
            lines.append(f"✅ 内存：{mem}%")
    
    # 检查运行时间
    if 'results' in status:
        uptime = status['results'].get('uptime', '')
        lines.append(f"✅ 运行时间：{uptime}")
    
    if issues:
        lines.append("\n" + "\n".join(issues))
    else:
        lines.append("\n✅ 所有指标正常")
    
    return "\n".join(lines)


def execute_command(device, command):
    """
    执行 FortiGate 命令
    
    支持空密码和 API Token 两种情况
    """
    config = get_device_config(device)
    
    if not config:
        error_msg = "❌ 未找到设备配置\n\n"
        error_msg += "请在 TOOLS.md 中添加 FortiGate 设备配置:\n"
        error_msg += "```markdown\n"
        error_msg += "### FortiGate 设备\n"
        error_msg += "- **office**: 192.168.1.1, admin, password, token(可选)\n"
        error_msg += "- **branch**: 10.0.1.1, admin, password\n"
        error_msg += "```\n"
        error_msg += "\n或使用环境变量:\n"
        error_msg += "- `FORTIGATE_HOST`: 设备 IP\n"
        error_msg += "- `FORTIGATE_USER`: 用户名 (可选，默认 admin)\n"
        error_msg += "- `FORTIGATE_PASSWORD`: 密码\n"
        error_msg += "- `FORTIGATE_API_TOKEN`: API Token (可选，优先使用)"
        return error_msg
    
    try:
        # 显示连接信息
        auth_info = "(API Token)" if config.get('api_token') else "(用户名密码)"
        print(f"🔌 连接设备：{config['host']} [{config['username']}] {auth_info}")
        
        api = FortiGateAPI(
            config['host'],
            config['username'],
            config['password'],
            config.get('api_token', ''),
            timeout=15
        )
        
        if not api.connect():
            return f"❌ 无法连接到 {config['host']}\n\n请检查:\n1. 设备 IP 是否正确\n2. 网络是否可达\n3. API 服务是否启用（HTTPS 端口 443）"
        
        quick = QuickCommands(api)
        
        # 根据命令类型返回不同格式
        if 'status' in command.lower() or '状态' in command:
            result = format_status(api, quick)
        elif 'interface' in command.lower() or '接口' in command:
            result = format_interfaces(api, quick)
        elif 'session' in command.lower() or '会话' in command:
            result = format_sessions(api, quick)
        elif 'firewall' in command.lower() or '防火墙' in command or '策略' in command:
            result = format_firewall(api, quick)
        elif 'vpn' in command.lower():
            result = format_vpn(api, quick)
        elif 'health' in command.lower() or '健康' in command:
            result = format_health(api, quick)
        elif 'resource' in command.lower() or '资源' in command or 'cpu' in command or '内存' in command:
            resource = quick.system.get_resource()
            result = f"系统资源:\n{json.dumps(resource, indent=2, ensure_ascii=False)}" if resource else "(无数据)"
        elif 'version' in command.lower() or '版本' in command:
            version = quick.system.get_firmware()
            result = f"固件版本：{version}"
        else:
            result = f"⚠️  未知命令：{command}\n\n支持的命令：状态/接口/会话/防火墙/VPN/健康"
        
        api.disconnect()
        return result
    
    except Exception as e:
        return f"❌ 错误：{type(e).__name__}: {e}"


def handle_message(message):
    """处理用户消息"""
    original_message = message
    message = message.lower().strip()
    
    # 解析命令
    if 'fortigate' in message or 'fortinet' in message or '飞塔' in message or '防火墙' in message:
        # 提取设备名称
        device = None
        
        # 尝试从 TOOLS.md 中匹配已配置的设备名称
        tools_md_path = os.path.expanduser('~/.openclaw/workspace/TOOLS.md')
        if os.path.exists(tools_md_path):
            try:
                with open(tools_md_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                fortigate_section = re.search(r'###\s*FortiGate 设备.*?\n(.*?)(?=\n###|\Z)', content, re.DOTALL | re.IGNORECASE)
                if fortigate_section:
                    section_text = fortigate_section.group(1)
                    device_names = re.findall(r'\*\*([^*]+)\*\*', section_text)
                    
                    for name in device_names:
                        if name.strip().lower() in message or name.strip() in original_message:
                            device = name.strip().lower()
                            break
            except:
                pass
        
        # 如果没有匹配到设备名称，使用默认值
        if not device:
            device = 'default'
        
        # 检查命令类型
        if '状态' in message or 'status' in message or '健康' in message:
            return execute_command(device, 'status')
        elif '接口' in message or 'interface' in message:
            return execute_command(device, 'interfaces')
        elif '会话' in message or 'session' in message:
            return execute_command(device, 'sessions')
        elif '防火墙' in message or 'firewall' in message or '策略' in message:
            return execute_command(device, 'firewall')
        elif 'vpn' in message:
            return execute_command(device, 'vpn')
        elif '健康' in message or 'health' in message:
            return execute_command(device, 'health')
    
    return None  # 不是本 skill 处理的命令


if __name__ == '__main__':
    # 测试
    if len(sys.argv) > 1:
        device = sys.argv[1] if len(sys.argv) > 1 else 'default'
        command = sys.argv[2] if len(sys.argv) > 2 else 'status'
        print(execute_command(device, command))
    else:
        print("用法：python handler.py [设备] [命令]")
        print("示例：python handler.py office status")
