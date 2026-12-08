import sys
import logging
import matplotlib
matplotlib.use('QtAgg')  # Важно для интеграции с PySide
import matplotlib.pyplot as plt
import networkx as nx
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas

from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                               QHBoxLayout, QLineEdit, QPushButton, QComboBox, 
                               QLabel, QTextEdit, QTableWidget, QTableWidgetItem, QHeaderView)
from PySide6.QtCore import Qt

# Импорты из ядра
from core.parser import parse_graph
from core.algorithms import DijkstraSolver, BellmanFordSolver
from core.exceptions import GraphError

from PySide6.QtGui import QAction
from core.logger import log_to_csv

# --- Настройка логирования ---
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("app.log", encoding="utf-8"), # Логи в файл
        logging.StreamHandler()                           # Логи в консоль
    ]
)

class GraphVisualizer(QWidget):
    """Виджет для отрисовки графа с помощью NetworkX и Matplotlib."""
    def __init__(self):
        super().__init__()
        self.figure, self.ax = plt.subplots(figsize=(5, 4))
        self.canvas = FigureCanvas(self.figure)
        layout = QVBoxLayout()
        layout.addWidget(self.canvas)
        self.setLayout(layout)

    def draw(self, graph, start_vertex, prev):
        self.ax.clear()
        G = nx.DiGraph()

        # Переносим данные из нашего ядра в NetworkX
        for u, neighbors in graph.adj.items():
            for v, w in neighbors.items():
                G.add_edge(u, v, weight=w)

        if len(G.nodes) == 0:
            self.canvas.draw()
            return

        # Пружинная раскладка (красиво располагает вершины)
        pos = nx.spring_layout(G, seed=42)

        # 1. Рисуем все вершины и ребра
        nx.draw_networkx_nodes(G, pos, ax=self.ax, node_color='lightblue', node_size=800)
        nx.draw_networkx_labels(G, pos, ax=self.ax, font_size=12, font_weight='bold')
        nx.draw_networkx_edges(G, pos, ax=self.ax, arrowstyle='->', arrowsize=20)
        
        # Подписи весов (красным цветом)
        edge_labels = nx.get_edge_attributes(G, 'weight')
        nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, ax=self.ax, font_color='red')

        # 2. Выделяем стартовую вершину зеленым
        if start_vertex in G.nodes:
            nx.draw_networkx_nodes(G, pos, nodelist=[start_vertex], ax=self.ax, 
                                   node_color='lightgreen', node_size=800)

        # 3. Выделяем найденные пути (толстые красные стрелки)
        for target, parent in prev.items():
            if parent is not None:
                nx.draw_networkx_edges(G, pos, edgelist=[(parent, target)], ax=self.ax, 
                                       edge_color='red', width=2.5, arrowstyle='->', arrowsize=25)

        self.ax.axis('off') # Убираем координатные оси
        self.canvas.draw()

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Кратчайшие пути в графе (Курсовая работа)")

        menubar = self.menuBar()
        file_menu = menubar.addMenu("Файл")

        # Действие: Выход
        exit_action = QAction("Выход", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        # Действие: Справка
        help_menu = menubar.addMenu("Справка")
        about_action = QAction("О программе", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)
        # ---------------------
        self.resize(1000, 700)
        logging.info("Приложение запущено.")

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)

        # --- ЛЕВАЯ ПАНЕЛЬ (Ввод и таблица) ---
        left_layout = QVBoxLayout()

        # Ввод рёбер
        left_layout.addWidget(QLabel("Рёбра графа (формат: A-B-4, B-C-2):"))
        self.edges_input = QLineEdit()
        self.edges_input.setPlaceholderText("A-B-4, A-C-2, B-C-5, B-D-10, C-D-3, D-E-1")
        left_layout.addWidget(self.edges_input)

        # Кнопка "Пример"
        self.example_btn = QPushButton("Загрузить пример")
        self.example_btn.clicked.connect(self.load_example)
        left_layout.addWidget(self.example_btn)

        # Ввод старта и алгоритма
        input_layout = QHBoxLayout()
        input_layout.addWidget(QLabel("Стартовая вершина:"))
        self.start_input = QLineEdit()
        self.start_input.setPlaceholderText("A")
        self.start_input.setMaximumWidth(80)
        input_layout.addWidget(self.start_input)
        
        input_layout.addWidget(QLabel("Алгоритм:"))
        self.algo_box = QComboBox()
        self.algo_box.addItems(["Дейкстра", "Беллман-Форд"])
        input_layout.addWidget(self.algo_box)
        left_layout.addLayout(input_layout)

        # Кнопка "Выполнить"
        self.run_btn = QPushButton("Выполнить")
        self.run_btn.setStyleSheet("background-color: #4CAF50; color: white; font-weight: bold; padding: 10px;")
        self.run_btn.clicked.connect(self.run)
        left_layout.addWidget(self.run_btn)

        # Таблица результатов
        left_layout.addWidget(QLabel("Результаты:"))
        self.table = QTableWidget(0, 2)
        self.table.setHorizontalHeaderLabels(["Вершина", "Кратчайшее расстояние"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        left_layout.addWidget(self.table)

        # Логи (окно вывода)
        left_layout.addWidget(QLabel("Логи / Ошибки:"))
        self.log_output = QTextEdit()
        self.log_output.setReadOnly(True)
        self.log_output.setMaximumHeight(100)

        self.log_output.setStyleSheet("""
            QTextEdit {
                background-color: #1e1e1e; 
                color: #ffffff; 
                font-family: Consolas, Courier New, monospace;
                font-size: 12px;
                border: 1px solid #333;
            }
        """)

        left_layout.addWidget(self.log_output)

        # --- ПРАВАЯ ПАНЕЛЬ (Визуализация) ---
        self.visualizer = GraphVisualizer()

        # Компоновка
        main_layout.addLayout(left_layout, stretch=1)
        main_layout.addWidget(self.visualizer, stretch=1)

    def log(self, message, is_error=False):
        """Вывод сообщения и в GUI, и в файл логов."""
        self.log_output.append(message)
        if is_error:
            logging.error(message)
            self.log_output.setStyleSheet("color: red;")
        else:
            logging.info(message)
            self.log_output.setStyleSheet("color: black;")

    def load_example(self):
        self.edges_input.setText("A-B-4, A-C-2, B-C-5, B-D-10, C-D-3, D-E-1")
        self.start_input.setText("A")
        self.log("Загружен тестовый пример.")

    def show_about(self):
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.about(
            self, 
            "О программе", 
            "Программа для поиска кратчайших путей в графе.\n\n"
            "Курсовая работа по дисциплине «Теория алгоритмов».\n\n"
            "Реализованные алгоритмы:\n"
            "- Алгоритм Дейкстры\n"
            "- Алгоритм Беллмана-Форда\n\n"
            "Визуализация: NetworkX, Matplotlib.\n"
            "Интерфейс: PySide6."
        )

    def run(self):
        edges_text = self.edges_input.text().strip()
        start_vertex = self.start_input.text().strip()
        algo_name = self.algo_box.currentText()

        # 1. Валидация на пустоту
        if not edges_text or not start_vertex:
            err_msg = "Ошибка: Заполните все поля."
            self.log(err_msg, True)
            log_to_csv("Desktop", edges_text, start_vertex, algo_name, err_msg, True)
            return

        self.log(f"Запуск алгоритма: {algo_name}")

        # 2. Парсинг графа
        try:
            graph = parse_graph(edges_text)
            if start_vertex not in graph.adj:
                raise GraphError(f"Вершины '{start_vertex}' нет в графе.")
        except GraphError as e:
            err_msg = f"Ошибка ввода: {e}"
            self.log(err_msg, True)
            log_to_csv("Desktop", edges_text, start_vertex, algo_name, err_msg, True)
            return

        # 3. Запуск алгоритма
        solver = DijkstraSolver() if algo_name == "Дейкстра" else BellmanFordSolver()
        
        try:
            dist, prev = solver.solve(graph, start_vertex)
        except GraphError as e:
            err_msg = f"Ошибка алгоритма: {e}"
            self.log(err_msg, True)
            self.table.setRowCount(0)
            self.visualizer.draw(graph, start_vertex, {})
            log_to_csv("Desktop", edges_text, start_vertex, algo_name, err_msg, True)
            return

        self.log("Расчет успешно завершен.")

        # 4. Вывод в таблицу
        self.table.setRowCount(0)
        result_str_for_csv = []
        for i, (v, d) in enumerate(dist.items()):
            self.table.insertRow(i)
            self.table.setItem(i, 0, QTableWidgetItem(v))
            dist_str = "∞ (недостижима)" if d == float('inf') else str(d)
            self.table.setItem(i, 1, QTableWidgetItem(dist_str))
            result_str_for_csv.append(f"{v}:{dist_str}")

        # Записываем успешный результат в CSV
        log_to_csv("Desktop", edges_text, start_vertex, algo_name, ", ".join(result_str_for_csv), False)

        # 5. Визуализация
        self.visualizer.draw(graph, start_vertex, prev)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())