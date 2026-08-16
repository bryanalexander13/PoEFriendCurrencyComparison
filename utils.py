import json

def load_json(path: str) -> dict | list:
    with open(path, 'r') as f:
        data = json.loads(f.read())
    return data

def write_json(data_to_write: str, path: str) -> None:
    with open(path, 'w') as file:
        file.write(json.dumps(data_to_write))
