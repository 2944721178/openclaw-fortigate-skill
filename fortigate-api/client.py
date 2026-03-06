#!/usr/bin/env python3
"""
FortiGate Firewall API Client - 核心连接模块
支持会话 Cookie 和 API Token 两种认证方式
"""

import requests
import json
from typing import List, Dict, Optional, Any


class FortiGateAPI:
    """FortiGate Firewall API 客户端"""
    
    def __init__(self, host: str, username: str = 'admin', password: str = '', 
                 api_token: str = '', port: int = 443, timeout: int = 10, verify_ssl: bool = False):
        """
        初始化 API 客户端
        
        Args:
            host: FortiGate 设备 IP 地址
            username: 用户名 (默认：admin)
            password: 密码
            api_token: API Token (可选，优先使用)
            port: HTTPS 端口 (默认：443)
            timeout: 连接超时 (秒)
            verify_ssl: 验证 SSL 证书 (默认：False)
        """
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        self.api_token = api_token
        self.timeout = timeout
        self.verify_ssl = verify_ssl
        self.session = requests.Session()
        self.session.verify = verify_ssl
        self.base_url = f"https://{host}:{port}"
        self.connected = False
        self.vdom = 'root'  # 默认 VDOM
    
    def connect(self) -> bool:
        """建立连接到 FortiGate"""
        try:
            # 优先使用 API Token
            if self.api_token:
                self.session.headers.update({'Authorization': f'Bearer {self.api_token}'})
                self.connected = True
                print(f"🔑 使用 API Token 连接：{self.host}")
                return True
            
            # 使用用户名密码登录
            return self.login()
            
        except Exception as e:
            print(f"❌ 连接失败：{e}")
            return False
    
    def disconnect(self):
        """断开连接"""
        try:
            # 注销会话
            if not self.api_token:
                logout_url = f"{self.base_url}/logout"
                self.session.get(logout_url, timeout=5)
        except:
            pass
        self.connected = False
    
    def login(self) -> bool:
        """使用用户名密码登录"""
        try:
            login_url = f"{self.base_url}/logincheck"
            data = {
                'username': self.username,
                'secretkey': self.password,
                'ajax': '1'
            }
            
            headers = {
                'User-Agent': 'Mozilla/5.0',
                'Referer': f'{self.base_url}/',
                'Content-Type': 'application/x-www-form-urlencoded'
            }
            
            response = self.session.post(login_url, data=data, headers=headers, timeout=self.timeout)
            
            if response.status_code == 200:
                self.connected = True
                print(f"🔑 登录成功：{self.host}")
                return True
            else:
                print(f"❌ 登录失败，状态码：{response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ 登录错误：{e}")
            return False
    
    def api_get(self, endpoint: str, vdom: str = None) -> Optional[Dict[str, Any]]:
        """
        API GET 请求
        
        Args:
            endpoint: API 端点路径
            vdom: VDOM 名称 (可选)
        
        Returns:
            JSON 响应或 None
        """
        url = f"{self.base_url}{endpoint}"
        params = {'vdom': vdom or self.vdom} if vdom else {}
        
        try:
            response = self.session.get(url, params=params, timeout=self.timeout)
            
            if response.status_code == 200:
                try:
                    return response.json()
                except:
                    return {'text': response.text}
            elif response.status_code == 401:
                print(f"⚠️  认证失败，尝试重新登录")
                if self.login():
                    response = self.session.get(url, params=params, timeout=self.timeout)
                    return response.json() if response.status_code == 200 else None
                return None
            else:
                print(f"⚠️  端点 {endpoint} 返回状态码：{response.status_code}")
                return None
                
        except Exception as e:
            print(f"❌ 请求 {endpoint} 错误：{e}")
            return None
    
    def api_post(self, endpoint: str, data: Dict = None, vdom: str = None) -> Optional[Dict[str, Any]]:
        """API POST 请求"""
        url = f"{self.base_url}{endpoint}"
        params = {'vdom': vdom or self.vdom} if vdom else {}
        
        try:
            response = self.session.post(url, json=data, params=params, timeout=self.timeout)
            return response.json() if response.status_code in [200, 201] else None
        except Exception as e:
            print(f"❌ POST {endpoint} 错误：{e}")
            return None
    
    def run_command(self, command: str) -> List[Dict[str, Any]]:
        """
        执行 CLI 命令（通过 API）
        
        Args:
            command: CLI 命令
        
        Returns:
            命令输出
        """
        endpoint = '/api/v2/monitor/system/action'
        data = {'commands': command}
        
        result = self.api_post(endpoint, data)
        if result and 'results' in result:
            return result['results']
        return []
    
    def __enter__(self):
        """上下文管理器入口"""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器出口"""
        self.disconnect()
