import requests

def search_place(name, address, api_key):
    endpoint = 'https://maps.googleapis.com/maps/api/place/findplacefromtext/json'
    params = {
        'input': f'{name} {address}',
        'inputtype': 'textquery',
        'fields': 'place_id',
        'key': api_key
    }
    response = requests.get(endpoint, params=params)
    data = response.json()
    return data

def get_place_details(place_id, api_key):
    endpoint = 'https://maps.googleapis.com/maps/api/place/details/json'
    params = {
        'place_id': place_id,
        'fields': 'name,formatted_address,formatted_phone_number,website,rating,reviews,opening_hours',
        'key': api_key
    }
    response = requests.get(endpoint, params=params)
    data = response.json()
    return data

# Example usage
name = 'The Gage'
address = '24 S Michigan Ave, Chicago, IL 60603, United States'
api_key = 'AIzaSyB04UMOaBiXAyfBFoNwA7UXtRX5syT0EnU'

# Perform the place search
search_results = search_place(name, address, api_key)

# Extract the Place ID
if 'candidates' in search_results and search_results['candidates']:
    place_id = search_results['candidates'][0]['place_id']
    # Fetch detailed information about the place using the Place ID
    place_details = get_place_details(place_id, api_key)
    print(place_details)
else:
    print("Place not found.")
