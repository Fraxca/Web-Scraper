import time
import json
from zapv2 import ZAPv2

# Configurações
target_url = input("Digite a URL: ").strip()
zap_key = 'digite seu zap key aqui'  # Substitua pelo seu token do ZAP
zap_proxy = {'http': 'http://127.0.0.1:8080', 'https': 'http://127.0.0.1:8080'}
zap = ZAPv2(apikey=zap_key, proxies=zap_proxy)

def scan_with_zap(url):
    # Limpeza rigorosa da URL
    base_url = url.split('?')[0].split('#')[0].rstrip('/')
    
    print("[*] Iniciando nova sessão...")
    zap.core.new_session(name="JuiceShopScan", overwrite=True)
    
    # 1. Configurar Contexto de forma abrangente
    context_name = "TargetContext"
    context_id = zap.context.new_context(context_name)
    # A regex abaixo inclui o domínio e qualquer sub-recurso
    zap.context.include_in_context(context_name, f"{base_url}.*")
    
    print(f"[*] Acessando: {base_url}")
    zap.core.access_url(base_url)
    time.sleep(5)

    # 2. Spider Tradicional (com Verificação)
    print("[*] Iniciando Spider Tradicional...")
    spider_id = zap.spider.scan(url=base_url, contextname=context_name)
    
    if str(spider_id).isdigit():
        while int(zap.spider.status(spider_id)) < 100:
            time.sleep(2)
        print("[+] Spider concluído.")
    else:
        print(f"[!] Spider falhou: {spider_id}")

    # 3. AJAX Spider (Essencial para SPAs como Juice Shop)
    print("[*] Iniciando AJAX Spider...")
    zap.ajaxSpider.scan(url=base_url, contextname=context_name)
    
    # O AJAX Spider demora a mudar o status par a 'running', aguardamos um pouco
    time.sleep(10)
    while zap.ajaxSpider.status == 'running':
        time.sleep(5)
    print("[+] AJAX Spider finalizado.")

    # 4. Active Scan (Protegido contra erros de ID)
    print("[*] Iniciando Active Scan...")
    ascan_id = zap.ascan.scan(url=base_url, contextid=context_id, recurse=True)
    
    if str(ascan_id).isdigit():
        while int(zap.ascan.status(ascan_id)) < 100:
            print(f"Progresso: {zap.ascan.status(ascan_id)}%")
            time.sleep(10)
    else:
        print(f"[!] Active Scan não iniciado: {ascan_id}")

    # 5. Coleta de Alertas com Tratamento de Erro
    print("[*] Coletando alertas...")
    alerts = zap.core.alerts(baseurl=base_url)
    
    # Verificamos se 'alerts' é de fato uma lista antes de iterar
    if isinstance(alerts, list):
        high_med_alerts = [a for a in alerts if isinstance(a, dict) and a.get('risk') in ['High', 'Medium']]
        print(f"\n[!] Vulnerabilidades encontradas: {len(high_med_alerts)}")
        
        with open('zap_scan_results.json', 'w', encoding='utf-8') as f:
            json.dump(alerts, f, indent=4, ensure_ascii=False)
        print("[+] Relatório salvo.")
    else:
        print(f"[!] Erro ao recuperar alertas. Resposta da API: {alerts}")

if __name__ == "__main__":
    scan_with_zap(target_url)