import requests
from bs4 import BeautifulSoup
from functools import partial

class SteamNameRequestor:
    def __init__(self, steamId):
        self.steamId = steamId
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
        }

    @property
    def url(self) -> str:
        return  "https://steamcommunity.com/profiles/steamId/".replace(
            "steamId", self.steamId
        )

    async def getNameBySteamIdAsync(self, loop):
        try:
            response = await loop.run_in_executor(None, partial(requests.get, self.url, timeout=2))
            html_content = response.text
            return self.steamId, self.getNameByHtmlText(html_content)
        except Exception as e:
            print("获取", self.url, "发生异常", e)
            return "", ""

    def getNameBySteamId(self):
        try:
            response = requests.get(self.url, headers=self.headers, timeout=2)
            html_content = response.text
            return self.getNameByHtmlText(html_content)
        except Exception as e:
            print("获取", self.url, "发生异常", e)
            return "UNKNOWN"

    def getNameByHtmlText(self, html_content):
        # 使用BeautifulSoup解析HTML
        soup = BeautifulSoup(html_content, "html.parser")

        # 查找包含 persona_name 类的元素
        persona_name_element = soup.find("div", class_="persona_name")

        # 提取文本内容
        if persona_name_element:
            actual_persona_name = persona_name_element.find(
                "span", class_="actual_persona_name"
            )
            if actual_persona_name:
                persona_name = actual_persona_name.text
                print(f"提取到的 persona name 为: {persona_name}")
            else:
                print("未找到 actual_persona_name 元素")
        else:
            print("未找到 persona_name 元素")

        return persona_name