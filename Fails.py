import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

def analyze_security(url):
    try:
        response = requests.get(url)
        soup = BeautifulSoup(response.text, 'html.parser')

        print(f"/n--- Relatorio de Segurana para {url} ---/n")

        #verificar cabealhos de segurança
        security_headers = ["Content-Security-Policy", "X-Frame-Options", "X-Content-Type-Options", "Strict-Transport-Security"]
        for header in security_headers:
            if header not in response.headers:
                print(f"falha detectada: {header} ausente")

        #buscar por formulários
        forms = soup.find_all('form')
        print(f"[!] Formulários encontrados: {len(forms)}")
        for i, form in enumerate(forms):
            action = form.get('action')
            method = form.get('method', 'get').lower()
            print(f"Formulário {i+1}: action={action}, method={method}")
            if method == "get":
                print (f"  [!] Falha detectada: Formulário usando método GET")
                
        #buscar por arquivos sensiveis
        robots_url = urljoin(url, "/robots.txt")
        if requests.get(robots_url).status_code == 200:
            print(f"  [!] Falha detectada em: {robots_url} encontrado")
        
    except requests.exceptions.RequestException as e:
        print(f"erro na analise de segurança: {e}")

if __name__ == "__main__":
    target = input("Digite a URL para análise: ")
    analyze_security(target)
                