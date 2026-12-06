import json, os, pytest
import hvac_controller as h

@pytest.fixture(scope="session")
def golden():
    return json.load(open(os.path.join(os.path.dirname(__file__), "golden.json")))
