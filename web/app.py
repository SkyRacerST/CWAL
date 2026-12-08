from flask import Flask, render_template, request
import json
from core.parser import parse_graph
from core.algorithms import DijkstraSolver, BellmanFordSolver
from core.exceptions import GraphError

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def index():
    context = {
        "result": None,
        "error": None,
        "edges_text": "",
        "start_vertex": "",
        "algo": "dijkstra",
        "graph_json": "{}",
        "shortest_paths_json": "{}"
    }

    if request.method == "POST":
        edges_text = request.form.get("edges", "").strip()
        start_vertex = request.form.get("start", "").strip()
        algo_name = request.form.get("algo", "dijkstra")

        # Сохраняем введенные данные, чтобы они не пропали при перезагрузке
        context["edges_text"] = edges_text
        context["start_vertex"] = start_vertex
        context["algo"] = algo_name

        if not edges_text or not start_vertex:
            context["error"] = "Ошибка: Заполните все поля."
            return render_template("index.html", **context)

        try:
            # 1. Парсим граф
            graph = parse_graph(edges_text)
            if start_vertex not in graph.adj:
                raise GraphError(f"Вершины '{start_vertex}' нет в графе.")

            # Формируем JSON для визуализатора (узлы и ребра)
            nodes = [{"id": v, "label": v, "color": "#97c2fc"} for v in graph.vertices()]
            edges = [{"from": u, "to": v, "label": str(w), "arrows": "to"} for u, v, w in graph.edges()]
            context["graph_json"] = json.dumps({"nodes": nodes, "edges": edges})

            # 2. Запускаем алгоритм
            solver = DijkstraSolver() if algo_name == "dijkstra" else BellmanFordSolver()
            dist, prev = solver.solve(graph, start_vertex)

            # Красиво оформляем результат для таблицы
            result_table = []
            for v, d in dist.items():
                dist_str = "∞ (недостижима)" if d == float('inf') else d
                result_table.append({"vertex": v, "distance": dist_str})
            context["result"] = result_table

            # Формируем JSON для подсветки путей в визуализаторе
            paths = [{"from": parent, "to": target} for target, parent in prev.items() if parent is not None]
            context["shortest_paths_json"] = json.dumps(paths)

        except GraphError as e:
            context["error"] = str(e)

    return render_template("index.html", **context)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)