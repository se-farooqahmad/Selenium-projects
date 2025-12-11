import requests
import json
import re
import os
import pandas as pd
from datetime import datetime
from scrapy import Spider, Request

class LowesSpider(Spider):
    name = "lowes_crawl"
    allowed_domains = ['lowes.com']
    # start_urls = ['https://www.lowes.com/c/Hardware']


    # fieldnames = [
    #     'Product Name',
    #     'Product ID/SKU/Item#',
    #     'Brand',
    #     'Category',
    #     'Product Link',
    #     'Image',
    #     'Description',
    #     'Specifications'
    # ]

    # custom_settings = {
    #     'COOKIES_ENABLED': False,
    #     'FEEDS': {
    #         './output/%(output_filename)s.csv': {
    #             'format': 'csv',
    #             'encoding': 'utf8',
    #             'fields': fieldnames,
    #             'gzip_compresslevel': 5,
    #             'overwrite': True,
    #         },
    #     },
    # }

    # def __init__(self, *args, **kwargs):
    #     filename = os.path.basename(__file__).split('.')[0]
    #     todays_date = datetime.now().strftime('%d%m%Y')
    #     self.output_filename = f'{filename}-{todays_date}-fullsheet'.upper()
    start_urls = ['https://www.lowes.com/c/Hardware']
    headers = {
        'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
        'accept-language': 'en-US,en;q=0.9',
        # 'cookie': 'prodNumber=108; dbidv2=3b4df3c3-cfdf-40c9-a016-775f02facec6; al_sess=FuA4EWsuT07UWryyq/3foABvmbzgGSflyHJmaFWTcg1rCUZOkQJ9t/PkEW/B6nOT; region=central; PIM-SESSION-ID=E0nSQY10pvx6ZQbP; IR_gbd=lowes.com; AMCVS_5E00123F5245B2780A490D45%40AdobeOrg=1; g_amcv_refreshed=1; AMCV_5E00123F5245B2780A490D45%40AdobeOrg=-1303530583%7CMCIDTS%7C20809%7CMCMID%7C53144005097867858563782743285568158475%7CMCAAMLH-1735417892%7C3%7CMCAAMB-1735417892%7CRKhpRz8krg2tLO6pguXWp5olkAcUniQYPHaMWWgdJ3xzPWQmdj0y%7CMCOPTOUT-1734820292s%7CNONE%7CvVersion%7C3.3.0; _gcl_au=1.1.1389468650.1734813097; _fbp=fb.1.1734813098889.960219517410629583; _pin_unauth=dWlkPU1EVTFObUV5TWprdFlXTm1aUzAwT0RVMkxXSTRPVEV0TkRjNVpEVm1NbVZqT0dNMg; _li_dcdm_c=.lowes.com; _lc2_fpi=03a9f48f544d--01jfnepbk4k008z3h93bb579ma; _tt_enable_cookie=1; _ttp=C7qj7inTVwLQBUUJYnuxIkTi6x9.tt.1; kampyle_userid=9324-c067-c834-a255-25b0-8860-30c0-7302; ndp_session_id=09cff45d-f7bb-46fa-be80-75cc5e2a3810; ph_aid=f01586a4-a8bd-411f-d546-48b29682cb4c-80fc1b46919f5-4f9e492447e3d-c6065b6666d7e; EPID=3b4df3c3-cfdf-40c9-a016-775f02facec6; salsify_session_id=d5dcb5a7-9e41-428e-9ac0-6efe1d15e7ff; bm_lso=272246707E8E53D1C0A90FF7E86E6207671B6E8BD4B0E050FDDA6EFA2C2DA4D9~YAAQpcgsF/BYceCTAQAA/zIS6wJ/AMpXbPFQLoDr2HO8SQT77EUI5+zxS9DQGg7KdAHL+tN1sOrpz85m0v6ijc5IF2ZkgJ184pRLTM1wVaY5HIgDqb+SjRn6c7UNkJUDVnywQYBljWfhLpMU2NDYvQ98Wx0lsvn8AraTVdL2/UdCLynvVVgjCywQhD/rF51aU38Tia5ynLq82wGycc8fHdz+0BIwH655tVp9LSjrDDMcBShQ6LGm/qaBdShle2fQALZcyh7SJw0GjKM007VX2HygmHjo5TgxSelNM1ls9nGyr7ygNThI49oYzzTWofdztm6G1MUjUNm18xr+1KY6TetaESo5PrIu0boCeUKq9lFEqvUzEjCx2mhs5V0dyBPfXpWYyRaToDOnAOn1w1VW57NeTORVPnhyWWNZu7+lwVXhAKHOf68053ZfGBD29+K1y8NA41LvMb4l7DkQpw==^1734815670064; BVBRANDID=0c40df87-6aa7-48ca-831c-689fb1a5774d; bm_so=7B662440063D36EF73A5998171A5476551CADCCF41A8C8D76C90BE5FDFE300E6~YAAQpcgsF+t4ceCTAQAAC6IT6wISPdeLVP/8PflsVuIbZu53z8HvJ1jlJrTQQalr3a+alXh9wpJYW+KAI7pFh8KRxCsHpl0M/rFjSbbx8oCBdIiPokDqPH/4CNb5bAVb4iAMQpMdbwnv65/GS4BGbkee1bHzIlor1GoO5HC3cl5TDsiBWDTPpjLyBsHaM2gljB6NKzTEI5iDXxmvIA9sqW9DEo1Sx5M5RHYZH483FpQOChqV2J587oUMR0CMn2EqC0t9jkJQCsUDVuobFk6HJ2haTlH/M1AZGbfLgW72NDtfs6itO/Pnrea1lgNfhAZG4TYUBXBoAGKcLD9wRBUxNA34rrvsWnKcZPce7zQSGo91ENvZ5InTpWo8YLFk1CjWkXu92B8OpGWrBmpibqJUPgSVisLJUsnHYTJy6ZTB3MBF9RJsB/fbJO8bOjzXc8DU/fB8LLOf/I9Z2y3p3g==; AKA_A2=A; TAsessionID=0c8bec0b-0417-48a1-b821-f3a0c7a61189|NEW; _lgsid=1734826453014; __gads=ID=5baeb6ce65762ae7:T=1734813117:RT=1734826501:S=ALNI_MZxkFYEQd6Uj6PgzRj-k4OBPU_l0A; __gpi=UID=00000fbe12f1c347:T=1734813117:RT=1734826501:S=ALNI_MbMKjTEMuUepLCo96KrnjhBu_hZjA; __eoi=ID=103b190d8e4ec25b:T=1734813117:RT=1734826501:S=AA-AfjbutE-jkahxvQW-wUs1KjPC; _fs_dwell_passed=9bb3e49c-93db-453e-a4f6-ea0b0465c6f7; notice_behavior=implied,eu; akavpau_cart=1734827086~id=1b788537bb434cc5376289cc30aaf4c9; ak_bmsc=E0E0B5C7507520D0DAD5A5CDF543AD12~000000000000000000000000000000~YAAQS1k6F/TuzOWTAQAAJAG86xq8g5qpyuKZKnsugjXL/gWSZznDAf2kDDn99mNT+rS8REyDqHyL/LwaNYiqF/GZR7Ett3oT1keAaggFp413P59K4jTnn6Bvi56SItzrhczvwOfVmi+SeOr9EE88meef462X+M92zfp/rzliTGOKHCnTPyaFBAUez1HpCSEYyuiWB6OzWmqe1ZhU3Ev7ls19fab0gqNDnSJJQGwXCRgLHHc0RUxwPmNnOgdHFDhZUqdqbN1eIWFJwwOllVW/P95bUzYOy8NuwgQ6z/Ze0omdFh75N4KOBFPmMVB179ZhjNFOeL3paCoBUF6QdP648hC8j+Ass1W77xteVfKUhCcZlEoxAet13IhZr/UrK5+2Z8wHy9zN0UQZv+LjgIAv8pcNlsq2jgwRY01L/3ylugCupRxQnm+LOLCzJmrYCRvCPjIy2KwL9gi1yPFBwQ==; IR_12374=1734826786714%7C0%7C1734826786714%7C%7C; p13n=%7B%22zipCode%22%3Anull%2C%22storeId%22%3Anull%2C%22state%22%3Anull%2C%22audienceList%22%3A%5B%5D%7D; _rdt_uuid=1734813094245.561e7dc2-b6cc-4f83-b6d2-d26c67fce5a2; fs_lua=1.1734826787239; fs_uid=#Q8RZE#6fa543eb-59e0-40b7-94ba-90d1e52e41b9:9bb3e49c-93db-453e-a4f6-ea0b0465c6f7:1734826454554::6#1b4ad705#/1766349139; g_previous=%7B%22gpvPageLoadTime%22%3A%220.00%22%2C%22gpvPageScroll%22%3A%2218%7C25%7C6%7C5159%22%2C%22gpvSitesections%22%3A%22hardware%22%2C%22gpvSiteId%22%3A%22desktop%22%2C%22gpvPageType%22%3A%22super-category%22%7D; kampyleUserSession=1734826799061; kampyleUserSessionsCount=6; kampyleSessionPageCounter=1; kampyleUserPercentile=30.749893210811408; _uetsid=97ee8fb0bfda11efa27d3be4cf2add46; _uetvid=97eead50bfda11efad57f7f90057af6c; akaalb_prod_single=1734913240~op=PROD_GCP_EAST_DFLT:PROD_DEFAULT_EAST|~rv=18~m=PROD_DEFAULT_EAST:0|~os=352fb8a62db4e37e16b221fb4cefd635~id=8e14d8021a52612d224f5f22f3af5050; RT="z=1&dm=lowes.com&si=09a065dc-bc55-483d-9fe0-4a24d5dbc53e&ss=m4yuvhle&sl=5&tt=v4a&bcn=%2F%2F173bf10b.akstat.io%2F&ld=7ejn&nu=3lod67p8&cl=9zgl"; akavpau_default=1734827228~id=6697e51e8b4e2cd3f6749c5e56d4ba0d; akaalb_prod_dual=1734913329~op=PROD_GCP_EAST_CTRL_DFLT:PROD_DEFAULT_CTRL|~rv=71~m=PROD_DEFAULT_CTRL:0|~os=352fb8a62db4e37e16b221fb4cefd635~id=ea73b2ee6efd19fea7a37bf37e7d23aa; bm_ss=ab8e18ef4e; _abck=196EF9C363C40AB554AE810B580F3816~0~YAAQS1k6F3QqzeWTAQAAxCy+6w1gt60s488i6H93hZ38CDNKb4MCj2pi6xclc6x75mXG2EfKGttwzYnLCbuA6y66jnrYJGyC54VwyTmiQ+tZL9+m9q184nvkkWfmDueiV27cXX8dF6Qrcz4aRtiXgwrfbdX89Jf3aRjQ2d8qVgVh9Ru46iqzGqa+S6y3/2tHKk5Yj4xds9V2I84h0GIxD/1qgliTckxrHcWYEhSW6lMyQbaVS2wYQr9aWJY+nsNgCijy4biDDkC4AufzmV0NdvEKQ6CKvM0c70pAEw2xgPSeZ+q0RfKwPuCnDMwr6mnvanjv/VA9vnMBqawCVFB/i5qeP3StiNZxGT5E70qp6h5YkLq4Wp1q/s0phLROZcGQ1BiG5RwKpXTE9DwJw1G9wARvxtknuDgWFOdErL80z0RTdkP7SM2yk/pupxlUR9rAWbQEZLEvwvcCY2R1YjwCaHszPmJXd33/RWOnBhrXzYe9B9rk5GjXIXfWWLRxvDNK5gxqSs8hMqFT7TNkKAX0y65wkIF9cInoLipss7ogp6NX5HdJVkt5Lyt5PKpKBngA31dajZV5wmgEfwulC035DqQO5o0Jb+gy6e6XYDkoSInXui+TXO9t0orGsvhtTcpUJICV5pPXB3bckO89cJTjW/uDebcwMOYAOl5GF0ECijXE90qSA+fc5FABexf6GdmumP87oITszBMeFw==~-1~-1~-1; bm_s=YAAQS1k6F3UqzeWTAQAAxCy+6wI9KX9QTUnSpyKi6ty7nEhCqeQaNlrJ9iIIbDa/m5zuMN1Oh0lP9u9RR/oaLhgYAU26Uy9jgsU4DUDOwrMtiBaKES5To4wX32j6AF5UDtHAE165/nSIHyg7Z2SUvD6an5MYNdurWkRwmTLiMs+F2fcRqAmW6z2DX8PzO65uKDDgbEWC5Xi9+WfJwyKvLDhUGyAF8p06w40UxeiOoWECrWUVkCttlPTBJkCc2cOBW9J8k2zIgUYm9UkPa7xkuP4lTsAeag8ZVKoVXxl8nSayrDXdQ1tpvBGxIMUmYwAr5BDYZIfhZu6ygHTQwQh0Dmy+d2DV; bm_sv=E749717D6EEDC7F072DE09429DB9F349~YAAQS1k6F3YqzeWTAQAAxCy+6xpN4fJSvYCAh13rDjIePnuIZIJUFdRzDTPrYXdHEFEV4tcjTrTpxio75wSQDkxqiX/EXEw6NZjwAhWAmbTbOnYwm8g7w83ySG4Zj0tGiaE7xW+JENCLPSoAJ/H+ODlbDP5PT5pVwqqycQL5df5Dc+QA8VxxzfAYfWDqtgPXhoZTHS0bdJEYkeBOb3+ZYIi95SdkQILYu+NIzYVRXbB+7YrYshrsPuju95dFiVN5~1; bm_sz=C9DA9E0DBB1D09963AB40077C8F153AB~YAAQS1k6F3cqzeWTAQAAxCy+6xpbjyhzbaK1/V4YJGCPhsl1oHxy5dWGfjWrI56XeeS9VnhDh26MgXlLoH8tvfFIojV+fbMbA00woFaUyll+e70jVe4g2VBOr7b2BwSXlULpSMGzIuPxQvzWK3StD/nFd5Pmh7UXJqXJnpi5yikhPop+edmNoriZLN2JcaEsfmZcvk3D3/Oe3TtQ4ix5YEjTgUg3ht2lKIUDE6tnVu9UEQJWvIeez48tU9rY9/1MQYuaE/QY+yVyx1axN1Y5YZa13W7P054TyOqjgcH2HjJls8BYY3Jh0H03/YIZw+ZWb8kd4L1ZFROcwxijy+hXCduIeX3L0dTyXOa3E3l2MnaR+H/84fk472gUklqfLGHGBMKrTil6WEfiOt7cMvOQ4gS94x1n9LDn8JLbNdfCn9pFV/VOW7gIQbSayxZARUmnTvNWZdgXLnqp7lX2N+5dWA6hraLO5C5+e61uOSkqa57BXYoRXiwzrbx+Tj9fPYsM6Ip94lPWP5seVA==~3355446~3682881; EPID=effcc303-6d79-4829-97e8-ef245297e5b1; _abck=2F26EC316FB47E269A10A0B74433808E~-1~YAAQmcgsFye52uSTAQAADV8B6w3Y5p6CLpnqTFoNfZoCPhLvXR27wgKd658mML7sBj/Ej2xsznLrT6x3Vhq6QoM0C5VWkmMGXalq6MRi7jlag2IBwH/JVzyCyCpcLfB5V2eIbmEPT5L7VJKkugFlQSIU3x8o01CV84s3u8wZnbEAK1RQbF125ZrQqkob7hG/GcLr5xt8LlpIaGrs5RMnnYnD01w/FpJyumnkjS266pnhAEl1cvJqB+DWFPadNYDpUpJ7SFtQW6InIeDriWKWBOc7RMJPvZwcaN/Pyavj1mImYTgqW/0vPgKzhU/k9Ft5QHGJiSVay6/eXoofju0MSi2QBpLGPWFVJbIs9i+rk8tQmcgCoRNadLieZLyF1PcyOFH7o+Zg6Drq9t8hKeju2xOZpAyBR8qRtw==~-1~-1~-1; bm_sz=EDF9DEB728E5046B1298D5104AB36E68~YAAQmcgsFyi52uSTAQAADV8B6xoDm8muhY0IFo6XKAk1Uci1E5RGjcqRVl9pzVIBQUZGjTB2Rv7sZNqEsFdovDL8nOgZiDQOu6zhl6mN3HawNSsLMIGY1m3hDQEjpJbTvyy4yzOuAOJugrECnm8Sz4CluY7bqse3ANA+hla687wssWugNhXA9mrjdhnLTiHAkKIm8g721C2iIpUWYOH48O0IpZvM1eRqlQ4gwwHFggIbHoVPwcBR3xGCetivh/jGuvafoE7YaeVPoTmT75nxmFZl6uKxqHRFJ4BCHasP7yCOakruqyupSC1P0NTRD44cHLT2vg8LKCSbRXeg0DQvBuwIODK3ycOc+aBh~3159874~3354672; dbidv2=effcc303-6d79-4829-97e8-ef245297e5b1; akaalb_prod_dual=1734900955~op=PROD_GCP_EAST_CTRL_DFLT:PROD_DEFAULT_CTRL|~rv=45~m=PROD_DEFAULT_CTRL:0|~os=352fb8a62db4e37e16b221fb4cefd635~id=a6192138d8704c42731366204b7f70e2; region=central',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
    }
    def start_requests(self):

        for url in self.start_urls:
            yield Request(url, headers=self.headers, callback=self.parse)


    def parse(self, response):
        # Extract subcategory links
        script_data = response.css('script:contains("__PRELOADED_STATE__")::text').get()
        script_match = re.search(r'({.*})', script_data)
        json_data = json.loads(script_match.group(1))

        partial_links = []

        for link in json_data['taxonomy']['subcategories']:
            partial_links.append(link['ctaUrl'])

        links_data = json_data['catPageContentData']['contents'][0]['instance']['items']

        for link in links_data[1]['props']['data']:
            partial_links.append(link['ctaUrl'])

        for link in links_data[3]['props']['data']:
            partial_links.append(link['ctaUrl'])

        for link in links_data[4]['props']['data']:
            partial_links.append(link['ctaUrl'])

        for link in links_data[5]['props']['data']:
            partial_links.append(link['ctaUrl'])


        category_links = [link for link in partial_links if link.startswith('/c/')]
        product_links = [link for link in partial_links if link.startswith('/pl/')]

        for link in category_links:
            yield response.follow(link, headers=self.headers, callback=self.parse_category)

    #     for link in product_links:
    #         yield response.follow(link, headers=self.headers, callback=self.parse_product)

    def parse_category(self, response):

        next_page = response.css('[rel="next"]::attr(href)').get()
        breakpoint()
        if next_page:
            yield response.follow(next_page, callback=self.parse_category)

    def parse_product(self, response):
        pass
        

        # item = {
        #     'Product Name': name,
        #     'Product ID/SKU/Item#': item,
        #     'Brand': brand,
        #     'Category': breadcrumb_category,
        #     'Product Link': product_url,
        #     'Image': image_url,
        #     'Description': description,
        #     'Specifications': specifications
        # }
        # return item
