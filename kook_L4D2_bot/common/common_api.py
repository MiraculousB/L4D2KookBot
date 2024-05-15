import json
import requests
from .decorator import cache,printRes
from collections import defaultdict

class PersonnalApiClient:

    def __init__(self, baseUrl):
        self.headers = {
            'User-Agent': 'xiaoxiaoapi/1.0.0 (https://api-m.com)'
        }
        self.baseUrl = baseUrl

    def getRedirectUrl(self, url: str):
        return self.baseUrl + f"index.html?target={url}"
