#!/usr/bin/env python3
"""
FortiGate Quick Commands - 常用命令封装
"""

from typing import Dict, List, Any, Optional
from .client import FortiGateAPI


class QuickCommands:
    """FortiGate 快速命令封装"""
    
    def __init__(self, api: FortiGateAPI):
        self.api = api
        self.system = SystemCommands(api)
        self.network = NetworkCommands(api)
        self.security = SecurityCommands(api)
        self.vpn = VPNCommands(api)


class SystemCommands:
    """系统相关命令"""
    
    def __init__(self, api: FortiGateAPI):
        self.api = api
    
    def get_status(self) -> Dict[str, Any]:
        """获取系统状态"""
        return self.api.api_get('/api/v2/monitor/system/status') or {}
    
    def get_resource(self) -> Dict[str, Any]:
        """获取系统资源（CPU/内存）"""
        return self.api.api_get('/api/v2/monitor/system/resource/usage') or {}
    
    def get_hardware(self) -> Dict[str, Any]:
        """获取硬件信息"""
        return self.api.api_get('/api/v2/monitor/system/hardware-status') or {}
    
    def get_time(self) -> Dict[str, Any]:
        """获取系统时间"""
        return self.api.api_get('/api/v2/monitor/system/time') or {}
    
    def get_firmware(self) -> str:
        """获取固件版本"""
        status = self.get_status()
        if 'results' in status:
            return status['results'].get('version', 'N/A')
        return 'N/A'


class NetworkCommands:
    """网络相关命令"""
    
    def __init__(self, api: FortiGateAPI):
        self.api = api
    
    def get_interfaces(self) -> List[Dict[str, Any]]:
        """获取网络接口列表"""
        result = self.api.api_get('/api/v2/monitor/system/interface/select')
        return result.get('results', []) if result else []
    
    def get_interface_stats(self, name: str) -> Dict[str, Any]:
        """获取接口统计"""
        return self.api.api_get(f'/api/v2/monitor/system/interface/{name}') or {}
    
    def get_dns(self) -> Dict[str, Any]:
        """获取 DNS 配置"""
        return self.api.api_get('/api/v2/monitor/system/dns') or {}
    
    def get_routing(self) -> Dict[str, Any]:
        """获取路由表"""
        return self.api.api_get('/api/v2/monitor/router/ipv4') or {}
    
    def get_dhcp(self) -> Dict[str, Any]:
        """获取 DHCP 配置"""
        return self.api.api_get('/api/v2/monitor/system/dhcp') or {}


class SecurityCommands:
    """安全相关命令"""
    
    def __init__(self, api: FortiGateAPI):
        self.api = api
    
    def get_sessions(self) -> Dict[str, Any]:
        """获取会话统计"""
        return self.api.api_get('/api/v2/monitor/firewall/session') or {}
    
    def get_policy(self) -> Dict[str, Any]:
        """获取防火墙策略"""
        return self.api.api_get('/api/v2/monitor/firewall/policy') or {}
    
    def get_ips(self) -> Dict[str, Any]:
        """获取 IPS 统计"""
        return self.api.api_get('/api/v2/monitor/firewall/ips') or {}
    
    def get_antivirus(self) -> Dict[str, Any]:
        """获取防病毒统计"""
        return self.api.api_get('/api/v2/monitor/firewall/av') or {}
    
    def get_users(self) -> Dict[str, Any]:
        """获取在线用户"""
        return self.api.api_get('/api/v2/monitor/user/fsso') or {}


class VPNCommands:
    """VPN 相关命令"""
    
    def __init__(self, api: FortiGateAPI):
        self.api = api
    
    def get_ipsec(self) -> Dict[str, Any]:
        """获取 IPsec VPN 状态"""
        return self.api.api_get('/api/v2/monitor/vpn/ipsec') or {}
    
    def get_ssl(self) -> Dict[str, Any]:
        """获取 SSL VPN 状态"""
        return self.api.api_get('/api/v2/monitor/vpn/ssl') or {}
    
    def get_tunnel(self) -> Dict[str, Any]:
        """获取隧道状态"""
        return self.api.api_get('/api/v2/monitor/vpn/tunnel') or {}
