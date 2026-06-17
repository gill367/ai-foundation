import requests
from bs4 import BeautifulSoup
import os
import time

url = "https://www.bchydro.com/toolbar/about/accountability_reports/financial_reports/quarterly_report.html"
response = requests.get(url)


if response.status_code == 200:
    soup = BeautifulSoup(response.content, 'html.parser')

else: 
    print(f"Failed to fetch the webpage. Status code: {response.status_code}")
    raise SystemExit(1)

# Find all links to PDF files
document_links = soup.find_all('a', href=lambda href: href and href.endswith('.pdf'))

print(f"Found {len(document_links)} PDF documents.")
print("Downloading documents...")
base_url = "https://www.bchydro.com"
for link in document_links:
    document_url = link['href']
    if not document_url.startswith("http"):
        document_url = base_url + document_url
    document_name = os.path.basename(document_url)
    
    try:
        doc_response = requests.get(document_url)
        time.sleep(2)  # Sleep for a short time to be polite to the server
        if doc_response.status_code == 200:
            with open(document_name, 'wb') as f:
                f.write(doc_response.content)
            print(f"Downloaded: {document_name}")
        else:
            print(f"Failed to download {document_name}. Status code: {doc_response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"An error occurred while downloading {document_name}: {e}")  

#  to run this script, make sure you have the required libraries installed:
# pip install requests beautifulsoup4    
# then you can run the script using Python:
# python documentScrapper.py