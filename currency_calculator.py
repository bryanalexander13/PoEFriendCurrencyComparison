import poeninja_api
import poe_api
import datetime
import utils
import logging

logger = logging.getLogger("app.currency_calculator")

class CurrencyCalculator:
    def __init__(self, user_dict: dict, league: str):
        self.user_dict = user_dict
        self.league = league
        self.last_poeninja_update = None
        self.currency_values = {}
        self.currency_metadata = {}
        self.load_history('value')
        self.load_history('item')

    def load_history(self, history_type: str) -> None:
        try:
            data = utils.load_json(f'history/{history_type}_history.json')
            if history_type == 'value':
                self.value_history = data
            if history_type == 'item':
                self.item_history = data
        except:
            if history_type == 'value':
                self.value_history = []
            if history_type == 'item':
                self.item_history = {}

    def save_history(self, history_type: str) -> None:
        if history_type == 'value':
            utils.write_json(self.value_history, f'history/{history_type}_history.json')
        if history_type == 'item':
            utils.write_json(self.item_history, f'history/{history_type}_history.json')

    def update_prices(self) -> None:
        poeninja_api_sess = poeninja_api.PoENinja_API_Session(self.league)
        current_time = datetime.datetime.now().replace(second=0, microsecond=0)
        if self.last_poeninja_update is None or current_time - self.last_poeninja_update > datetime.timedelta(hours=1):
            for category in poeninja_api.EXCHANGE_CATEGORIES:
                item_values, item_metadata = poeninja_api_sess.getExchangeData(category)
                self.currency_values.update(item_values)
                self.currency_metadata.update(item_metadata)
                self.last_poeninja_update = str(current_time)
            logger.info('Updated PoENinja Prices')

    def get_all_stashes(self) -> None:
        for user in self.user_dict.keys():
            self.get_user_stash(user, self.league)

    def get_user_stash(self, user_poesessid: str, league: str) -> None:
        poe = poe_api.PoE_API_Session(user_poesessid, league)
        items = poe.getStashTabItems()
        items_filtered = [{'name': key, 'amount': items[key]['stackSize']} for key in items.keys() if 'stackSize' in items[key].keys()]
        current_time = datetime.datetime.now().replace(second=0, microsecond=0)
        if self.item_history.get(user_poesessid) == None:
            self.item_history[user_poesessid] = {}
        self.item_history[user_poesessid][str(current_time)] = items_filtered
        self.save_history('item')
        logger.info(f'Got Stash {user_poesessid}')

    def calculate_currency_value(self, user_poesessid: str) -> None:
        chaos_to_div = self.currency_values['divine']['primaryValue']
        total_value = 0
        for item in self.item_history[user_poesessid][max(self.item_history[user_poesessid].keys())]:
            try:
                item_value = self.currency_values[self.currency_metadata[item['name']]['id']]['primaryValue'] * item['amount']

                #if self.currency_values[self.currency_metadata[item['name']]['id']]['maxVolumeCurrency'] == 'chaos':
                if item_value < .5:
                    item_value = 0
                else:
                    item_value = item_value / chaos_to_div
                logger.debug('Item Name: ' + item['name'] + ' Value: ' + str(self.currency_values[self.currency_metadata[item['name']]['id']]['primaryValue']) +' Amount: ' + str(item['amount']) + ' Total Value: ' + str(item_value))
                total_value += item_value
            except Exception as e:
                print(e)
        if not total_value == 0:
            self.user_dict[user_poesessid]['currency_value'] = round(total_value, 1)
            logger.info(f'Calculated currency values {user_poesessid}')
        else:
            logger.info(f'Error calculating currency values for {user_poesessid}')

    def calculate_all_currency_values(self) -> None:
        now = datetime.datetime.now().replace(second=0, microsecond=0)

        for user in self.user_dict.keys():
            self.calculate_currency_value(user)
            value_dict = {'datetime': str(now)}
            value_dict["id"] = user
            value_dict["value"] = self.user_dict[user]['currency_value']
            self.value_history.append(value_dict)
        self.save_history('value')

    def return_currency_values(self) -> dict:
        self.update_prices()
        self.get_all_stashes()
        self.calculate_all_currency_values()
        return {self.user_dict[key]['name']: self.user_dict[key]['currency_value'] for key in self.user_dict.keys()}
