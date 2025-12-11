# File paths
total_urls_file = 'D:\\University\\Python Programs\\Selenium\\LOWES_TOTAL_URLS.txt'  # Update with the path to total_urls.txt
scraped_urls_file = 'D:\\University\\Python Programs\\Selenium\\LOWES_SCRAPED_URLS.txt'  # Update with the path to scraped_urls.txt

# Read URLs from total_urls.txt
with open(total_urls_file, 'r') as file:
    total_urls = set(file.read().splitlines())  # Store as a set for faster lookups

# Read URLs from scraped_urls.txt
with open(scraped_urls_file, 'r') as file:
    scraped_urls = set(file.read().splitlines())  # Store as a set for faster lookups

# Remove URLs in scraped_urls from total_urls
remaining_urls = total_urls - scraped_urls

# Write the filtered URLs back to total_urls.txt (or another file if you want to keep the original)
with open(total_urls_file, 'w') as file:
    file.write('\n'.join(remaining_urls))

print("URLs have been filtered successfully!")
