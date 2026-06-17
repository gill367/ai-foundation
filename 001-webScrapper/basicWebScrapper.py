import requests
from bs4 import BeautifulSoup
import pandas as pd
import time

url = "https://en.wikipedia.org/wiki/List_of_countries_and_dependencies_by_population"
headers = {
    "User-Agent": "Mozilla/5.0 (compatible; basicWebScrapper/1.0; +https://example.com)"
}

try:
    print("Fetching the webpage...")
    response = requests.get(url, headers=headers)
    time.sleep(1)  # Sleep for a short time to be polite to the server
except requests.exceptions.RequestException as e:
    print(f"An error occurred while fetching the webpage: {e}")
    raise SystemExit(1)

#check if the request was successful
if response.status_code == 200:
    print("Successfully fetched the webpage.")
else:
    print(f"Failed to fetch the webpage. Status code: {response.status_code}")
    raise SystemExit(1)

soup = BeautifulSoup(response.content, 'html.parser')
print("Parsed the webpage content.")
print("title of the webpage:", soup.title.string)
table = soup.select_one('table.wikitable.sortable')
if table is None:
    raise SystemExit("Could not find a 'wikitable sortable' table on the page.")

rows = table.find_all('tr')
data = []
for row in rows[1:]:  # Skip the header row
    cols = row.find_all('td')
    if len(cols) > 1:  # Ensure there are enough columns
        country = cols[0].text.strip()
        population = cols[1].text.strip()
        data.append({'Country': country, 'Population': population})

df = pd.DataFrame(data)
print(df.head())
df.to_csv('countries_population.csv', index=False)
print("Data has been saved to 'countries_population.csv'.")

#  to run this script, make sure you have the required libraries installed:
# pip install requests beautifulsoup4 pandas    
# then you can run the script using Python:
# python basicWebScrapper.py