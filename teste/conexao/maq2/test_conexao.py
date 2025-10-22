# -*- coding: utf-8 -*-
"""
Script simples para testar a conexão HTTP com o servidor proxy,
retornando um código de saída (Exit Code) para o script .bat.
- 0: Sucesso
- 1: Falha
"""
import json
import os
import sys
from datetime import datetime

# Tenta usar requests primeiro (mais robusto para bypass de proxy)
try:
    import requests
    USE_REQUESTS = True
except ImportError:
    import urllib.request
    import urllib.error
    USE_REQUESTS = False

# Aumenta o timeout para 30s para redes com proxy corporativo lento
REQUEST_TIMEOUT = 30 

# Desabilita proxy corporativo para redes locais (192.168.x.x)
# CRÍTICO: Em redes com Forefront TMG, o proxy bloqueia conexões internas
os.environ['NO_PROXY'] = '192.168.0.0/16,127.0.0.1,localhost'

def testar_conexao_servidor():
    """
    Tenta conectar ao servidor e retorna o código de saída.
    """
    # --- 1. Carregar Configurações ---
    try:
        # Carrega config_cliente.json da mesma pasta (maq2)
        config_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'config_cliente.json') 
        
        with open(config_path, 'r', encoding='utf-8') as f:
            CONFIG_CLIENT = json.load(f)
            
    except FileNotFoundError:
        # Mensagem de erro que aparece no terminal
        print("-> ERRO FATAL: Arquivo 'config_cliente.json' não encontrado.")
        print(f"Caminho procurado: {config_path}")
        return 1
    except json.JSONDecodeError:
        print("-> ERRO FATAL: Falha ao ler 'config_cliente.json'. Verifique a formatação JSON.")
        return 1

    SERVER_HOST = CONFIG_CLIENT.get('server_host', '127.0.0.1')
    SERVER_PORT = CONFIG_CLIENT.get('server_port', 8080)
    
    BASE_URL = f"http://{SERVER_HOST}:{SERVER_PORT}"
    PING_URL = f"{BASE_URL}/ping"

    print("=" * 60)
    print(f" Testando conexao com: {BASE_URL}")
    print("=" * 60)
    
    # --- 2. Conectar ---
    try:
        if USE_REQUESTS:
            # Método 1: Requests com trust_env=False (mais agressivo)
            session = requests.Session()
            session.trust_env = False  # Ignora TODAS as variáveis de proxy
            session.proxies = {'http': None, 'https': None, 'no': '*'}
            
            response = session.get(PING_URL, timeout=REQUEST_TIMEOUT)
            data = response.json()
        else:
            # Método 2: urllib sem ProxyHandler (fallback)
            proxy_handler = urllib.request.ProxyHandler({})
            opener = urllib.request.build_opener(proxy_handler)
            
            req = urllib.request.Request(PING_URL)
            response = opener.open(req, timeout=REQUEST_TIMEOUT)
            
            response_data = response.read().decode('utf-8')
            data = json.loads(response_data)
        
        # Analisa a resposta
        if data.get('status') == 'online':
            print("\n[SUCESSO] CONEXAO BEM-SUCEDIDA! Servidor Online.")
            print(f"   Servidor respondeu em: {data.get('timestamp')}")
            return 0 # SUCESSO!
        else:
            print(f"\n[AVISO] Servidor respondeu, mas com status inesperado.")
            return 1

    except Exception as e:
        error_msg = str(e).lower()
        if 'timed out' in error_msg or 'timeout' in error_msg:
            print("\n[FALHA] TEMPO ESGOTADO (TIMEOUT):")
            print("   O servidor está muito lento ou o tráfego de rede está sendo bloqueado.")
        else:
            print("\n[FALHA] FALHA NA CONEXÃO:")
            print(f"   Não foi possível alcançar {BASE_URL}. Erro: {e}")
            print("   Verifique o IP e o Firewall da Máquina 1.")
        return 1

if __name__ == '__main__':
    # Define o código de saída do script
    sys.exit(testar_conexao_servidor())