from enum import Enum


class LammpsScript(Enum):
    MINIMIZE = "minimize.in"
    TENSILE = "tensile.in"
    BEND = "bend.in"
