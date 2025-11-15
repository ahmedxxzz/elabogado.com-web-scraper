from bs4 import BeautifulSoup

def get_lawyer_details_if_with_no_website(html_content: str) -> dict or str:
    soup = BeautifulSoup(html_content, 'html.parser')
    website_link = soup.find('a', class_='info__web')

    if website_link:
        return False
    else:
        details = {
            'lawyer_name': None,
            'telephone_number': None,
            'location_details': {
                'address': None,
                'postal_code': None,
                'city': None,
                'country': None
            }
        }

        name_tag = soup.select_one('h1.sidebar__name strong')
        if name_tag:
            details['lawyer_name'] = name_tag.get_text(strip=True)

        phone_tag = soup.find('span', class_='call-num')
        if phone_tag:
            details['telephone_number'] = phone_tag.get_text(strip=True)

        address_input = soup.find('input', {'id': 'id-map-address'})
        if address_input:
            details['location_details']['address'] = address_input.get('value')

        postal_code_input = soup.find('input', {'id': 'id-map-cp'})
        if postal_code_input:
            details['location_details']['postal_code'] = postal_code_input.get('value')

        city_input = soup.find('input', {'id': 'id-map-localityName'})
        if city_input:
            details['location_details']['city'] = city_input.get('value')
            
        country_input = soup.find('input', {'id': 'id-map-countryName'})
        if country_input:
            details['location_details']['country'] = country_input.get('value')
            
        return details


def is_page_work(html_content: str) -> bool:
    soup = BeautifulSoup(html_content, 'html.parser')
    website_link = soup.find('div', class_='error__container')
    if website_link:
        return False
    else:
        return True

