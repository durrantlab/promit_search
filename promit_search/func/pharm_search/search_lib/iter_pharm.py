
from pathlib import Path
from copy import copy, deepcopy
import json

class iter_pharm:
    """Will take in a list of pharmacophores, and allow for
    iteration through different combinations of disabled
    pharmacophores in a BFS manor (i.e. all possible single
    disabled, all possible 2 groups disabled).

    Can then write it to file to be used by pharmit"""

    base_json: dict
    """What the original json looks like"""
    disable_list: list[int]
    """Each index is a different pharmacophore  that
    is disabled. The number stored is the index of the pharm
    that is disabled"""
    pharm_ind_dict: list[int]
    """takes in index from disable list and translates to 
    real index in the base json"""
    temp_dir: Path
    """the temp pharm jsons file"""
    num_base_pharms: int
    """how many pharms are enabled in base json"""

    def __init__(self, pharm_list_file: Path, temp_dir: Path):
        """Takes in the base pharm list and creates iter_pharm.
        Initilizes the disable list so nothing is disabled
        Setups dictionary to allow translation

        Args:
            pharm_list_dir: The location of the pharmit search input
                                   (pharmacophore list) that is being searched.
            temp_dir: where the pharmit search output will be stored
        """
        with open(pharm_list_file, "r", encoding="utf-8") as f:
            self.base_json = json.loads(f.read())
        self.disable_list = []
        self.temp_dir = temp_dir
        self.pharm_ind_dict = []
        for p_index, pharm in enumerate(self.base_json["points"]):
            if pharm["enabled"]:
                self.pharm_ind_dict.append(p_index)
        self.num_base_pharms = len(self.pharm_ind_dict)

    def get_curr_json(self) -> dict:
        """Based on current state of disable list
        returns the json with right pharms disabled

        Returns:
            dict: json with right pharms disabled
        """
        temp_dict = deepcopy(self.base_json)
        for index in self.disable_list:
            pharm_index = self.pharm_ind_dict[index]
            temp_dict["points"][pharm_index]["enabled"] = False
        return temp_dict

    def next_pharm(self) -> str:
        """Will go to next disable state in the
        'BFS'
        """
        # if first next, setup so it disables 0 first
        if len(self.disable_list) == 0:
            self.disable_list.append(-1)
        # loop until no repeats in number list
        while True:
            self.disable_list[0] = self.disable_list[0] + 1
            for ind in range(len(self.disable_list)):
                if self.disable_list[ind] >= self.num_base_pharms:
                    self.disable_list[ind] = 0
                    if ind + 1 >= len(self.disable_list):
                        self.disable_list.append(0)
                    self.disable_list[ind + 1] = self.disable_list[ind + 1] + 1
            if len(self.disable_list) > self.num_base_pharms - 3:
                return "invalid"
            if len(self.disable_list) == len(set(self.disable_list)):
                break
        return self.dis_list_to_str()

    def write_curr_json(self) -> Path:
        """Takes in the current json and
        writes it to temp folder
        """
        curr_json: dict = self.get_curr_json()
        json_str: str = json.dumps(curr_json)
        dis_name: str = self.dis_list_to_str()
        if dis_name == "":
            dis_name = "none"
        temp_file = Path(self.temp_dir / f"dis_{dis_name}.json").resolve()
        with open(temp_file, "w") as f:
            f.write(json_str)
        return temp_file

    def dis_list_to_str(self) -> str:
        """Takes in disable list and returns str

        Returns:
            str: str var of disable list
        """
        return "-".join([str(item) for item in self.disable_list])