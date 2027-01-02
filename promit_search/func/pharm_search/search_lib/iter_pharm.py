from pathlib import Path
from copy import copy, deepcopy
import json
import random

NAME_DICT: dict[str, str] = {
    "Hydrophobic": "Hydrophobic",
    "HydrogenDonor": "Hydrogen",
    "HydrogenAcceptor": "Hydrogen",
    "Aromatic": "Aromatic",
    "PositiveIon": "Ion",
    "NegativeIon": "Ion",

}

class iter_pharm:
    """Will take in a list of pharmacophores, and allow for
    iteration through different combinations of disabled
    pharmacophores in a BFS manor (i.e. all possible single
    disabled, all possible 2 groups disabled).

    Can then write it to file to be used by pharmit"""

    indexes_of_type: dict[str, list[int]] = {}
    """for each pharm type, lists the index of each instance of the type.
    Order is randomly generated"""
    ORDER_OF_TYPE: list[str] = []
    """lists the order pharmacophore types are disabled in"""
    iter_num_type: dict[str, list[int]] = {}
    """For each type, holds which pharms in index_of_type are enabled (0)
    and disalbed (1). Index in this list --> index in index_of_type"""
    
    iteration: int  = 0
    """Which iteration it is on. Used for naming"""
    name: str = ""
    """name of the molecule"""

    ORIG_JSON: dict = {}
    """The original pharmacophore json""" 
    OUTPUT_DIR: Path = Path()
    """Where the created pharm JSONs are placed"""
    SEED: int = 0
    """Seed used for random things"""
    MAX_DISABLE: int = -1
    """Maximum number of pharmacophores that can be disabled""" 
    MIN_ENABLE: int = 1
    """Minimum number of pharmacophores that can be enabled"""
    HIT_TARGET: int = 0
    """Max number of molecules for 1 search to return"""

    def __init__(self, pharm_list_file: Path, temp_dir: Path, disable_order: list[str], seed:int,
        max_disable: int, min_enable: int, hit_target: int):
        """Takes in parameters for iteratively creating 
        pharmit inputs, and stores them. Initilizes all instance vars.

        Args:
            pharm_list_file: location of base pharmacophore json
            temp_dir: where the outputs are stored
            disable_order: order that pharmacophore types are disabled in
        """
        # save basic settings
        with open(pharm_list_file, "r", encoding="utf-8") as f:
            self.ORIG_JSON = json.loads(f.read())
        self.OUTPUT_DIR = temp_dir 
        self.ORDER_OF_TYPE = disable_order
        self.MAX_DISABLE = max_disable
        self.MIN_ENABLE = min_enable
        self.HIT_TARGET = hit_target
        # generate random list of indexes for each type
        for type in self.ORDER_OF_TYPE:
            self.indexes_of_type[type] = []
        for p_index, pharm in enumerate(self.ORIG_JSON["points"]):
            name: str = NAME_DICT[pharm["name"]]
            if pharm["enabled"]:
                self.indexes_of_type[name].append(p_index)
        random.seed(seed)
        for type in self.indexes_of_type.keys():
            random.shuffle(self.indexes_of_type[type])
        # create initial iter_num_type
        for type in self.ORDER_OF_TYPE:
            self.iter_num_type[type] = [0]*len(self.indexes_of_type[type])
        # initialize naming 
        self.iteration = 0 
        self.name = pharm_list_file.stem
    
    def next_iter(self) -> bool:
        """Will go to next stage of iteration.

        This means it will add 1 to lowest priority type.
        If lowest priority is at max, resets and adds 1 to next.
        Repeats until a type is not reset.
        If all are reset back to 0, all possibilities have been tested

        If too many pharmacophores are disabled / not enough enabled, 
        will reset current type to 0 and add 1 to next. This is so all
        combinations of pharmacophores enabled / disable (while
        meeting number constraints) are checked.

        Returns:
            If this is a valid iteration
        """
        # go through each type. Lowest --> highest priority
        for type in self.ORDER_OF_TYPE:
            # if type is present
            if len(self.iter_num_type[type]) == 0:
                continue
            # add to this priority
            reset = self.increase_type(type)
            # if did not reach max break
            if not reset:
                # if too few pharmacophores, skip rest of this cycle
                if not self.check_enable_disable_counts():
                    self.iter_num_type[type] = [0 for m in self.iter_num_type[type]]
                # if enough pharamcophores, cont as normal
                else:
                    self.iteration = self.iteration+1
                    return True
        # if reset all of them, no iterations remain
        return False
    
    def increase_type(self, type: str) -> bool:
        """Will take the type and increase its enable/disable list
        to next iteration. Also returns if all possible iterations
        have been completed. If all have been completed, resets to initial
        state.

        Args:
            enable_list: list of 0s,1s that refer to which pharmacophores
                are enabled and disabled

        Returns:
            If the list was reset or not.
        """
        # go through each index
        one_count = 0
        enable_list = self.iter_num_type[type]
        for index in range(len(enable_list)-1,-1,-1):
            # when it finds a one
            if enable_list[index] == 1:
                one_count = 1 + one_count
                # if it can move to right, do it
                new_index = index+1
                if not new_index == len(enable_list) and enable_list[new_index] == 0:
                    enable_list[index] = 0
                    enable_list[new_index] = 1
                    self.iter_num_type[type] = enable_list
                    return False
        # if no 1s can be moved to the right
        # if another 1 can be added
        if one_count < len(enable_list):
            one_count = one_count + 1
            enable_list = [1] * (one_count) + [0] * (len(enable_list)-one_count)
            self.iter_num_type[type] = enable_list
            return False
        # if another 1 can not be added
        else:
            self.iter_num_type[type] = [0] * (len(enable_list))
            return True
    
    def check_enable_disable_counts(self) -> bool:
        """CHecks if the amount of enabled / disabled pharms
        is valid"""
        if self.disabled_count() > self.MAX_DISABLE and self.MAX_DISABLE != -1:
            return False 
        if self.enabled_count() < self.MIN_ENABLE:
            return False
        return True

    def disabled_count(self) -> int:
        """How many pharmacophores are disabled (from max)
        """
        total = 0
        for type in self.ORDER_OF_TYPE:
            total = total + sum(self.iter_num_type[type])
        return total 
    
    def enabled_count(self) -> int:
        """How many pharmacophores are enabled"""
        total = 0
        for type in self.ORDER_OF_TYPE:
            for m in self.iter_num_type[type]:
                if m==0:
                    total = total+1
        return total 


    def print_curr_json(self) -> Path:
        """For the current iteration, will print JSON to the
        specified directory. Name is based on iteration.

        Returns:
            the path to the JSON created
        """
        # create JSON based on iteration lists
        json_dict: dict = self.create_json_dict()
        # create file name
        json_path: Path = (self.OUTPUT_DIR / "{}_{}.json".format(self.name, self.iteration))
        # print file
        with open(json_path, "w") as f:
            f.write(json.dumps(json_dict))
        return json_path

    def create_json_dict(self) -> dict:
        """Will create a JSON dict for the current iteration

        Returns:
            A dict version of the current iteration's JSON
        """
        temp_dict: dict = deepcopy(self.ORIG_JSON)
        for type in self.ORDER_OF_TYPE:
            for index, disable in enumerate(self.iter_num_type[type]):
                if disable == 1:
                    # get pharmacophores true inedx
                    pharm_index = self.indexes_of_type[type][index]
                    temp_dict["points"][pharm_index]["enabled"] = False
    
        temp = {
            "ShapeModeSelect": "filter",
            "inselect": "none",
            "intolerance": 1,
            "inshapestyle": "inshapestyle-solid",
            "exselect": "none",
            "extolerance": 1,
            "exshapestyle": "exshapestyle-solid",
            "minMolWeight": "",
            "minrotbonds": "",
            "maxrotbonds": "",
            "minlogp": "",
            "maxlogp": "",
            "minpsa": "",
            "maxpsa": "",
            "minaromatics": "",
            "maxaromatics": "",
            "minhba": "",
            "maxhba": "",
            "minhbd": "",
            "maxhbd": "",
            "max-hits": self.HIT_TARGET,
            "maxMolWeight": 750,
            "subset": "molport",
            "max-orient": 1,
            "reduceConfs": 1
        }
        temp_dict.update(temp)
        return temp_dict


    def max_num_for_type(self, type: str) -> int:
        return 2**len(self.indexes_of_type[type])
