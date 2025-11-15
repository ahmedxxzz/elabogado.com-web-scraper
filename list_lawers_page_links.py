from bs4 import BeautifulSoup

def extract_lawyer_links(html_content: str) -> list:
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # A list to store the found links
    lawyer_links = []

    link_tags = soup.select('a.results__header__main__name__a')
    
    for link in link_tags:
        href = link.get('href')
        if href:
            lawyer_links.append(href)
            
    return lawyer_links


