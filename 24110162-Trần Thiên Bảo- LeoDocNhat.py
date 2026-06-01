import customtkinter as ctk
import itertools
from dataclasses import dataclass
from typing import Optional, Tuple, List


State = Tuple[int, ...]


@dataclass
class Node:
    name: str
    state: State
    parent: Optional["Node"]
    action: Optional[str]
    h_cost: int
    value: int
    depth: int = 0


class SteepestHillClimbing8PuzzleApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Steepest-Ascent Hill Climbing 8-Puzzle Visualizer")
        self.geometry("1500x850")
        self.minsize(1300, 760)

        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")

        self.bg = "#F4F8FB"
        self.card = "#FFFFFF"
        self.border = "#D6E2EA"
        self.text_dark = "#1F2937"
        self.text_muted = "#607080"
        self.blue = "#2563EB"
        self.green = "#16A34A"
        self.red = "#DC2626"

        self.configure(fg_color=self.bg)

        self.start_state: State = (1, 2, 3, 4, 0, 6, 7, 5, 8)
        self.goal_state: State = (1, 2, 3, 4, 5, 6, 7, 8, 0)

        self.current_node: Optional[Node] = None
        self.solution_node: Optional[Node] = None

        self.neighbors: List[Node] = []
        self.path: List[Node] = []

        self.node_counter = itertools.count(1)

        self.finished = False
        self.running = False
        self.step_count = 0

        self.after_id = None

        self.build_ui()
        self.load_sample()

    def build_ui(self):
        title = ctk.CTkLabel(
            self,
            text="Steepest-Ascent Hill Climbing 8-Puzzle Visualizer",
            font=("Consolas", 24, "bold"),
            text_color=self.text_dark
        )
        title.pack(anchor="w", padx=18, pady=(14, 6))

        self.top_frame = ctk.CTkFrame(
            self,
            fg_color=self.card,
            border_color=self.border,
            border_width=1,
            corner_radius=16
        )
        self.top_frame.pack(fill="x", padx=14, pady=8)

        self.top_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.start_panel = self.create_panel(self.top_frame, "TRẠNG THÁI ĐẦU - nhập 0-8")
        self.start_panel.grid(row=0, column=0, padx=12, pady=12, sticky="nsew")

        self.goal_panel = self.create_panel(self.top_frame, "TRẠNG THÁI ĐÍCH - nhập 0-8")
        self.goal_panel.grid(row=0, column=1, padx=12, pady=12, sticky="nsew")

        self.option_panel = self.create_panel(self.top_frame, "TÙY CHỌN")
        self.option_panel.grid(row=0, column=2, padx=12, pady=12, sticky="nsew")

        self.control_panel = self.create_panel(self.top_frame, "ĐIỀU KHIỂN")
        self.control_panel.grid(row=0, column=3, padx=12, pady=12, sticky="nsew")

        self.start_entries = self.create_grid_entries(self.start_panel)
        self.goal_entries = self.create_grid_entries(self.goal_panel)

        ctk.CTkLabel(
            self.option_panel,
            text="Action order:",
            font=("Arial", 14),
            text_color=self.text_muted
        ).pack(anchor="w", padx=12, pady=(10, 3))

        self.action_order_entry = ctk.CTkEntry(
            self.option_panel,
            height=34,
            font=("Consolas", 14),
            fg_color="#F8FAFC",
            border_color=self.border,
            text_color=self.text_dark
        )
        self.action_order_entry.pack(fill="x", padx=12)
        self.action_order_entry.insert(0, "UP,DOWN,LEFT,RIGHT")

        ctk.CTkLabel(
            self.option_panel,
            text="Tốc độ auto-step:",
            font=("Arial", 14),
            text_color=self.text_muted
        ).pack(anchor="w", padx=12, pady=(12, 3))

        self.speed_slider = ctk.CTkSlider(
            self.option_panel,
            from_=100,
            to=1500,
            number_of_steps=14
        )
        self.speed_slider.set(600)
        self.speed_slider.pack(fill="x", padx=12)

        ctk.CTkLabel(
            self.option_panel,
            text="Max steps:",
            font=("Arial", 14),
            text_color=self.text_muted
        ).pack(anchor="w", padx=12, pady=(12, 3))

        self.max_entry = ctk.CTkEntry(
            self.option_panel,
            height=34,
            font=("Consolas", 14),
            fg_color="#F8FAFC",
            border_color=self.border,
            text_color=self.text_dark
        )
        self.max_entry.pack(fill="x", padx=12)
        self.max_entry.insert(0, "200000")

        self.status_label = ctk.CTkLabel(
            self.control_panel,
            text="READY",
            height=32,
            corner_radius=14,
            fg_color="#DBEAFE",
            text_color=self.blue,
            font=("Arial", 14, "bold")
        )
        self.status_label.pack(fill="x", padx=12, pady=(10, 8))

        self.start_button = ctk.CTkButton(
            self.control_panel,
            text="START / PAUSE",
            height=38,
            fg_color=self.blue,
            command=self.toggle_run
        )
        self.start_button.pack(fill="x", padx=12, pady=5)

        self.step_button = ctk.CTkButton(
            self.control_panel,
            text="NEXT STEP",
            height=38,
            fg_color="#64748B",
            command=self.step_once
        )
        self.step_button.pack(fill="x", padx=12, pady=5)

        self.reset_button = ctk.CTkButton(
            self.control_panel,
            text="RESET",
            height=38,
            fg_color=self.red,
            command=self.reset_algorithm
        )
        self.reset_button.pack(fill="x", padx=12, pady=5)

        self.sample_button = ctk.CTkButton(
            self.control_panel,
            text="LOAD SAMPLE",
            height=38,
            fg_color=self.green,
            command=self.load_sample
        )
        self.sample_button.pack(fill="x", padx=12, pady=5)

        self.middle_frame = ctk.CTkFrame(self, fg_color=self.bg)
        self.middle_frame.pack(fill="both", expand=True, padx=14, pady=4)

        self.middle_frame.grid_columnconfigure(0, weight=1)
        self.middle_frame.grid_columnconfigure(1, weight=2)
        self.middle_frame.grid_columnconfigure(2, weight=2)
        self.middle_frame.grid_rowconfigure(0, weight=1)

        self.current_panel = self.create_panel(self.middle_frame, "CURRENT STATE")
        self.current_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=4)

        self.frontier_panel = self.create_panel(self.middle_frame, "ALL NEIGHBORS / TẤT CẢ TRẠNG THÁI LÂN CẬN")
        self.frontier_panel.grid(row=0, column=1, sticky="nsew", padx=8, pady=4)

        self.reached_panel = self.create_panel(self.middle_frame, "CURRENT PATH")
        self.reached_panel.grid(row=0, column=2, sticky="nsew", padx=(8, 0), pady=4)

        self.current_text = self.create_textbox(self.current_panel)
        self.frontier_text = self.create_textbox(self.frontier_panel)
        self.reached_text = self.create_textbox(self.reached_panel)

        self.bottom_frame = ctk.CTkFrame(
            self,
            fg_color=self.card,
            border_color=self.border,
            border_width=1,
            corner_radius=16
        )
        self.bottom_frame.pack(fill="both", expand=True, padx=14, pady=(4, 14))

        self.bottom_frame.grid_columnconfigure(0, weight=1)
        self.bottom_frame.grid_columnconfigure(1, weight=1)
        self.bottom_frame.grid_rowconfigure(0, weight=1)

        self.path_panel = self.create_panel(self.bottom_frame, "ĐƯỜNG ĐI TỪ START ĐẾN KẾT QUẢ")
        self.path_panel.grid(row=0, column=0, sticky="nsew", padx=12, pady=12)

        self.log_panel = self.create_panel(self.bottom_frame, "CÁC BƯỚC CHẠY")
        self.log_panel.grid(row=0, column=1, sticky="nsew", padx=12, pady=12)

        self.path_text = self.create_textbox(self.path_panel)
        self.log_text = self.create_textbox(self.log_panel)

    def create_panel(self, parent, title):
        frame = ctk.CTkFrame(
            parent,
            fg_color=self.card,
            border_color=self.border,
            border_width=1,
            corner_radius=14
        )

        label = ctk.CTkLabel(
            frame,
            text=title,
            font=("Consolas", 15, "bold"),
            text_color=self.text_dark
        )
        label.pack(anchor="w", padx=12, pady=(10, 4))

        return frame

    def create_grid_entries(self, parent):
        container = ctk.CTkFrame(parent, fg_color=self.card)
        container.pack(anchor="w", padx=12, pady=8)

        entries = []

        for r in range(3):
            row = []
            for c in range(3):
                entry = ctk.CTkEntry(
                    container,
                    width=50,
                    height=38,
                    justify="center",
                    font=("Consolas", 18, "bold"),
                    fg_color="#F8FAFC",
                    border_color="#CBD5E1",
                    text_color=self.text_dark
                )
                entry.grid(row=r, column=c, padx=5, pady=5)
                row.append(entry)
            entries.append(row)

        return entries

    def create_textbox(self, parent):
        box = ctk.CTkTextbox(
            parent,
            font=("Consolas", 13),
            fg_color="#F8FAFC",
            border_color=self.border,
            border_width=1,
            text_color=self.text_dark,
            corner_radius=12,
            wrap="none"
        )
        box.pack(fill="both", expand=True, padx=12, pady=(4, 12))
        return box


    def new_node_name(self):
        return f"N{next(self.node_counter)}"

    def create_node(self, state, parent=None, action=None, depth=0):
        h = self.manhattan_distance(state, self.goal_state)
        value = -h

        return Node(
            name=self.new_node_name(),
            state=state,
            parent=parent,
            action=action,
            h_cost=h,
            value=value,
            depth=depth
        )

    def set_entries(self, entries, state):
        for i, value in enumerate(state):
            r = i // 3
            c = i % 3
            entries[r][c].delete(0, "end")
            entries[r][c].insert(0, str(value))

    def get_entries_state(self, entries):
        values = []

        for r in range(3):
            for c in range(3):
                text = entries[r][c].get().strip()

                if not text.isdigit():
                    raise ValueError("Mỗi ô phải là số từ 0 đến 8.")

                values.append(int(text))

        if sorted(values) != list(range(9)):
            raise ValueError("Trạng thái phải chứa đủ các số từ 0 đến 8, không trùng số.")

        return tuple(values)

    def load_sample(self):
        self.set_entries(self.start_entries, self.start_state)
        self.set_entries(self.goal_entries, self.goal_state)
        self.reset_algorithm()

    def reset_algorithm(self):
        self.stop_auto()

        try:
            self.start_state = self.get_entries_state(self.start_entries)
            self.goal_state = self.get_entries_state(self.goal_entries)
        except ValueError as e:
            self.clear_all_text()
            self.show_log(f"Lỗi input: {e}")
            return

        self.node_counter = itertools.count(1)

        self.current_node = self.create_node(
            state=self.start_state,
            parent=None,
            action=None,
            depth=0
        )

        self.solution_node = None
        self.neighbors.clear()
        self.path = [self.current_node]

        self.finished = False
        self.running = False
        self.step_count = 0

        self.clear_all_text()

        self.status_label.configure(
            text="READY",
            fg_color="#DBEAFE",
            text_color=self.blue
        )

        self.show_log("Khởi tạo thuật toán Steepest-Ascent Hill Climbing.")
        self.show_log(f"Current_State = Start = {self.current_node.name}")
        self.show_log(f"h(Current) = Manhattan = {self.current_node.h_cost}")
        self.show_log(f"Value(Current) = -h = {self.current_node.value}")
        self.show_log("")
        self.show_log("Quy ước:")
        self.show_log("  Manhattan càng nhỏ thì càng gần goal.")
        self.show_log("  Value = -Manhattan.")
        self.show_log("  Value càng lớn thì trạng thái càng tốt.")
        self.show_log("")
        self.show_log("Cách chạy:")
        self.show_log("  Sinh hết tất cả trạng thái lân cận.")
        self.show_log("  Chọn trạng thái có Value tốt nhất.")
        self.show_log("  Nếu tốt hơn Current thì đi sang đó.")
        self.show_log("  Nếu không có neighbor nào tốt hơn thì dừng.")

        if self.start_state == self.goal_state:
            self.solution_node = self.current_node
            self.finished = True
            self.status_label.configure(
                text="START = GOAL",
                fg_color="#DCFCE7",
                text_color=self.green
            )
            self.show_path(self.current_node)
            self.show_log("Trạng thái đầu đã là trạng thái đích.")

        self.refresh_views()

    def stop_auto(self):
        self.running = False

        if self.after_id is not None:
            self.after_cancel(self.after_id)
            self.after_id = None

    def toggle_run(self):
        if self.finished:
            return

        self.running = not self.running

        if self.running:
            self.status_label.configure(
                text="RUNNING",
                fg_color="#DBEAFE",
                text_color=self.blue
            )
            self.auto_step()
        else:
            self.status_label.configure(
                text="PAUSED",
                fg_color="#FEF3C7",
                text_color="#B45309"
            )
            self.stop_auto()

    def auto_step(self):
        if not self.running or self.finished:
            return

        self.step_once()

        if not self.finished and self.running:
            delay = int(self.speed_slider.get())
            self.after_id = self.after(delay, self.auto_step)

    def step_once(self):
        if self.finished:
            return

        try:
            max_steps = int(self.max_entry.get().strip())
        except ValueError:
            max_steps = 200000

        if self.step_count >= max_steps:
            self.finished = True
            self.running = False
            self.status_label.configure(
                text="STOPPED BY LIMIT",
                fg_color="#FEE2E2",
                text_color=self.red
            )
            self.show_log("Dừng vì đã đạt giới hạn Max steps.")
            self.refresh_views()
            return

        current = self.current_node

        if current is None:
            self.reset_algorithm()
            return

        self.step_count += 1
        self.neighbors.clear()

        parent_name = current.parent.name if current.parent is not None else "None"

        self.show_log("")
        self.show_log("======================================")
        self.show_log(f"Lần lặp: {self.step_count}")
        self.show_log(f"Current_State = {current.name}")
        self.show_log(f"Parent của {current.name}: {parent_name}")
        self.show_log(f"Action từ parent: {current.action}")
        self.show_log(f"h(Current) = Manhattan = {current.h_cost}")
        self.show_log(f"Value(Current) = {current.value}")
        self.show_log(self.format_state(current.state))

        if current.state == self.goal_state:
            self.solution_node = current
            self.finished = True
            self.running = False
            self.status_label.configure(
                text="FOUND GOAL",
                fg_color="#DCFCE7",
                text_color=self.green
            )
            self.show_log(f"{current.name} chính là goal. Dừng thuật toán.")
            self.show_path(current)
            self.refresh_views()
            return

        actions = self.get_action_order()

        self.show_log("Sinh toàn bộ trạng thái lân cận của Current_State.")

        for action in actions:
            if not self.can_move(current.state, action):
                self.show_log(f"Action {action}: không hợp lệ nên bỏ qua.")
                continue

            next_state = self.move(current.state, action)

            if self.state_in_path(current, next_state):
                self.show_log(f"Action {action}: bỏ qua vì tạo vòng lặp trong path hiện tại.")
                continue

            next_node = self.create_node(
                state=next_state,
                parent=current,
                action=action,
                depth=current.depth + 1
            )

            self.neighbors.append(next_node)

            self.show_log(f"Sinh neighbor {next_node.name} bằng action {action}:")
            self.show_log(f"  Parent của {next_node.name}: {current.name}")
            self.show_log(f"  h({next_node.name}) = Manhattan = {next_node.h_cost}")
            self.show_log(f"  Value({next_node.name}) = {next_node.value}")

        if not self.neighbors:
            self.finished = True
            self.running = False
            self.status_label.configure(
                text="NO NEIGHBOR",
                fg_color="#FEF3C7",
                text_color="#B45309"
            )
            self.show_log("Không sinh được neighbor hợp lệ nào.")
            self.show_log("Dừng thuật toán.")
            self.show_path(current)
            self.refresh_views()
            return

        best_neighbor = max(self.neighbors, key=lambda node: node.value)

        self.show_log("")
        self.show_log("So sánh tất cả neighbor đã sinh.")
        self.show_log(
            f"Neighbor tốt nhất là {best_neighbor.name} với Value = {best_neighbor.value}, h = {best_neighbor.h_cost}."
        )

        if best_neighbor.value > current.value:
            self.show_log(
                f"Vì Value(best) = {best_neighbor.value} > Value(Current) = {current.value}"
            )
            self.show_log(f"Nên chuyển Current_State từ {current.name} sang {best_neighbor.name}.")
            self.show_log("Chuyển sang lần lặp tiếp theo.")

            self.current_node = best_neighbor
            self.path.append(best_neighbor)

            self.status_label.configure(
                text=f"STEP {self.step_count}",
                fg_color="#DBEAFE",
                text_color=self.blue
            )
        else:
            self.finished = True
            self.running = False

            if current.state == self.goal_state:
                self.solution_node = current
                self.status_label.configure(
                    text="FOUND GOAL",
                    fg_color="#DCFCE7",
                    text_color=self.green
                )
                self.show_log("Đã đạt goal.")
            else:
                self.status_label.configure(
                    text="LOCAL MAXIMUM",
                    fg_color="#FEF3C7",
                    text_color="#B45309"
                )
                self.show_log(
                    f"Vì Value(best) = {best_neighbor.value} <= Value(Current) = {current.value}"
                )
                self.show_log("Không có neighbor nào tốt hơn Current_State.")
                self.show_log("Dừng vì đạt cực đại cục bộ / local maximum.")
                self.show_log("Steepest-Ascent Hill Climbing có thể dừng trước khi tới goal.")

            self.show_path(current)

        self.refresh_views()

    def get_action_order(self):
        raw = self.action_order_entry.get().strip()
        parts = [x.strip().upper() for x in raw.split(",") if x.strip()]

        valid = ["UP", "DOWN", "LEFT", "RIGHT"]
        result = []

        for p in parts:
            if p in valid and p not in result:
                result.append(p)

        for v in valid:
            if v not in result:
                result.append(v)

        return result

    def zero_pos(self, state):
        return state.index(0)

    def can_move(self, state, action):
        z = self.zero_pos(state)
        r = z // 3
        c = z % 3

        if action == "UP":
            return r > 0
        if action == "DOWN":
            return r < 2
        if action == "LEFT":
            return c > 0
        if action == "RIGHT":
            return c < 2

        return False

    def move(self, state, action):
        z = self.zero_pos(state)
        r = z // 3
        c = z % 3

        if action == "UP":
            new_z = (r - 1) * 3 + c
        elif action == "DOWN":
            new_z = (r + 1) * 3 + c
        elif action == "LEFT":
            new_z = r * 3 + (c - 1)
        elif action == "RIGHT":
            new_z = r * 3 + (c + 1)
        else:
            return state

        arr = list(state)
        arr[z], arr[new_z] = arr[new_z], arr[z]
        return tuple(arr)

    def manhattan_distance(self, state, goal):
        distance = 0

        for tile in range(1, 9):
            current_index = state.index(tile)
            goal_index = goal.index(tile)

            current_row = current_index // 3
            current_col = current_index % 3

            goal_row = goal_index // 3
            goal_col = goal_index % 3

            distance += abs(current_row - goal_row) + abs(current_col - goal_col)

        return distance

    def state_in_path(self, node, state):
        cur = node

        while cur is not None:
            if cur.state == state:
                return True
            cur = cur.parent

        return False

    def clear_all_text(self):
        boxes = [
            self.current_text,
            self.frontier_text,
            self.reached_text,
            self.path_text,
            self.log_text
        ]

        for box in boxes:
            box.delete("1.0", "end")

    def refresh_views(self):
        self.refresh_current()
        self.refresh_neighbors()
        self.refresh_current_path()

    def refresh_current(self):
        self.current_text.delete("1.0", "end")

        if self.current_node is None:
            self.current_text.insert("end", "Chưa có Current_State.\n")
            return

        node = self.current_node
        parent_name = node.parent.name if node.parent is not None else "None"

        text = ""
        text += f"Current State: {node.name}\n"
        text += f"Parent Node: {parent_name}\n"
        text += f"Action từ parent: {node.action}\n"
        text += f"Depth: {node.depth}\n"
        text += f"h(n) = Manhattan = {node.h_cost}\n"
        text += f"Value(n) = -h(n) = {node.value}\n\n"
        text += self.format_state(node.state)

        if node.state == self.goal_state:
            text += "\nĐây là GOAL.\n"

        self.current_text.insert("end", text)

    def refresh_neighbors(self):
        self.frontier_text.delete("1.0", "end")

        self.frontier_text.insert(
            "end",
            "Steepest-Ascent Hill Climbing sinh hết neighbor rồi chọn neighbor tốt nhất.\n"
        )
        if not self.neighbors:
            self.frontier_text.insert("end", "Chưa sinh neighbor ở bước hiện tại.\n")
            return

        best_value = max(node.value for node in self.neighbors)

        for idx, node in enumerate(self.neighbors, start=1):
            parent_name = node.parent.name if node.parent is not None else "None"

            mark = ""
            if node.value == best_value:
                mark = " | BEST NEIGHBOR"

            self.frontier_text.insert(
                "end",
                f"Neighbor {idx} | {node.name} | parent={parent_name} | "
                f"action={node.action} | h={node.h_cost} | value={node.value}{mark}\n"
            )
            self.frontier_text.insert("end", self.format_state(node.state))
            self.frontier_text.insert("end", "\n")

    def refresh_current_path(self):
        self.reached_text.delete("1.0", "end")

        self.reached_text.insert(
            "end",
            "Current path của thuật toán leo dốc nhất.\n"
        )
        self.reached_text.insert(
            "end",
            "Dùng để tránh quay lại trạng thái đã nằm trên đường đi hiện tại.\n\n"
        )

        if not self.path:
            self.reached_text.insert("end", "Chưa có path.\n")
            return

        self.reached_text.insert("end", f"Path length: {len(self.path) - 1}\n\n")

        for i, node in enumerate(self.path):
            parent_name = node.parent.name if node.parent is not None else "None"

            self.reached_text.insert(
                "end",
                f"STEP {i} | {node.name} | parent={parent_name} | "
                f"action={node.action} | h={node.h_cost} | value={node.value}\n"
            )
            self.reached_text.insert("end", self.format_state(node.state))
            self.reached_text.insert("end", "\n")

    def show_path(self, node):
        self.path_text.delete("1.0", "end")

        path = []
        cur = node

        while cur is not None:
            path.append(cur)
            cur = cur.parent

        path.reverse()

        self.path_text.insert("end", f"Tổng số bước di chuyển: {len(path) - 1}\n")
        self.path_text.insert("end", f"h(kết quả) = Manhattan = {node.h_cost}\n")
        self.path_text.insert("end", f"Value(kết quả) = {node.value}\n")

        if node.state == self.goal_state:
            self.path_text.insert("end", "Kết quả: Đã tìm thấy GOAL.\n\n")
        else:
            self.path_text.insert(
                "end",
                "Kết quả: Dừng ở cực đại cục bộ, chưa chắc là GOAL.\n\n"
            )

        for i, n in enumerate(path):
            parent_name = n.parent.name if n.parent is not None else "None"

            if i == 0:
                self.path_text.insert(
                    "end",
                    f"STEP {i}: {n.name} | parent={parent_name} | START | "
                    f"h={n.h_cost} | value={n.value}\n"
                )
            else:
                self.path_text.insert(
                    "end",
                    f"STEP {i}: {n.name} | parent={parent_name} | action={n.action} | "
                    f"h={n.h_cost} | value={n.value}\n"
                )

            self.path_text.insert("end", self.format_state(n.state))
            self.path_text.insert("end", "\n")

    def show_log(self, message):
        self.log_text.insert("end", message + "\n")
        self.log_text.see("end")

    def format_state(self, state):
        lines = []

        for i in range(0, 9, 3):
            row = state[i:i + 3]
            line = " ".join(str(x) if x != 0 else "_" for x in row)
            lines.append(line)

        return "\n".join(lines) + "\n"


if __name__ == "__main__":
    app = SteepestHillClimbing8PuzzleApp()
    app.mainloop()