import calendar
from datetime import datetime
import requests 
import csv
from bs4 import BeautifulSoup
# f = open("dates.txt", "r")
# start_date = f.readline().strip('\n').strip()
# end_date =  f.readline().strip('\n').strip()
# f.close()
# start_date_obj = datetime.strptime(start_date, "%d-%m-%Y")
# start_day_of_week = start_date_obj.weekday()
# start_day_name = start_date_obj.strftime("%A")
# day,month,year = start_date.split("-")
# month_name = calendar.month_name[int(month)]
# print("Date:", day)
# print("Month:", month_name)
# print("Year:", year)
# print("Day:", start_day_name)

# f = open("cities.txt", "r")
# cities = [line.strip() for line in f.readlines()]
# f.close()
# print(cities)

# f = open("dates.txt", "r")
# start_date = f.readline().strip('\n').strip()
# end_date =  f.readline().strip('\n').strip()
# f.close()
# start_date_obj = datetime.strptime(start_date, "%d-%m-%Y")
# start_day,start_month,start_year = start_date.split("-")
# start_month_name = calendar.month_name[int(start_month)]
# print("start Date:", start_day)
# print("start Month:", start_month_name)
# print("start Year:", start_year)
# end_date_obj = datetime.strptime(end_date, "%d-%m-%Y")
# end_day,end_month,end_year = end_date.split("-")
# end_month_name = calendar.month_name[int(end_month)]
# print("end Date:", end_day)
# print("end Month:",end_month_name)
# print("end Year:", end_year)

url = 'https://www.booking.com/searchresults.html?label=gen173nr-1FCAEoggI46AdIM1gEaLUBiAEBmAExuAEXyAEM2AEB6AEB-AECiAIBqAIDuAKok92vBsACAdICJGJmNDgyMDg5LTU0ZDctNDA1My05M2I4LTc3ZGMxZGRhMzhlNdgCBeACAQ&aid=304142&ss=Tokyo%2C+Tokyo-to%2C+Japan&efdco=1&lang=en-us&dest_id=-246227&dest_type=city&ac_position=0&ac_click_type=b&ac_langcode=en&ac_suggestion_list_length=5&search_selected=true&search_pageview_id=e26e8b9417ec00e3&ac_meta=GhBlMjZlOGI5NDE3ZWMwMGUzIAAoATICZW46A3Rva0AASgBQAA%3D%3D&checkin=2024-03-20&checkout=2024-03-25&group_adults=2&no_rooms=1&group_children=0&nflt=review_score%3D70&order=price'

response = requests.get(url)
print(response.text)
soup = BeautifulSoup(response.content,"html.parser")
card_css = '[data-testid="property-card"]'
cards = soup.select(card_css)
name_css = '[data-testid="title"]'
for card in cards:
    name = card.select_one(name_css).get_text()
    # print('here')
    print(name)