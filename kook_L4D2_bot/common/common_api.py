import json
import requests
from .decorator import cache,printRes
from collections import defaultdict

class CommonApiClient():
    GENERATE_URL = "https://server.1145141919.cn:12443/index.html"


    def __init__(self):
        self.headers = {
            'User-Agent': 'xiaoxiaoapi/1.0.0 (https://api-m.com)'
        }

    def getShortUrl(self, url: str):
        return self.GENERATE_URL + f"?target={url}"
    
if __name__ == "__main__":
    CommonApiClient().getShortUrl("steam://connect/101.81.118.45:27041")
    CommonApiClient().getShortUrl("steam://connect/101.81.118.45:27041")
    CommonApiClient().getShortUrl("steam://connect/101.81.118.45:27041")
    CommonApiClient().getShortUrl("steam://connect/101.81.118.45:27041")
    CommonApiClient().getShortUrl("steam://connect/101.81.118.45:27041")
    CommonApiClient().getShortUrl("steam://connect/101.81.118.45:27041")
    CommonApiClient().getShortUrl("steam://connect/101.81.118.45:27041")
