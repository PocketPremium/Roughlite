from math import hypot

class Vector2:
    def __init__(self: Vector2, x: float, y: float):
        self.x = x
        self.y = y
        self.magnitude = hypot(x, y)

    def normalize(self: Vector2) -> Vector2:
        if self == Vector2(0, 0):
            return Vector2(0, 0)
        return self / self.magnitude

    def __str__(self: Vector2):
        return f"Vector2({self.x}, {self.y})"

    def __neg__(self: Vector2):
        return Vector2(-self.x, -self.y)
    
    def __add__(self: Vector2, other: Vector2):
        return Vector2(self.x + other.x, self.y + other.y)
    
    def __sub__(self: Vector2, other: Vector2):
        return Vector2(self.x - other.x, self.y - other.y)

    def __mul__(self: Vector2, other: Vector2 | float | int):
        if isinstance(other, Vector2):
            return Vector2(self.x * other.x, self.y * other.y)
        else:
            return Vector2(self.x * other, self.y * other)
    
    def __rmul__(self: Vector2, other: float | int):
        return self.__mul__(other)

    def __truediv__(self: Vector2, other: Vector2 | float | int):
        if isinstance(other, Vector2):
            return Vector2(self.x / other.x, self.y / other.y)
        else:
            return Vector2(self.x / other, self.y / other)

    def __floordiv__(self: Vector2, other: Vector2 | float | int):
        if isinstance(other, Vector2):
            return Vector2(self.x // other.x, self.y // other.y)
        else:
            return Vector2(self.x // other, self.y // other)
        
    def __eq__(self: Vector2, other: object) -> bool:
        if not isinstance(other, Vector2):
            return NotImplemented
        return self.x == other.x and self.y == other.y
    
    def __ne__(self: Vector2, other: object) -> bool:
        if not isinstance(other, Vector2):
            return NotImplemented
        return self.x != other.x or self.y != other.y