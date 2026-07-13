import json
import os


def get_data():

    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    file_path = os.path.join(base_dir, "data", "mock_oracle_response.json")

    with open(file_path, "r") as file:

        data = json.load(file)

    return data