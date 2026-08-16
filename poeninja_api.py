import requests

API_URL = 'https://poe.ninja/poe1/api/economy'

EXCHANGE_CATEGORIES = ['Currency',
    'Fragment',
    'Oil',
    'Scarab',
    'Fossil',
    'Resonator',
    'Essence',
    'DivinationCard',
    'SkillGem',
    'Tattoo',
    'Omen',
    'UniqueRelic',
    'DeliriumOrb',
    'Beast',
    'Artifact',
    'AllflameEmber',
    'Runegraft',
    'Astrolabe',
    'Enshrouding Crystal',
    'Ducat']

class PoENinja_API_Session:
    def __init__(self, league: str):
        self.LEAGUE = league

    def getExchangeData(self, category_type: str) -> tuple(list[dict], list[dict]):
        URL = API_URL + '/exchange/current/overview'
        params = {'league': self.LEAGUE, 'type': category_type}
        resp = requests.get(URL, params=params).json()
        item_values = {x['id']: x for x in resp['lines']}
        item_metadata = {x['name']: x for x in resp['items']}
        return item_values, item_metadata
