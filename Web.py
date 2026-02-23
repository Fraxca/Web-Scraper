import requests
from bs4 import BeautifulSoup

def scrape_website(url):
    try:
        response = requests.get(url)
        response.raise_for_status()  # Verifica se deu bom (status = 200)
        #Analia o html
        soup = BeautifulSoup(response.text, 'html.parser')
        return soup.prettify()  # Return the formatted HTML content

    except requests.exceptions.RequestException as e:
        print(f"An error occurred: {e}")
        return None
if __name__ == "__main__":
    url = input("Enter the URL to scrape: ")
    soup = scrape_website(url)
    if soup:
        print(soup)