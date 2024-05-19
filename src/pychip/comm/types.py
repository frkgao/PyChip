"""
Licensed under LGPL v3.0: https://www.gnu.org/licenses/lgpl-3.0.html
For details: https://github.com/gaoxuchao/PyChip/blob/main/NOTICE.txt
"""

from typing import Dict, List, Optional, TypedDict

FileList = List[str]


class HierarchyDict(TypedDict, total=False):
    __type: str


class Hierarchy:
    def __init__(
        self, name: str, module: str, sub_obj_list: List["Hierarchy"]
    ) -> None:
        self.name = name
        self.module = module
        self.sub_obj_list = sub_obj_list

    def __str__(self) -> str:
        if self.sub_obj_list == []:
            return f"{self.name} ({self.module})"
        else:
            sub_obj_str = "\n".join(
                [f"    {str(sub_obj)}" for sub_obj in self.sub_obj_list]
            )
            return f"{self.name} ({self.module}):\n{sub_obj_str}"

    def __repr__(self) -> str:
        return self.__str__()

    def dump(self) -> Dict[str, HierarchyDict]:
        hierarchy: Dict[str, HierarchyDict] = {
            self.name: {"__type": self.module}
        }
        if self.sub_obj_list != []:
            for sub_obj in self.sub_obj_list:
                hierarchy[self.name][sub_obj.name] = sub_obj.dump()[
                    sub_obj.name
                ]
        return hierarchy


class DesignInfo(TypedDict):
    pychip_version: str
    start_time: str
    work_dir: str
    design_name: str
    hierarchy: Optional[Dict[str, HierarchyDict]]
    file_list: FileList
    bbox_list: FileList
