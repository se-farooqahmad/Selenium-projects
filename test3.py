import googlemaps

# Initialize the Google Maps client with your API key
gmaps = googlemaps.Client(key='AIzaSyB04UMOaBiXAyfBFoNwA7UXtRX5syT0EnU')

# Function to perform a text search based on location and keyword
def text_search(location, keyword):
    # Perform a text search using the provided location and keyword
    results = gmaps.places(query=keyword, location=location, radius=1000)
    return results['results']

# Example URL
url = 'https://www.google.com/maps/place/The+Gage/@41.8813268,-87.6246925,17z/data=!3m1!4b1!4m6!3m5!1s0x880e2ca46b2bafe5:0x1d0780a2c49db10!8m2!3d41.8813268!4d-87.6246925!16s%2Fg%2F1hc4ljvmz?authuser=0&hl=en&entry=ttu'

# Extract location information from the URL (latitude and longitude)
latitude, longitude = url.split('@')[1].split(',')[0:2]
location = (float(latitude), float(longitude))

# Perform a text search based on the location and keyword
keyword = "The Gage"  # You can adjust this based on the name of the place in the URL
results = text_search(location, keyword)

# Process the results to identify the specific place you're interested in
if results:
    # Assuming the first result is the desired place
    place_details = results[0]
    name = place_details['name']
    address = place_details['formatted_address']
    phone = place_details.get('formatted_phone_number', 'N/A')
    website = place_details.get('website', 'N/A')
    rating = place_details.get('rating', 'N/A')
    reviews = place_details.get('reviews', [])
    opening_hours = place_details.get('opening_hours', {}).get('weekday_text', 'N/A')

    # Print the details of the place
    print("Name:", name)
    print("Address:", address)
    print("Phone:", phone)
    print("Website:", website)
    print("Rating:", rating)
    print("Reviews:", len(reviews))
    print("Opening Hours:", opening_hours)
else:
    print("No results found.")
