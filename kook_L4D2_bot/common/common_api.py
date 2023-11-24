import json
import requests
from .decorator import cache,printRes
from collections import defaultdict

class CommonApiClient():
    BASE_URL = "https://v2.api-m.com/api"
    GENERATE_URL = BASE_URL + "/shorturl"

    cacheUrl = defaultdict(dict)

    def __init__(self):
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
        }
    
    @printRes
    @cache
    def getShortUrl(self, url: str):
        if url not in self.cacheUrl:
            request_url = self.GENERATE_URL + f"?url={url}"
            response = requests.get(request_url, headers=self.headers)
            jsonData = json.loads(response.text)
            self.cacheUrl[url] = jsonData['data']['short']
            
        return self.cacheUrl[url]
    
if __name__ == "__main__":
    CommonApiClient().getShortUrl("steam://connect/101.81.118.45:27041")
    CommonApiClient().getShortUrl("steam://connect/101.81.118.45:27041")
    CommonApiClient().getShortUrl("steam://connect/101.81.118.45:27041")
    CommonApiClient().getShortUrl("steam://connect/101.81.118.45:27041")
    CommonApiClient().getShortUrl("steam://connect/101.81.118.45:27041")
    CommonApiClient().getShortUrl("steam://connect/101.81.118.45:27041")
    CommonApiClient().getShortUrl("steam://connect/101.81.118.45:27041")
