from urllib.parse import urlparse

# Function to extract place ID from the URL
def extract_place_id(url):
    # Parse the URL
    parsed_url = urlparse(url)
    # Extract path segments
    path_segments = parsed_url.path.split('/')
    # Look for the segment containing the place ID
    for index, segment in enumerate(path_segments):
        if segment.startswith('@') and index < len(path_segments) - 1:
            # Extract the next segment
            next_segment = path_segments[index + 1]
            # Split the next segment by ':'
            next_segment_parts = next_segment.split(':')
            # Check if the next segment contains the expected pattern
            if len(next_segment_parts) > 1:
                # Extract the place ID
                place_id = next_segment_parts[1].split('!')[0]
                return place_id
    return None

# Example URLs
urls = [
    'https://www.google.com/maps/place/The+Gage/@41.8813268,-87.6246925,17z/data=!3m1!4b1!4m6!3m5!1s0x880e2ca46b2bafe5:0x1d0780a2c49db10!8m2!3d41.8813268!4d-87.6246925!16s%2Fg%2F1hc4ljvmz?authuser=0&hl=en&entry=ttu',
    'https://www.google.com/maps/place/The+Purple+Pig+Restaurant/@41.890739,-87.6245691,17z/data=!3m1!4b1!4m6!3m5!1s0x880e2cac1153c397:0x601ff25021fe71c1!8m2!3d41.890739!4d-87.6245691!16s%2Fm%2F0_yvzfl?authuser=0&hl=en&entry=ttu',
    'https://www.google.com/maps/place/Ever+Restaurant/@41.8869314,-87.6604084,17z/data=!3m1!4b1!4m6!3m5!1s0x880e2d48be154aa9:0xa988dac75d0a622c!8m2!3d41.8869314!4d-87.6604084!16s%2Fg%2F11j6x_glrp?authuser=0&hl=en&entry=ttu'
]

# Extract place IDs from the URLs and print them
for url in urls:
    place_id = extract_place_id(url)
    print("Place ID:", place_id)
