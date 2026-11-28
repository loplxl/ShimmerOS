from functools import total_ordering
import operator
import re

@total_ordering
class Version:
    def __init__(self, version: str):
        self.version = version.strip().lstrip("v")

        try:
            self.version_tuple = tuple(map(int, self.version.split(".")))
        except ValueError:
            raise ValueError(f"Invalid version: {version}")

    def __eq__(self, other):
        if not isinstance(other, Version):
            other = Version(other)

        return self.version_tuple == other.version_tuple

    def __lt__(self, other):
        if not isinstance(other, Version):
            other = Version(other)

        return self.version_tuple < other.version_tuple

    def satisfies(self, condition: str) -> bool:
        match = re.fullmatch(r"\s*(>=|<=|==|!=|>|<)\s*(.+?)\s*", condition)

        if not match:
            raise Exception(f"Invalid condition: {condition}")

        symbol, target = match.groups()
        target_version = Version(target)

        comparisons = {
            ">": operator.gt,
            ">=": operator.ge,
            "<": operator.lt,
            "<=": operator.le,
            "==": operator.eq,
            "!=": operator.ne,
        }

        return comparisons[symbol](self, target_version)

    def __repr__(self):
        return f"Version('{self.version}')"

    def __str__(self):
        return self.version
