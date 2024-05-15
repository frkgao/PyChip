"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from typing import Dict, List, Union

FileList = List[str]

class Hierarchy:
    def __init__(self,name:str,module:str,sub_obj_list:List["Hierarchy"]) -> None:
        self.name = name
        self.module = module
        self.sub_obj_list = sub_obj_list

    def __str__(self) -> str:
        if self.sub_obj_list == []:
            return f"{self.name} ({self.module})"
        else:
            sub_obj_str = "\n".join([f"    {str(sub_obj)}" for sub_obj in self.sub_obj_list])
            return f"{self.name} ({self.module}):\n{sub_obj_str}"

    def __repr__(self) -> str:
        return self.__str__()

    def dump(self) -> Union[str,Dict[str,Union[str,Dict]]]:
        if self.sub_obj_list == []:
            return f"{self.name} ({self.module})"
        else:
            dump_list = [sub_obj.dump() for sub_obj in self.sub_obj_list]
            return {f"{self.name} ({self.module})":dump_list}

