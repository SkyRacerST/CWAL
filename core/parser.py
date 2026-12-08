import re
from core.graph import Graph
from core.exceptions import GraphInputError

def parse_graph(text: str) -> Graph:
    graph = Graph()
    
    # Регулярное выражение: ищет шаблон "Буква-Буква-Число" 
    # (поддерживает отрицательные числа и десятичные дроби)
    pattern = r'([A-Za-zА-Яа-я0-9_]+)\s*-\s*([A-Za-zА-Яа-я0-9_]+)\s*-\s*(-?\d+(?:\.\d+)?)'
    
    matches = re.findall(pattern, text)
    
    if not matches and text.strip():
        raise GraphInputError(text, "не найдено ни одного корректного ребра формата A-B-1")

    for u, v, w_raw in matches:
        try:
            w = float(w_raw)
        except ValueError:
            raise GraphInputError(f"{u}-{v}-{w_raw}", f"вес '{w_raw}' не является числом")
        
        graph.add_edge(u.strip(), v.strip(), w)
        
    return graph