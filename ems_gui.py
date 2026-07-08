"""
Employee Management System — Modernized Tabbed UI
=================================================
Strictly compatible with your original ems_engine.cpp backend protocol.
"""

import customtkinter as ctk
from tkinter import ttk, messagebox
import subprocess
import sys
import os
import threading

# ---- Locate Backend ------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if sys.platform.startswith("win"):
    ENGINE_PATH = os.path.join(BASE_DIR, "ems_engine.exe")
else:
    ENGINE_PATH = os.path.join(BASE_DIR, "ems_engine")


class EngineClient:
    """Communicates flawlessly with the untouched C++ backend engine."""
    def __init__(self, path):
        if not os.path.isfile(path):
            raise FileNotFoundError(f"Backend engine not found at:\n{path}")
        self.proc = subprocess.Popen(
            [path],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
        )
        self._lock = threading.Lock()

    def command(self, line: str):
        with self._lock:
            self.proc.stdin.write(line + "\n")
            self.proc.stdin.flush()
            lines = []
            while True:
                raw = self.proc.stdout.readline()
                if raw == "":
                    raise RuntimeError("Backend engine terminated unexpectedly.")
                raw = raw.rstrip("\n")
                if raw == "END":
                    break
                lines.append(raw)
            return lines

    def add(self, emp_id, name, department, salary):
        resp = self.command(f"ADD|{emp_id}|{name}|{department}|{salary}")
        status, *rest = resp[0].split("|", 1)
        return status == "OK", rest[0] if rest else ""

    def list_all(self):
        resp = self.command("LIST")
        employees = []
        for line in resp:
            if line.startswith("EMP|"):
                _, eid, name, dept, salary = line.split("|", 4)
                employees.append((eid, name, dept, salary))
        return employees

    def search(self, emp_id):
        resp = self.command(f"SEARCH|{emp_id}")
        if resp and resp[0].startswith("FOUND|"):
            _, eid, name, dept, salary = resp[0].split("|", 4)
            return (eid, name, dept, salary)
        return None

    def delete(self, emp_id):
        resp = self.command(f"DELETE|{emp_id}")
        status, *rest = resp[0].split("|", 1)
        return status == "OK", rest[0] if rest else ""

    def close(self):
        try: self.command("EXIT")
        except: pass
        try: self.proc.terminate()
        except: pass


# ---- Modern UI Customization --------------------------------------------
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# Theme Palette
BG_MAIN = "#0f172a"      # Sleek slate-dark background
BG_CARD = "#1e293b"      # Contrasting card elements
ACCENT = "#3b82f6"       # Sharp blue interactive elements
SUCCESS = "#10b981"      # Emerald green highlights
DANGER = "#ef4444"       # Clean crimson error elements


class EMSApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("EMS - Control Dashboard")
        self.geometry("1100x720")
        self.minsize(950, 650)
        self.configure(fg_color=BG_MAIN)

        try:
            self.engine = EngineClient(ENGINE_PATH)
        except Exception as e:
            messagebox.showerror("Engine Connection Error", str(e))
            self.destroy()
            return

        self._build_interface()
        self._style_treeview()
        self.refresh_table()
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def _build_interface(self):
        # 1. Top Unified Header Row
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", padx=28, pady=(24, 12))
        
        ctk.CTkLabel(
            header_frame, text="Employee Management Workspace", 
            font=ctk.CTkFont(family="Inter", size=24, weight="bold")
        ).pack(side="left")
        
        self.status_badge = ctk.CTkLabel(
            header_frame, text="🟢 ENGINE READY", text_color=SUCCESS,
            font=ctk.CTkFont(size=12, weight="bold")
        )
        self.status_badge.pack(side="right")

        # 2. Workspace Body Grid Splitter
        workspace = ctk.CTkFrame(self, fg_color="transparent")
        workspace.pack(fill="both", expand=True, padx=28, pady=(0, 24))
        workspace.grid_columnconfigure(0, weight=6)  # Expanded Left Action Panel
        workspace.grid_columnconfigure(1, weight=4)  # Focused Query Panel
        workspace.grid_rowconfigure(0, weight=1)

        # ==================== LEFT CARD: CENTRAL HUB ====================
        ops_card = ctk.CTkFrame(workspace, fg_color=BG_CARD, corner_radius=14)
        ops_card.grid(row=0, column=0, sticky="nsew", padx=(0, 14))

        # Centralized Navigation Tabs
        self.tab_view = ctk.CTkTabview(ops_card, fg_color="transparent", segmented_button_selected_color=ACCENT)
        self.tab_view.pack(fill="both", expand=True, padx=14, pady=10)
        
        tab_directory = self.tab_view.add("📊 Active Employee Directory")
        tab_search = self.tab_view.add("🔍 Lookup & Drop")
        tab_add = self.tab_view.add("📝 Register Employee")

        # --- TAB 1: ACTIVE EMPLOYEE DIRECTORY ---
        tab_directory.grid_rowconfigure(1, weight=1)
        tab_directory.grid_columnconfigure(0, weight=1)

        directory_header = ctk.CTkFrame(tab_directory, fg_color="transparent")
        directory_header.grid(row=0, column=0, sticky="ew", pady=(4, 10))
        
        self.record_counter = ctk.CTkLabel(directory_header, text="0 Records Loaded", text_color="#94a3b8", font=ctk.CTkFont(size=13, weight="bold"))
        self.record_counter.pack(side="left", padx=4)

        ctk.CTkButton(directory_header, text="↺ Reload View", width=110, fg_color="#334155", hover_color="#475569", height=32, command=self.refresh_table).pack(side="right")

        tree_container = ctk.CTkFrame(tab_directory, fg_color="transparent")
        tree_container.grid(row=1, column=0, sticky="nsew")
        tree_container.grid_rowconfigure(0, weight=1)
        tree_container.grid_columnconfigure(0, weight=1)

        cols = ("id", "name", "dept", "salary")
        self.tree = ttk.Treeview(tree_container, columns=cols, show="headings", selectmode="browse")
        
        headers = {"id": "ID", "name": "Employee Identity", "dept": "Department Cluster", "salary": "Salary (USD)"}
        for c in cols:
            self.tree.heading(c, text=headers[c])
            self.tree.column(c, width=80 if c == "id" else 150, anchor="center" if c in ("id", "salary") else "w")

        scrollbar = ttk.Scrollbar(tree_container, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.bind("<<TreeviewSelect>>", self.on_interactive_row_select)

        # --- TAB 2: LOOKUP & DROP ---
        ctk.CTkLabel(tab_search, text="Target Action Identifier (ID)", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(10, 4))
        self.search_id_entry = ctk.CTkEntry(tab_search, placeholder_text="e.g. 101", height=38)
        self.search_id_entry.pack(fill="x", pady=4)

        search_btn_row = ctk.CTkFrame(tab_search, fg_color="transparent")
        search_btn_row.pack(fill="x", pady=10)
        
        ctk.CTkButton(search_btn_row, text="Run Search Query", fg_color=ACCENT, height=36, command=self.on_search).pack(side="left", expand=True, fill="x", padx=(0,6))
        ctk.CTkButton(search_btn_row, text="Delete Entry", fg_color=DANGER, hover_color="#b91c1c", height=36, command=self.on_delete).pack(side="right", expand=True, fill="x", padx=(6,0))

        # --- TAB 3: MANAGE REGISTRATION ---
        self.add_id = self._create_input_field(tab_add, "Assign ID Number")
        self.add_name = self._create_input_field(tab_add, "Employee Full Name")
        self.add_dept = self._create_input_field(tab_add, "Assigned Department")
        self.add_salary = self._create_input_field(tab_add, "Compensation / Salary")

        ctk.CTkButton(tab_add, text="Commit Record to System", fg_color=SUCCESS, hover_color="#047857", height=40, font=ctk.CTkFont(weight="bold"), command=self.on_add).pack(fill="x", pady=(18, 4))
        ctk.CTkButton(tab_add, text="Clear Entry Form", fg_color="transparent", border_width=1, border_color="#475569", height=32, command=self.clear_add_form).pack(fill="x", pady=4)

        # Bottom System Toast Banner
        self.toast_msg = ctk.CTkLabel(ops_card, text="", font=ctk.CTkFont(size=12, weight="normal"))
        self.toast_msg.pack(fill="x", side="bottom", pady=16)

        # ==================== RIGHT CARD: QUERY RESPONSES ====================
        data_card = ctk.CTkFrame(workspace, fg_color=BG_CARD, corner_radius=14)
        data_card.grid(row=0, column=1, sticky="nsew", padx=(14, 0))
        data_card.grid_rowconfigure(1, weight=1)
        data_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(data_card, text="Query Output Monitor", font=ctk.CTkFont(size=16, weight="bold")).grid(row=0, column=0, sticky="w", padx=20, pady=(20, 10))

        self.quick_result_box = ctk.CTkFrame(data_card, fg_color=BG_MAIN, corner_radius=10)
        self.quick_result_box.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 20))
        self.quick_result_box.pack_propagate(False)
        
        self.quick_result_label = ctk.CTkLabel(
            self.quick_result_box, text="Query output results will display here...", 
            text_color="#64748b", wraplength=350, font=ctk.CTkFont(slant="roman", size=13)
        )
        self.quick_result_label.pack(expand=True, fill="both", padx=15, pady=15)

    def _create_input_field(self, parent, label_text):
        ctk.CTkLabel(parent, text=label_text, font=ctk.CTkFont(size=12), text_color="#94a3b8").pack(anchor="w", pady=(6, 2))
        entry = ctk.CTkEntry(parent, height=36, corner_radius=6)
        entry.pack(fill="x")
        return entry

    def _style_treeview(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Treeview", background=BG_CARD, foreground="#f1f5f9", fieldbackground=BG_CARD, rowheight=34, borderwidth=0, font=("Segoe UI", 11))
        style.configure("Treeview.Heading", background="#334155", foreground="#f1f5f9", font=("Segoe UI", 11, "bold"), borderwidth=0)
        style.map("Treeview", background=[("selected", ACCENT)], foreground=[("selected", "#ffffff")])
        style.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])

    # ---- Component Event Handlers ----------------------------------------
    def trigger_toast(self, text, is_success=True):
        self.toast_msg.configure(text=text, text_color=SUCCESS if is_success else DANGER)

    def display_isolated_query_result(self, headline, body_details="", error_mode=False):
        """Displays data outputs prominently inside the monitoring terminal screen."""
        if error_mode:
            self.quick_result_label.configure(text=f"❌ {headline}", text_color=DANGER, font=ctk.CTkFont(weight="bold", size=14, slant="roman"))
        else:
            formatted_text = f"✨ {headline}\n\n{body_details}" if body_details else headline
            self.quick_result_label.configure(text=formatted_text, text_color="#e2e8f0", font=ctk.CTkFont(size=13, slant="roman"))

    def clear_add_form(self):
        for field in (self.add_id, self.add_name, self.add_dept, self.add_salary):
            field.delete(0, "end")

    def on_add(self):
        eid = self.add_id.get().strip()
        name = self.add_name.get().strip()
        dept = self.add_dept.get().strip()
        salary = self.add_salary.get().strip()

        if not (eid and name and dept and salary):
            self.trigger_toast("Submission Rejected: Complete all input fields.", is_success=False)
            return
        
        try:
            ok, msg = self.engine.add(eid, name, dept, float(salary))
            if ok:
                self.trigger_toast("Record successfully written to memory!", is_success=True)
                self.display_isolated_query_result("Record Saved Successfully", f"ID {eid}: {name} has been added.")
                self.clear_add_form()
                self.refresh_table()
            else:
                self.trigger_toast(msg, is_success=False)
                self.display_isolated_query_result("Registration Error", msg, error_mode=True)
        except Exception as ex:
            self._handle_engine_fault(ex)

    def on_search(self):
        eid = self.search_id_entry.get().strip()
        if not eid:
            self.display_isolated_query_result("Search Failure", "Specify an ID to query.", error_mode=True)
            return

        try:
            result = self.engine.search(eid)
            for row in self.tree.get_children(): self.tree.selection_remove(row)

            if result:
                _, name, dept, sal = result
                details = f"Name: {name}\n\nDepartment: {dept}\n\nSalary: ${float(sal):,.2f}"
                self.display_isolated_query_result(f"Found Match (ID: {eid})", details)
                
                # Highlight item inside directory treeview behind the scenes
                for item in self.tree.get_children():
                    if self.tree.item(item, "values")[0] == eid:
                        self.tree.selection_set(item)
                        self.tree.see(item)
                        break
            else:
                self.display_isolated_query_result("Search Failure", f"No entry matched ID '{eid}'", error_mode=True)
        except Exception as ex:
            self._handle_engine_fault(ex)

    def on_delete(self):
        bytes_id = self.search_id_entry.get().strip()
        if not bytes_id:
            self.trigger_toast("Deletion failed: ID target required.", is_success=False)
            return

        if not messagebox.askyesno("Confirm Drop Target", f"Permanently drop record with ID: {bytes_id}?"):
            return

        try:
            ok, msg = self.engine.delete(bytes_id)
            if ok:
                self.trigger_toast("Target record destroyed successfully.", is_success=True)
                self.search_id_entry.delete(0, "end")
                self.display_isolated_query_result("Record Deleted", f"Employee with ID {bytes_id} has been wiped from memory.")
                self.refresh_table()
            else:
                self.trigger_toast(msg, is_success=False)
                self.display_isolated_query_result("Deletion Error", msg, error_mode=True)
        except Exception as ex:
            self._handle_engine_fault(ex)

    def on_interactive_row_select(self, _event):
        """When selecting directory rows directly, dynamically populates the query area."""
        selection = self.tree.selection()
        if not selection: return
        eid, name, dept, sal = self.tree.item(selection[0], "values")
        
        self.search_id_entry.delete(0, "end")
        self.search_id_entry.insert(0, eid)
        
        details = f"Name: {name}\n\nDepartment: {dept}\n\nSalary: ${float(sal):,.2f}"
        self.display_isolated_query_result(f"Inspecting Profile Node (ID: {eid})", details)

    def refresh_table(self):
        try:
            records = self.engine.list_all()
            for r in self.tree.get_children(): self.tree.delete(r)
            for item in records:
                self.tree.insert("", "end", values=item)
            self.record_counter.configure(text=f"{len(records)} Records Active")
        except Exception as ex:
            self._handle_engine_fault(ex)

    def _handle_engine_fault(self, error_message):
        self.status_badge.configure(text="🛑 PIPELINE FAULT", text_color=DANGER)
        messagebox.showerror("Pipeline Breakdown", f"Subprocess Core Failure:\n{error_message}")

    def on_close(self):
        self.engine.close()
        self.destroy()


if __name__ == "__main__":
    app = EMSApp()
    app.mainloop()
