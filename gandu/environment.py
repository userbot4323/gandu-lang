"""
🐒 Gandu Language — Environment (Variable Scoping)
Scope chain manage karta hai — local, enclosing, global.
"""

from .errors import GanduNameError, GanduConstError


class Environment:
    def __init__(self, parent=None, name="global"):
        self.parent = parent
        self.name = name
        self.variables = {}
        self.constants = set()  # set of constant names

    def define(self, name, value, is_const=False):
        """Define a new variable in current scope."""
        if name in self.constants:
            raise GanduConstError(name)
        self.variables[name] = value
        if is_const:
            self.constants.add(name)

    def get(self, name, line=None):
        """Get variable value — walks up scope chain."""
        if name in self.variables:
            return self.variables[name]
        if self.parent:
            return self.parent.get(name, line)
        raise GanduNameError(name, line)

    def set(self, name, value, line=None):
        """Set existing variable — walks up scope chain."""
        if name in self.constants:
            raise GanduConstError(name, line)
        if name in self.variables:
            self.variables[name] = value
            return
        if self.parent:
            self.parent.set(name, value, line)
            return
        # If variable doesn't exist in any scope, create it in current scope
        self.variables[name] = value

    def has(self, name):
        """Check if variable exists in any scope."""
        if name in self.variables:
            return True
        if self.parent:
            return self.parent.has(name)
        return False

    def create_child(self, name="local"):
        """Create a child environment."""
        return Environment(parent=self, name=name)

    def __repr__(self):
        return f"Env({self.name}, vars={list(self.variables.keys())})"
