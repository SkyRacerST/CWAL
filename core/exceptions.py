class GraphError(Exception):
    pass

class GraphInputError(GraphError):
    def __init__(self, raw, reason):
        super().__init__(f"Некорректные данные «{raw}»: {reason}")

class NegativeWeightError(GraphError):
    def __init__(self, u, v, w):
        super().__init__(f"Ребро {u}->{v} имеет отрицательный вес {w}")

class NegativeCycleError(GraphError):
    def __init__(self):
        super().__init__("Граф содержит отрицательный цикл")

class VertexNotFoundError(GraphError):
    def __init__(self, vertex):
        super().__init__(f"Вершина «{vertex}» отсутствует в графе")