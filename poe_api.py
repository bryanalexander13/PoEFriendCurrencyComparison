import requests
import logging

logger = logging.getLogger("app.poe_api")

API_URL = "https://www.pathofexile.com"

class PoE_API_Session:
    def __init__(self, POESESSID: str, league: str):
        self.POESESSID = POESESSID
        self.league = league
        self.headers = {
            "User-Agent": "OAuth myapp/1.0 (contact: you@example.com)",
            "Cookie": f"POESESSID={self.POESESSID}"}
        self.tabs = None

    def getStashTabsIndex(self) -> None:
        params = {
            "league": self.league,
            "tabs": 1,
            "tabIndex": 0,
            "realm": "pc"
        }
        URL = API_URL + "/character-window/get-stash-items"
        resp = requests.get(URL, params=params, headers=self.headers)
        if resp.status_code != 200:
            logger.info(resp.status_code)
            logger.info(resp.json())
        tabs = [tab for tab in resp.json()['tabs'] if tab['type'] not in ['QuadStash', 'NormalStash']]
        self.tabs = tabs

    def getStashTabItems(self) -> dict:
        if self.tabs == None:
            self.getStashTabsIndex()
        item_dict = {}
        for tab in self.tabs:
            params = {
                "league": self.league,
                "tabs": 0,
                "tabIndex": tab['i'],
                "realm": "pc"
            }
            URL = API_URL + "/character-window/get-stash-items"
            resp = requests.get(URL, params=params, headers=self.headers).json()
            items = {x['typeLine']: x for x in resp['items']}
            item_dict.update(items)
        return item_dict
