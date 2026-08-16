import currency_calculator
import discord
import json
import logging
from pathlib import Path
import graph_value
import utils

Path('history').mkdir(exist_ok=True)
Path('creds').mkdir(exist_ok=True)

#Logging setup
log_dir = Path("logs")
log_dir.mkdir(exist_ok=True)

log_file = log_dir / "app.log"

logger = logging.getLogger("app")
logger.setLevel(logging.DEBUG)

formatter = logging.Formatter("%(asctime)s - [%(levelname)s] - %(name)s: %(message)s")
# Console handler
console_handler = logging.StreamHandler()
console_handler.setFormatter(formatter)

# File handler
file_handler = logging.FileHandler(log_file)
file_handler.setFormatter(formatter)

logger.addHandler(console_handler)
logger.addHandler(file_handler)

def main():

    user_data = utils.load_json('creds/user_info.json')
    currencycalc = currency_calculator.CurrencyCalculator(user_data, "Allflame")

    with open('creds/discord_credentials.json', 'r') as f:
        data = json.loads(f.read())
        TOKEN=data['token']

    intents = discord.Intents.default()
    intents.message_content = True

    client = discord.Client(intents=intents)

    @client.event
    async def on_ready():
        print(f'We have logged in as {client.user}')

    @client.event
    async def on_message(message):

        if message.content == '!update':
            logger.info("Triggered Pricing Update")
            values = currencycalc.return_currency_values()
            out_msg = '\n'.join([key+': '+str(values[key])+'div' for key in values.keys()])

            await message.channel.send(out_msg)
        if message.content == '!chart':
            image = graph_value.return_graph_img(currencycalc.value_history, currencycalc.user_dict)
            await message.channel.send(file=discord.File(image, filename='chart.png'))

    client.run(TOKEN)

if __name__ == "__main__":
    if not Path('creds/user_info.json').exists():
        user_string = input('Write in usernames and POESESSID in format <POSESSID> <username>, <POSESSID> <username>: ').split(',')
        user_dict = {user.split(' ')[0].strip(): {'name': user.split(' ')[1].strip()} for user in user_string}
        utils.write_json(user_dict, 'creds/user_info.json')
    if not Path('creds/discord_credentials.json').exists():
        discord_creds = input('Write in Discord APP token: ').strip()
        discord_creds_dict = {'token':discord_creds}
        utils.write_json(discord_creds_dict, 'creds/discord_credentials.json')


    main()
