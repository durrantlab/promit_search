
from pathlib import Path
import os

from promit_search.func import pharm_search
import promit_search

LOCAL_DIR = Path(os.path.dirname(__file__))

def main():
    input_json_dir = (LOCAL_DIR / "input_json").resolve()
    input_mole_dir = (LOCAL_DIR / "input_mole").resolve()
    output_dir = (LOCAL_DIR / "output").resolve()
    temp_dir = (LOCAL_DIR / "temp").resolve()
    pharm_search.main("manual", input_json_dir, input_mole_dir, output_dir, temp_dir)





if __name__ == "__main__":
    main()