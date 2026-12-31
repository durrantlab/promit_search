from pathlib import Path
from copy import copy, deepcopy
import json
import random

class iter_pharm:
    """Will take in a list of pharmacophores, and allow for
    iteration through different combinations of disabled
    pharmacophores in a BFS manor (i.e. all possible single
    disabled, all possible 2 groups disabled).

    Can then write it to file to be used by pharmit"""

    indexes_of_type: dict[str, list[int]]
    """for each pharm type, lists the index of each instance of the type.
    Order is randomly generated"""
    ORDER_OF_TYPE: list[str]
    """lists the order pharmacophore types are disabled in"""
    iter_num_type: dict[str, int]
    """For each type, holds the current iteration.
    Iteration refers to which / how many pharms of that type are disabled"""

    ORIG_JSON: dict
    """The original pharmacophore json""" 
    OUTPUT_DIR: Path
    """Where the created pharm JSONs are placed"""
    SEED: int
    """Seed used for random things"""

    def __init__(self, pharm_list_file: Path, temp_dir: Path, disable_order: list[str], seed:int):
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
        # generate random list of indexes for each type
        for p_index, pharm in enumerate(self.ORIG_JSON["points"]):
            if pharm["enabled"]:
                if not pharm["name"] in self.indexes_of_type.keys():
                    self.indexes_of_type[pharm.name] = [p_index]
                else:
                    self.indexes_of_type[pharm.name].append(p_index)
        random.seed(seed)
        for type in self.indexes_of_type.keys():
            random.shuffle(self.indexes_of_type[type])
        # create initial iter_num_type
        for type in self.ORDER_OF_TYPE:
            self.iter_num_type[type] = 0
    
    def increase_iter(self) -> bool:
        """Will go to next stage of iteration.

        This means it will add 1 to lowest priority type.
        If lowest priority is at max, resets and adds 1 to next.
        Repeats until a type is not reset.
        If all are reset back to 0, all possibilities have been tested

        Returns:
            If this is a valid iteration
        """
        # go through each type. Lowest --> highest priority
        for type in self.ORDER_OF_TYPE:
            # add to this priority
            self.iter_num_type[type] += 1
            max_num = self.max_num_for_type(type)
            # if reached max, reset and go to next. Else stop.
            if self.iter_num_type[type] >= max_num:
                self.iter_num_type[type] = 0
            else:
                break 
        # check if this is valid iteration
        for type in self.ORDER_OF_TYPE:
            if self.iter_num_type[type] != 0:
                return True
        return False
    
    def convert_nums_to_json(self) -> dict:
        """Will take the current iteration and convert it
        into a dictionary JSON to upload to pharmit

        Returns:
            JSON dictionary that has pharmacophores enabled / 
            disabled based on current interation's nums
        """
        # create list of pharms to distable
        disable_pharms: list[int] = []
        # go through each type
        for type in self.ORDER_OF_TYPE:
            num = self.iter_num_type[type]
            max_num = self.max_num_for_type(type)
            # covert num to indexes

    def num_to_indexes(self, num: int, max_num: int) -> list[int]:
        # 
    
    def max_num_for_type(self, type: str) -> int:
        return 2**len(self.indexes_of_type[type])
