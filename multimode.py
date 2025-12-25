# app_full.py
import customtkinter as ctk
from tkinter import ttk, messagebox
import mysql.connector

# -------------------- DATABASE CONFIGURATION --------------------
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'goldie2016',
    'database': 'transport_db',  # user confirmed 'transport'
    'connection_timeout': 5
}

# -------------------- DB CONNECT HELPER --------------------
def db_connect():
    """Establishes a connection to the database."""
    print("--- DEBUG: Attempting to connect to database...")
    try:
        conn = mysql.connector.connect(**db_config)
        print("--- DEBUG: Database connection SUCCESSFUL.")
        return conn
    except mysql.connector.Error as err:
        print(f"--- DEBUG: DATABASE ERROR: {err}")
        messagebox.showerror("Database Error", f"Failed to connect to database: {err}")
        return None

# -------------------- Update Student Window --------------------
class UpdateStudentWindow(ctk.CTkToplevel):
    def __init__(self, parent, student_data):
        super().__init__(parent)
        self.parent = parent
        self.s_id = student_data[0]
        self.title("Update Student")
        self.geometry("500x400")
        self.transient(parent)
        self.grab_set()

        main_frame = ctk.CTkFrame(self, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(main_frame, text="✏️ Edit Student Information",
                     font=("Arial", 20, "bold")).pack(pady=(0, 20))

        fields_frame = ctk.CTkFrame(main_frame)
        fields_frame.pack(fill="both", expand=True, pady=10)

        ctk.CTkLabel(fields_frame, text="Name:", font=("Arial", 12, "bold")).grid(row=0, column=0, padx=15, pady=12, sticky="e")
        self.name_entry = ctk.CTkEntry(fields_frame, width=280, height=35)
        self.name_entry.grid(row=0, column=1, padx=15, pady=12)
        self.name_entry.insert(0, student_data[1])

        ctk.CTkLabel(fields_frame, text="University:", font=("Arial", 12, "bold")).grid(row=1, column=0, padx=15, pady=12, sticky="e")
        self.univ_entry = ctk.CTkEntry(fields_frame, width=280, height=35)
        self.univ_entry.grid(row=1, column=1, padx=15, pady=12)
        self.univ_entry.insert(0, student_data[2])

        ctk.CTkLabel(fields_frame, text="Phone:", font=("Arial", 12, "bold")).grid(row=2, column=0, padx=15, pady=12, sticky="e")
        self.phone_entry = ctk.CTkEntry(fields_frame, width=280, height=35)
        self.phone_entry.grid(row=2, column=1, padx=15, pady=12)
        self.phone_entry.insert(0, student_data[3])

        ctk.CTkLabel(fields_frame, text="Email:", font=("Arial", 12, "bold")).grid(row=3, column=0, padx=15, pady=12, sticky="e")
        self.email_entry = ctk.CTkEntry(fields_frame, width=280, height=35)
        self.email_entry.grid(row=3, column=1, padx=15, pady=12)
        self.email_entry.insert(0, student_data[4])

        save_button = ctk.CTkButton(main_frame, text="💾 Save Changes",
                                    command=self.save_student_updates,
                                    height=40, font=("Arial", 13, "bold"),
                                    fg_color="#2E7D32", hover_color="#1B5E20")
        save_button.pack(pady=20)

    def save_student_updates(self):
        conn = db_connect()
        if conn:
            try:
                cursor = conn.cursor()
                query = "UPDATE student SET s_name = %s, s_univ = %s, phone_number = %s, s_email = %s WHERE s_id = %s"
                args = (self.name_entry.get(), self.univ_entry.get(), self.phone_entry.get(), self.email_entry.get(), self.s_id)
                cursor.execute(query, args)
                conn.commit()
                messagebox.showinfo("Success", "Student updated successfully!")
                self.parent.refresh_student_list()
                self.destroy()
            except mysql.connector.Error as err:
                messagebox.showerror("Database Error", f"Error: {err}")
            finally:
                cursor.close()
                conn.close()

# -------------------- Update Fare Window (mode change supported) --------------------
class UpdateFareWindow(ctk.CTkToplevel):
    def __init__(self, parent, fare_data):
        """
        fare_data corresponds to columns loaded in refresh_fares_list:
        (fid, s_id, s_name, mode_name, amount, status, due_date)
        """
        super().__init__(parent)
        self.parent = parent
        self.fid = fare_data[0]
        self.title("Update Fare")
        self.geometry("480x420")
        self.transient(parent)
        self.grab_set()

        # Load modes
        conn = db_connect()
        modes = []
        mode_dict = {}
        try:
            if conn:
                cursor = conn.cursor()
                cursor.execute("SELECT mode_id, mode_name FROM mode")
                modes = cursor.fetchall()
                mode_dict = {m[1]: m[0] for m in modes}
        except mysql.connector.Error as err:
            print("Error loading modes:", err)
            messagebox.showwarning("Warning", f"Could not load modes: {err}")
        finally:
            try:
                cursor.close()
                conn.close()
            except:
                pass

        mode_names = [m[1] for m in modes] if modes else []

        # UI
        main_frame = ctk.CTkFrame(self, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(main_frame, text="💳 Edit Fare Information", font=("Arial", 18, "bold")).pack(pady=(0, 12))

        fields_frame = ctk.CTkFrame(main_frame)
        fields_frame.pack(fill="both", expand=True, pady=6)

        # Amount
        ctk.CTkLabel(fields_frame, text="Amount:", font=("Arial", 12, "bold")).grid(row=0, column=0, padx=10, pady=8, sticky="e")
        self.amount_entry = ctk.CTkEntry(fields_frame, width=260, height=32)
        self.amount_entry.grid(row=0, column=1, padx=10, pady=8)
        self.amount_entry.insert(0, str(fare_data[4]) if fare_data[4] is not None else "")

        # Status
        ctk.CTkLabel(fields_frame, text="Status:", font=("Arial", 12, "bold")).grid(row=1, column=0, padx=10, pady=8, sticky="e")
        self.status_var = ctk.StringVar(value=fare_data[5] if fare_data[5] else "Pending")
        status_menu = ctk.CTkOptionMenu(fields_frame, variable=self.status_var,
                                       values=["Paid", "Pending", "Overdue"],
                                       width=260, height=32)
        status_menu.grid(row=1, column=1, padx=10, pady=8)

        # Mode dropdown (new)
        ctk.CTkLabel(fields_frame, text="Mode of Transport:", font=("Arial", 12, "bold")).grid(row=2, column=0, padx=10, pady=8, sticky="e")
        default_mode_name = fare_data[3] if (fare_data[3] and fare_data[3] in mode_names) else (mode_names[0] if mode_names else "")
        self.mode_var = ctk.StringVar(value=default_mode_name)
        if mode_names:
            mode_menu = ctk.CTkOptionMenu(fields_frame, variable=self.mode_var, values=mode_names, width=260, height=32)
            mode_menu.grid(row=2, column=1, padx=10, pady=8)
        else:
            self.mode_entry = ctk.CTkEntry(fields_frame, width=260, height=32)
            self.mode_entry.grid(row=2, column=1, padx=10, pady=8)
            self.mode_entry.insert(0, fare_data[3] if fare_data[3] else "")

        # Due date
        ctk.CTkLabel(fields_frame, text="Due Date (YYYY-MM-DD):", font=("Arial", 12, "bold")).grid(row=3, column=0, padx=10, pady=8, sticky="e")
        self.due_date_entry = ctk.CTkEntry(fields_frame, width=260, height=32, placeholder_text="YYYY-MM-DD")
        self.due_date_entry.grid(row=3, column=1, padx=10, pady=8)
        self.due_date_entry.insert(0, str(fare_data[6]) if fare_data[6] else "")

        save_button = ctk.CTkButton(main_frame, text="💾 Save Changes",
                                    command=lambda: self.save_fare_updates(mode_dict),
                                    height=40, font=("Arial", 13, "bold"),
                                    fg_color="#2E7D32", hover_color="#1B5E20")
        save_button.pack(pady=12)

        cancel_button = ctk.CTkButton(main_frame, text="Close", command=self.destroy,
                                     height=36, font=("Arial", 12))
        cancel_button.pack()

    def save_fare_updates(self, mode_dict):
        conn = db_connect()
        if conn:
            try:
                cursor = conn.cursor()
                # Determine selected mode_id
                if hasattr(self, 'mode_var'):
                    selected_mode_name = self.mode_var.get()
                    mode_id = mode_dict.get(selected_mode_name)
                else:
                    selected_mode_name = self.mode_entry.get().strip()
                    mode_id = mode_dict.get(selected_mode_name)

                query = "UPDATE fare SET amount = %s, status = %s, due_date = %s, mode_id = %s WHERE fid = %s"
                args = (self.amount_entry.get(), self.status_var.get(), self.due_date_entry.get() or None, mode_id, self.fid)
                cursor.execute(query, args)
                conn.commit()

                messagebox.showinfo("Success", "Fare updated successfully!")
                try:
                    self.parent.refresh_fares_list()
                except Exception as e:
                    print("⚠️ Could not refresh fares list:", e)
                self.destroy()
            except mysql.connector.Error as err:
                messagebox.showerror("Database Error", f"Error: {err}")
            finally:
                cursor.close()
                conn.close()

# -------------------- Update Route Window --------------------
class UpdateRouteWindow(ctk.CTkToplevel):
    def __init__(self, parent, route_data):
        super().__init__(parent)
        self.parent = parent
        self.route_id = route_data[0]
        self.title("Update Route")
        self.geometry("500x500")
        self.transient(parent)
        self.grab_set()

        main_frame = ctk.CTkFrame(self, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(main_frame, text="🚌 Edit Route Information",
                    font=("Arial", 20, "bold")).pack(pady=(0, 20))

        fields_frame = ctk.CTkFrame(main_frame)
        fields_frame.pack(fill="both", expand=True, pady=10)

        ctk.CTkLabel(fields_frame, text="Route Number:", font=("Arial", 12, "bold")).grid(row=0, column=0, padx=15, pady=12, sticky="e")
        self.route_num_entry = ctk.CTkEntry(fields_frame, width=280, height=35)
        self.route_num_entry.grid(row=0, column=1, padx=15, pady=12)
        self.route_num_entry.insert(0, route_data[1])

        ctk.CTkLabel(fields_frame, text="Source:", font=("Arial", 12, "bold")).grid(row=1, column=0, padx=15, pady=12, sticky="e")
        self.source_entry = ctk.CTkEntry(fields_frame, width=280, height=35)
        self.source_entry.grid(row=1, column=1, padx=15, pady=12)
        self.source_entry.insert(0, route_data[2])

        ctk.CTkLabel(fields_frame, text="Destination:", font=("Arial", 12, "bold")).grid(row=2, column=0, padx=15, pady=12, sticky="e")
        self.dest_entry = ctk.CTkEntry(fields_frame, width=280, height=35)
        self.dest_entry.grid(row=2, column=1, padx=15, pady=12)
        self.dest_entry.insert(0, route_data[3])

        ctk.CTkLabel(fields_frame, text="Distance (km):", font=("Arial", 12, "bold")).grid(row=3, column=0, padx=15, pady=12, sticky="e")
        self.distance_entry = ctk.CTkEntry(fields_frame, width=280, height=35)
        self.distance_entry.grid(row=3, column=1, padx=15, pady=12)
        self.distance_entry.insert(0, route_data[4])

        ctk.CTkLabel(fields_frame, text="Est. Time (min):", font=("Arial", 12, "bold")).grid(row=4, column=0, padx=15, pady=12, sticky="e")
        self.time_entry = ctk.CTkEntry(fields_frame, width=280, height=35)
        self.time_entry.grid(row=4, column=1, padx=15, pady=12)
        self.time_entry.insert(0, route_data[5])

        save_button = ctk.CTkButton(main_frame, text="💾 Save Changes",
                                   command=self.save_route_updates,
                                   height=40, font=("Arial", 13, "bold"),
                                   fg_color="#2E7D32", hover_color="#1B5E20")
        save_button.pack(pady=20)

    def save_route_updates(self):
        conn = db_connect()
        if conn:
            try:
                cursor = conn.cursor()
                query = """UPDATE routeinfo SET route_number = %s, source = %s, destination = %s,
                          distance = %s, estimated_time = %s WHERE route_id = %s"""
                args = (self.route_num_entry.get(), self.source_entry.get(), self.dest_entry.get(),
                       self.distance_entry.get(), self.time_entry.get(), self.route_id)
                cursor.execute(query, args)
                conn.commit()
                messagebox.showinfo("Success", "Route updated successfully!")
                self.parent.refresh_routes_list()
                self.destroy()
            except mysql.connector.Error as err:
                messagebox.showerror("Database Error", f"Error: {err}")
            finally:
                cursor.close()
                conn.close()

# -------------------- ManageRouteStopsWindow --------------------
class ManageRouteStopsWindow(ctk.CTkToplevel):
    def __init__(self, parent, route_data):
        super().__init__(parent)
        self.parent = parent
        self.route_id = route_data[0]
        self.route_number = route_data[1]
        self.title(f"Manage Stops - Route {self.route_number}")
        self.geometry("900x600")
        self.transient(parent)
        self.grab_set()

        main_frame = ctk.CTkFrame(self, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(main_frame, text=f"🗺️ Route {self.route_number} - Stop Management",
                    font=("Arial", 20, "bold")).pack(pady=(0, 20))

        # Current Stops Section
        current_frame = ctk.CTkFrame(main_frame, fg_color="#2b2b2b", corner_radius=10)
        current_frame.pack(fill="both", expand=True, pady=10)

        ctk.CTkLabel(current_frame, text="Current Stops (in sequence)",
                    font=("Arial", 14, "bold")).pack(pady=10)

        tree_frame = ctk.CTkFrame(current_frame, fg_color="transparent")
        tree_frame.pack(fill="both", expand=True, padx=15, pady=10)

        cols = ('Sequence', 'Stop ID', 'Stop Name', 'Location', 'Type')
        self.stops_tree = ttk.Treeview(tree_frame, columns=cols, show='headings', height=8)
        for col in cols:
            self.stops_tree.heading(col, text=col)
            if col == 'Location':
                self.stops_tree.column(col, width=250)
            else:
                self.stops_tree.column(col, width=120)
        self.stops_tree.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.stops_tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.stops_tree.configure(yscrollcommand=scrollbar.set)

        # Buttons for current stops
        current_btn_frame = ctk.CTkFrame(current_frame, fg_color="transparent")
        current_btn_frame.pack(fill="x", padx=15, pady=10)

        remove_btn = ctk.CTkButton(current_btn_frame, text="🗑️ Remove Selected Stop",
                                   command=self.remove_stop,
                                   height=35, font=("Arial", 11, "bold"),
                                   fg_color="#D32F2F", hover_color="#B71C1C")
        remove_btn.pack(side="left", expand=True, padx=5)

        reorder_btn = ctk.CTkButton(current_btn_frame, text="🔄 Change Sequence",
                                    command=self.change_sequence,
                                    height=35, font=("Arial", 11, "bold"),
                                    fg_color="#F57C00", hover_color="#E65100")
        reorder_btn.pack(side="left", expand=True, padx=5)

        # Add Stop Section
        add_frame = ctk.CTkFrame(main_frame, fg_color="#2b2b2b", corner_radius=10)
        add_frame.pack(fill="x", pady=10)

        ctk.CTkLabel(add_frame, text="➕ Add New Stop to Route",
                    font=("Arial", 14, "bold")).pack(pady=10)

        fields_frame = ctk.CTkFrame(add_frame, fg_color="transparent")
        fields_frame.pack(pady=10)

        ctk.CTkLabel(fields_frame, text="Select Stop:", font=("Arial", 11, "bold")).grid(row=0, column=0, padx=10, pady=8, sticky="e")
        self.available_stops = self.get_available_stops()
        self.stop_var = ctk.StringVar(value=self.available_stops[0] if self.available_stops else "No stops available")
        stop_menu = ctk.CTkOptionMenu(fields_frame, variable=self.stop_var,
                                      values=self.available_stops,
                                      width=300, height=35)
        stop_menu.grid(row=0, column=1, padx=10, pady=8)

        ctk.CTkLabel(fields_frame, text="Sequence Order:", font=("Arial", 11, "bold")).grid(row=1, column=0, padx=10, pady=8, sticky="e")
        self.seq_entry = ctk.CTkEntry(fields_frame, placeholder_text="1, 2, 3...", width=300, height=35)
        self.seq_entry.grid(row=1, column=1, padx=10, pady=8)

        add_stop_btn = ctk.CTkButton(add_frame, text="➕ Add Stop to Route",
                                     command=self.add_stop_to_route,
                                     height=38, font=("Arial", 12, "bold"),
                                     fg_color="#2E7D32", hover_color="#1B5E20")
        add_stop_btn.pack(pady=15)

        self.refresh_stops_list()

    def get_available_stops(self):
        conn = db_connect()
        stops = []
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute("SELECT stop_id, stop_name, location FROM stop ORDER BY stop_name")
                stops = [f"{row[0]}: {row[1]} ({row[2] or 'No location'})" for row in cursor.fetchall()]
            except mysql.connector.Error as err:
                print(f"Error fetching stops: {err}")
            finally:
                cursor.close()
                conn.close()
        return stops if stops else ["No stops available"]

    def refresh_stops_list(self):
        for i in self.stops_tree.get_children():
            self.stops_tree.delete(i)

        conn = db_connect()
        if conn:
            try:
                cursor = conn.cursor()
                query = """
                SELECT rs.seq_order, s.stop_id, s.stop_name, s.location, s.type
                FROM route_stop rs
                JOIN stop s ON rs.stop_id = s.stop_id
                WHERE rs.route_id = %s
                ORDER BY rs.seq_order
                """
                cursor.execute(query, (self.route_id,))
                for row in cursor.fetchall():
                    self.stops_tree.insert("", "end", values=row)
            except mysql.connector.Error as err:
                messagebox.showerror("Database Error", f"Error: {err}")
            finally:
                cursor.close()
                conn.close()

    def add_stop_to_route(self):
        if not self.available_stops or self.available_stops[0] == "No stops available":
            messagebox.showwarning("No Stops", "No stops available in database.")
            return

        selected = self.stop_var.get()
        if selected == "No stops available":
            messagebox.showwarning("No Selection", "Please select a stop.")
            return

        stop_id = int(selected.split(':')[0])
        seq_order = self.seq_entry.get()

        if not seq_order.isdigit():
            messagebox.showwarning("Input Error", "Sequence order must be a number.")
            return

        conn = db_connect()
        if conn:
            try:
                cursor = conn.cursor()
                query = "INSERT INTO route_stop (route_id, stop_id, seq_order) VALUES (%s, %s, %s)"
                cursor.execute(query, (self.route_id, stop_id, int(seq_order)))
                conn.commit()
                messagebox.showinfo("Success", "Stop added to route successfully!")
                self.refresh_stops_list()
                self.seq_entry.delete(0, 'end')
            except mysql.connector.Error as err:
                if err.errno == 1062:
                    messagebox.showerror("Error", "This stop is already on this route or sequence order is duplicate!")
                else:
                    messagebox.showerror("Database Error", f"Error: {err}")
            finally:
                cursor.close()
                conn.close()

    def remove_stop(self):
        selected_item = self.stops_tree.focus()
        if not selected_item:
            messagebox.showwarning("No Selection", "Please select a stop to remove.")
            return

        stop_data = self.stops_tree.item(selected_item)['values']
        stop_id = stop_data[1]
        stop_name = stop_data[2]

        if not messagebox.askyesno("Confirm Remove", f"Remove '{stop_name}' from this route?"):
            return

        conn = db_connect()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM route_stop WHERE route_id = %s AND stop_id = %s",
                               (self.route_id, stop_id))
                conn.commit()
                messagebox.showinfo("Success", "Stop removed from route.")
                self.refresh_stops_list()
            except mysql.connector.Error as err:
                messagebox.showerror("Database Error", f"Error: {err}")
            finally:
                cursor.close()
                conn.close()

    def change_sequence(self):
        selected_item = self.stops_tree.focus()
        if not selected_item:
            messagebox.showwarning("No Selection", "Please select a stop to reorder.")
            return

        stop_data = self.stops_tree.item(selected_item)['values']
        stop_id = stop_data[1]
        current_seq = stop_data[0]

        dialog = ctk.CTkInputDialog(text=f"Current sequence: {current_seq}\nEnter new sequence order:",
                                    title="Change Sequence")
        new_seq = dialog.get_input()

        if new_seq and new_seq.isdigit():
            conn = db_connect()
            if conn:
                try:
                    cursor = conn.cursor()
                    cursor.execute("UPDATE route_stop SET seq_order = %s WHERE route_id = %s AND stop_id = %s",
                                   (int(new_seq), self.route_id, stop_id))
                    conn.commit()
                    messagebox.showinfo("Success", "Sequence updated!")
                    self.refresh_stops_list()
                except mysql.connector.Error as err:
                    messagebox.showerror("Database Error", f"Error: {err}")
                finally:
                    cursor.close()
                    conn.close()
        elif new_seq:
            messagebox.showwarning("Input Error", "Please enter a valid number.")

# -------------------- ManageStopsWindow --------------------
class ManageStopsWindow(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.title("Stop Management")
        self.geometry("800x600")
        self.transient(parent)
        self.grab_set()

        main_frame = ctk.CTkFrame(self, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(main_frame, text="🚏 Stop Management",
                    font=("Arial", 20, "bold")).pack(pady=(0, 20))

        # Add Stop Section
        add_frame = ctk.CTkFrame(main_frame, fg_color="#2b2b2b", corner_radius=10)
        add_frame.pack(fill="x", pady=10)

        ctk.CTkLabel(add_frame, text="➕ Add New Stop",
                    font=("Arial", 14, "bold")).pack(pady=10)

        fields_frame = ctk.CTkFrame(add_frame, fg_color="transparent")
        fields_frame.pack(pady=10)

        ctk.CTkLabel(fields_frame, text="Stop ID:", font=("Arial", 11, "bold")).grid(row=0, column=0, padx=10, pady=8, sticky="e")
        self.stop_id_entry = ctk.CTkEntry(fields_frame, width=200, height=35)
        self.stop_id_entry.grid(row=0, column=1, padx=10, pady=8)

        ctk.CTkLabel(fields_frame, text="Stop Name:", font=("Arial", 11, "bold")).grid(row=1, column=0, padx=10, pady=8, sticky="e")
        self.stop_name_entry = ctk.CTkEntry(fields_frame, width=200, height=35)
        self.stop_name_entry.grid(row=1, column=1, padx=10, pady=8)

        ctk.CTkLabel(fields_frame, text="Location:", font=("Arial", 11, "bold")).grid(row=2, column=0, padx=10, pady=8, sticky="e")
        self.location_entry = ctk.CTkEntry(fields_frame, width=200, height=35)
        self.location_entry.grid(row=2, column=1, padx=10, pady=8)

        ctk.CTkLabel(fields_frame, text="Type:", font=("Arial", 11, "bold")).grid(row=3, column=0, padx=10, pady=8, sticky="e")
        self.type_var = ctk.StringVar(value="Bus Stop")
        type_menu = ctk.CTkOptionMenu(fields_frame, variable=self.type_var,
                                      values=["Bus Stop", "Train Station", "Metro Station", "Junction"],
                                      width=200, height=35)
        type_menu.grid(row=3, column=1, padx=10, pady=8)

        add_btn = ctk.CTkButton(add_frame, text="➕ Add Stop",
                               command=self.add_stop,
                               height=38, font=("Arial", 12, "bold"),
                               fg_color="#2E7D32", hover_color="#1B5E20")
        add_btn.pack(pady=15)

        # Display Stops Section
        display_frame = ctk.CTkFrame(main_frame, fg_color="#2b2b2b", corner_radius=10)
        display_frame.pack(fill="both", expand=True, pady=10)

        ctk.CTkLabel(display_frame, text="📋 All Stops",
                    font=("Arial", 14, "bold")).pack(pady=10)

        tree_frame = ctk.CTkFrame(display_frame, fg_color="transparent")
        tree_frame.pack(fill="both", expand=True, padx=15, pady=10)

        cols = ('Stop ID', 'Stop Name', 'Location', 'Type', 'Routes Count')
        self.stops_tree = ttk.Treeview(tree_frame, columns=cols, show='headings', height=10)
        for col in cols:
            self.stops_tree.heading(col, text=col)
            if col == 'Location':
                self.stops_tree.column(col, width=250)
            else:
                self.stops_tree.column(col, width=120)
        self.stops_tree.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.stops_tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.stops_tree.configure(yscrollcommand=scrollbar.set)

        btn_frame = ctk.CTkFrame(display_frame, fg_color="transparent")
        btn_frame.pack(fill="x", padx=15, pady=(0, 15))

        delete_btn = ctk.CTkButton(btn_frame, text="🗑️ Delete Stop",
                                   command=self.delete_stop,
                                   height=35, font=("Arial", 11, "bold"),
                                   fg_color="#D32F2F", hover_color="#B71C1C")
        delete_btn.pack(side="left", expand=True, padx=5)

        self.refresh_stops_list()

    def add_stop(self):
        stop_id = self.stop_id_entry.get()
        stop_name = self.stop_name_entry.get()
        location = self.location_entry.get()
        stop_type = self.type_var.get()

        if not stop_id or not stop_name:
            messagebox.showwarning("Input Error", "Stop ID and Name are required.")
            return

        if not stop_id.isdigit():
            messagebox.showwarning("Input Error", "Stop ID must be a number.")
            return

        conn = db_connect()
        if conn:
            try:
                cursor = conn.cursor()
                query = "INSERT INTO stop (stop_id, stop_name, location, type) VALUES (%s, %s, %s, %s)"
                cursor.execute(query, (int(stop_id), stop_name, location if location else None, stop_type))
                conn.commit()
                messagebox.showinfo("Success", "Stop added successfully!")
                self.refresh_stops_list()
                self.stop_id_entry.delete(0, 'end')
                self.stop_name_entry.delete(0, 'end')
                self.location_entry.delete(0, 'end')
            except mysql.connector.Error as err:
                if err.errno == 1062:
                    messagebox.showerror("Error", "Stop ID already exists!")
                else:
                    messagebox.showerror("Database Error", f"Error: {err}")
            finally:
                cursor.close()
                conn.close()

    def refresh_stops_list(self):
        for i in self.stops_tree.get_children():
            self.stops_tree.delete(i)

        conn = db_connect()
        if conn:
            try:
                cursor = conn.cursor()
                query = """
                SELECT s.stop_id, s.stop_name, s.location, s.type,
                       COUNT(rs.route_id) as route_count
                FROM stop s
                LEFT JOIN route_stop rs ON s.stop_id = rs.stop_id
                GROUP BY s.stop_id, s.stop_name, s.location, s.type
                ORDER BY s.stop_name
                """
                cursor.execute(query)
                for row in cursor.fetchall():
                    self.stops_tree.insert("", "end", values=row)
            except mysql.connector.Error as err:
                messagebox.showerror("Database Error", f"Error: {err}")
            finally:
                cursor.close()
                conn.close()

    def delete_stop(self):
        selected_item = self.stops_tree.focus()
        if not selected_item:
            messagebox.showwarning("No Selection", "Please select a stop to delete.")
            return
        stop_data = self.stops_tree.item(selected_item)['values']
        stop_id = stop_data[0]
        stop_name = stop_data[1]
        route_count = stop_data[4]

        if route_count > 0:
            messagebox.showerror("Cannot Delete",
                               f"This stop is used by {route_count} route(s). Remove it from all routes first.")
            return

        if not messagebox.askyesno("Confirm Delete", f"Delete stop '{stop_name}'?"):
            return

        conn = db_connect()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM stop WHERE stop_id = %s", (stop_id,))
                conn.commit()
                messagebox.showinfo("Success", "Stop deleted successfully.")
                self.refresh_stops_list()
            except mysql.connector.Error as err:
                messagebox.showerror("Database Error", f"Error: {err}")
            finally:
                cursor.close()
                conn.close()

# -------------------- MAIN APPLICATION --------------------
class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        print("--- DEBUG: Initializing App window...")

        self.title("🎓 Student Transport Management System")
        self.geometry("1000x750")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        # Header
        header = ctk.CTkFrame(self, height=60, fg_color="#1a1a1a")
        header.pack(fill="x", padx=0, pady=0)
        ctk.CTkLabel(header, text="🎓 Student Transport Management",
                    font=("Arial", 24, "bold")).pack(pady=15)

        self.tab_view = ctk.CTkTabview(self, width=980, height=670)
        self.tab_view.pack(padx=10, pady=10)
        self.tab_view.add("👥 Students")
        self.tab_view.add("💰 Fares")
        self.tab_view.add("🚌 Routes")
        self.tab_view.add("🛠️ Utilities")
        self.tab_view.add("📊 Reports")

        print("--- DEBUG: Populating tabs...")
        self.create_student_tab()
        self.create_fares_tab()
        self.create_routes_management_tab()
        self.create_utilities_tab()
        self.create_reporting_tab()
        print("--- DEBUG: Tab population complete.")

    # -------------------- Students Tab --------------------
    def create_student_tab(self):
        print("--- DEBUG: Creating Student Tab...")
        student_tab = self.tab_view.tab("👥 Students")
        
        # Main container with two columns
        main_container = ctk.CTkFrame(student_tab, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=15, pady=15)
        
        # LEFT SIDE - Add Student Form
        add_frame = ctk.CTkFrame(main_container, fg_color="#2b2b2b", corner_radius=15)
        add_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        ctk.CTkLabel(add_frame, text="➕ Add New Student",
                    font=("Arial", 18, "bold")).pack(pady=15)
        
        # Scrollable form frame
        form_scroll = ctk.CTkScrollableFrame(add_frame, fg_color="transparent")
        form_scroll.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        
        # Student ID
        ctk.CTkLabel(form_scroll, text="Student ID:", font=("Arial", 11, "bold")).pack(anchor="w", padx=5, pady=(10, 2))
        self.s_id_entry = ctk.CTkEntry(form_scroll, placeholder_text="", height=32)
        self.s_id_entry.pack(fill="x", padx=5, pady=(0, 10))
        
        # Full Name
        ctk.CTkLabel(form_scroll, text="Full Name:", font=("Arial", 11, "bold")).pack(anchor="w", padx=5, pady=(0, 2))
        self.s_name_entry = ctk.CTkEntry(form_scroll, placeholder_text="", height=32)
        self.s_name_entry.pack(fill="x", padx=5, pady=(0, 10))
        
        # University
        ctk.CTkLabel(form_scroll, text="University:", font=("Arial", 11, "bold")).pack(anchor="w", padx=5, pady=(0, 2))
        self.s_univ_entry = ctk.CTkEntry(form_scroll, placeholder_text="", height=32)
        self.s_univ_entry.pack(fill="x", padx=5, pady=(0, 10))
        
        # Phone
        ctk.CTkLabel(form_scroll, text="Phone:", font=("Arial", 11, "bold")).pack(anchor="w", padx=5, pady=(0, 2))
        self.s_phone_entry = ctk.CTkEntry(form_scroll, placeholder_text="", height=32)
        self.s_phone_entry.pack(fill="x", padx=5, pady=(0, 10))
        
        # Email
        ctk.CTkLabel(form_scroll, text="Email:", font=("Arial", 11, "bold")).pack(anchor="w", padx=5, pady=(0, 2))
        self.s_email_entry = ctk.CTkEntry(form_scroll, placeholder_text="", height=32)
        self.s_email_entry.pack(fill="x", padx=5, pady=(0, 10))
        
        # DOB
        ctk.CTkLabel(form_scroll, text="Date of Birth:", font=("Arial", 11, "bold")).pack(anchor="w", padx=5, pady=(0, 2))
        self.s_dob_entry = ctk.CTkEntry(form_scroll, placeholder_text="YYYY-MM-DD", height=32)
        self.s_dob_entry.pack(fill="x", padx=5, pady=(0, 10))
        
        # Separator
        separator1 = ctk.CTkFrame(form_scroll, height=2, fg_color="#444444")
        separator1.pack(fill="x", padx=5, pady=15)
        
        ctk.CTkLabel(form_scroll, text="💳 Fare Details (Optional)", 
                    font=("Arial", 14, "bold")).pack(anchor="w", padx=5, pady=(5, 10))
        
        # Mode
        ctk.CTkLabel(form_scroll, text="Transport Mode:", font=("Arial", 11, "bold")).pack(anchor="w", padx=5, pady=(0, 2))
        self.student_modes = self.get_modes_list()
        self.student_mode_var = ctk.StringVar(value=self.student_modes[0] if self.student_modes else "Bus")
        mode_menu = ctk.CTkOptionMenu(form_scroll, variable=self.student_mode_var, 
                                    values=self.student_modes, height=32)
        mode_menu.pack(fill="x", padx=5, pady=(0, 10))
        
        # Fare Amount
        ctk.CTkLabel(form_scroll, text="Fare Amount:", font=("Arial", 11, "bold")).pack(anchor="w", padx=5, pady=(0, 2))
        self.fare_amount_entry = ctk.CTkEntry(form_scroll, placeholder_text="e.g., 500", height=32)
        self.fare_amount_entry.pack(fill="x", padx=5, pady=(0, 10))
        
        # Fare Status
        ctk.CTkLabel(form_scroll, text="Fare Status:", font=("Arial", 11, "bold")).pack(anchor="w", padx=5, pady=(0, 2))
        self.fare_status_var = ctk.StringVar(value="Pending")
        status_menu = ctk.CTkOptionMenu(form_scroll, variable=self.fare_status_var,
                                        values=["Paid", "Pending", "Overdue"], height=32)
        status_menu.pack(fill="x", padx=5, pady=(0, 10))
        
        # Due Date
        ctk.CTkLabel(form_scroll, text="Due Date:", font=("Arial", 11, "bold")).pack(anchor="w", padx=5, pady=(0, 2))
        self.fare_due_date_entry = ctk.CTkEntry(form_scroll, placeholder_text="YYYY-MM-DD", height=32)
        self.fare_due_date_entry.pack(fill="x", padx=5, pady=(0, 10))

        # Route Assignment (new)
        ctk.CTkLabel(form_scroll, text="Assign Route (Optional):", font=("Arial", 11, "bold")).pack(anchor="w", padx=5, pady=(10, 2))
        self.student_routes = self.get_routes()
        self.student_route_var = ctk.StringVar(value=self.student_routes[0] if self.student_routes else "No routes available")
        route_menu = ctk.CTkOptionMenu(form_scroll, variable=self.student_route_var, 
                                    values=self.student_routes if self.student_routes else ["No routes available"], 
                                    height=32)
        route_menu.pack(fill="x", padx=5, pady=(0, 10))
                
        # Add Student Button
        add_button = ctk.CTkButton(add_frame, text="➕ Add Student", 
                                command=self.add_student_action,
                                height=45, font=("Arial", 14, "bold"),
                                fg_color="#1976D2", hover_color="#1565C0")
        add_button.pack(fill="x", padx=15, pady=15)
        
        # RIGHT SIDE - Student List and Actions
        right_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        right_frame.pack(side="right", fill="both", expand=True, padx=(10, 0))
        
        # Display Students Section
        display_frame = ctk.CTkFrame(right_frame, fg_color="#2b2b2b", corner_radius=15)
        display_frame.pack(fill="both", expand=True)
        
        ctk.CTkLabel(display_frame, text="📋 All Students",
                    font=("Arial", 18, "bold")).pack(pady=12)
        
        tree_frame = ctk.CTkFrame(display_frame, fg_color="transparent")
        tree_frame.pack(fill="both", expand=True, padx=15, pady=10)
        
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="#3b3b3b", foreground="white",
                        fieldbackground="#3b3b3b", borderwidth=0, font=("Arial", 10))
        style.configure("Treeview.Heading", background="#1976D2", foreground="white",
                        font=("Arial", 11, "bold"), borderwidth=0)
        style.map('Treeview', background=[('selected', '#1565C0')])
        
        cols = ('ID', 'Name', 'University', 'Email')
        self.student_tree = ttk.Treeview(tree_frame, columns=cols, show='headings', height=12)
        for col in cols:
            self.student_tree.heading(col, text=col)
            self.student_tree.column(col, width=150)
        self.student_tree.pack(side="left", fill="both", expand=True)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.student_tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.student_tree.configure(yscrollcommand=scrollbar.set)
        
        self.refresh_student_list()
        
        # Action buttons at bottom
        button_frame = ctk.CTkFrame(display_frame, fg_color="transparent")
        button_frame.pack(fill="x", padx=15, pady=15)
        
        update_button = ctk.CTkButton(button_frame, text="✏️ Update Selected",
                                    command=self.open_update_window,
                                    height=40, font=("Arial", 12, "bold"),
                                    fg_color="#F57C00", hover_color="#E65100")
        update_button.pack(side="left", expand=True, padx=5)
        
        delete_button = ctk.CTkButton(button_frame, text="🗑️ Delete Selected",
                                    command=self.delete_student_action,
                                    height=40, font=("Arial", 12, "bold"),
                                    fg_color="#D32F2F", hover_color="#B71C1C")
        delete_button.pack(side="left", expand=True, padx=5)

    # -------------------- Fares Tab --------------------
    def create_fares_tab(self):
        print("--- DEBUG: Creating Fares Tab...")
        fares_tab = self.tab_view.tab("💰 Fares")

        display_frame = ctk.CTkFrame(fares_tab, fg_color="#2b2b2b", corner_radius=15)
        display_frame.pack(pady=15, padx=15, fill="both", expand=True)

        header_frame = ctk.CTkFrame(display_frame, fg_color="transparent")
        header_frame.pack(fill="x", pady=10)

        ctk.CTkLabel(header_frame, text="💳 All Fares",
                    font=("Arial", 18, "bold")).pack(side="left", padx=15)

        refresh_btn = ctk.CTkButton(header_frame, text="🔄 Refresh",
                                command=self.refresh_fares_list,
                                height=35, width=120, font=("Arial", 12, "bold"))
        refresh_btn.pack(side="right", padx=15)

        tree_frame = ctk.CTkFrame(display_frame, fg_color="transparent")
        tree_frame.pack(fill="both", expand=True, padx=15, pady=10)

        cols = ('Fare ID', 'Student ID', 'Student Name', 'Mode', 'Amount', 'Status', 'Due Date')
        self.fares_tree = ttk.Treeview(tree_frame, columns=cols, show='headings', height=15)
        for col in cols:
            self.fares_tree.heading(col, text=col)
            if col == 'Student Name':
                self.fares_tree.column(col, width=200)
            else:
                self.fares_tree.column(col, width=120)
        self.fares_tree.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.fares_tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.fares_tree.configure(yscrollcommand=scrollbar.set)

        self.refresh_fares_list()

        button_frame = ctk.CTkFrame(display_frame, fg_color="transparent")
        button_frame.pack(fill="x", padx=15, pady=(0, 15))

        update_button = ctk.CTkButton(button_frame, text="✏️ Update Fare Status",
                                    command=self.open_update_fare_window,
                                    height=38, font=("Arial", 12, "bold"),
                                    fg_color="#F57C00", hover_color="#E65100")
        update_button.pack(side="left", expand=True, padx=5, pady=5)

        delete_button = ctk.CTkButton(button_frame, text="🗑️ Delete Fare",
                                    command=self.delete_fare_action,
                                    height=38, font=("Arial", 12, "bold"),
                                    fg_color="#D32F2F", hover_color="#B71C1C")
        delete_button.pack(side="left", expand=True, padx=5, pady=5)

    def refresh_fares_list(self):
        print("--- DEBUG: Refreshing fares list...")
        for i in self.fares_tree.get_children():
            self.fares_tree.delete(i)
        conn = db_connect()
        if conn:
            try:
                cursor = conn.cursor()
                query = """
                SELECT f.fid, f.s_id, s.s_name, m.mode_name, f.amount, f.status, f.due_date
                FROM fare f
                LEFT JOIN student s ON f.s_id = s.s_id
                LEFT JOIN mode m ON f.mode_id = m.mode_id
                ORDER BY f.fid
                """
                cursor.execute(query)
                for row in cursor.fetchall():
                    self.fares_tree.insert("", "end", values=row)
                print("--- DEBUG: Fares list refreshed.")
            except mysql.connector.Error as err:
                print(f"Error refreshing fares list: {err}")
                messagebox.showerror("Database Error", f"Error: {err}")
            finally:
                cursor.close()
                conn.close()

    def open_update_fare_window(self):
        selected_item = self.fares_tree.focus()
        if not selected_item:
            messagebox.showwarning("No Selection", "Please select a fare to update.")
            return
        fare_data = self.fares_tree.item(selected_item)['values']
        self.update_fare_window = UpdateFareWindow(self, fare_data)

    def delete_fare_action(self):
        selected_item = self.fares_tree.focus()
        if not selected_item:
            messagebox.showwarning("No Selection", "Please select a fare to delete.")
            return
        fare_data = self.fares_tree.item(selected_item)['values']
        fid = fare_data[0]
        student_name = fare_data[2]
        if not messagebox.askyesno("Confirm Delete", f"Delete fare record for {student_name}?"):
            return
        conn = db_connect()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM fare WHERE fid = %s", (fid,))
                conn.commit()
                messagebox.showinfo("Success", "Fare deleted successfully.")
                self.refresh_fares_list()
            except mysql.connector.Error as err:
                messagebox.showerror("Database Error", f"Error: {err}")
            finally:
                cursor.close()
                conn.close()

    # -------------------- Routes Tab --------------------
    def create_routes_management_tab(self):
        print("--- DEBUG: Creating Routes Management Tab...")
        routes_tab = self.tab_view.tab("🚌 Routes")

        display_frame = ctk.CTkFrame(routes_tab, fg_color="#2b2b2b", corner_radius=15)
        display_frame.pack(pady=15, padx=15, fill="both", expand=True)

        header_frame = ctk.CTkFrame(display_frame, fg_color="transparent")
        header_frame.pack(fill="x", pady=10)

        ctk.CTkLabel(header_frame, text="🚍 All Routes",
                    font=("Arial", 18, "bold")).pack(side="left", padx=15)

        refresh_btn = ctk.CTkButton(header_frame, text="🔄 Refresh",
                                command=self.refresh_routes_list,
                                height=35, width=120, font=("Arial", 12, "bold"))
        refresh_btn.pack(side="right", padx=15)

        tree_frame = ctk.CTkFrame(display_frame, fg_color="transparent")
        tree_frame.pack(fill="both", expand=True, padx=15, pady=10)

        cols = ('Route ID', 'Route Number', 'Source', 'Destination', 'Distance (km)', 'Est. Time (min)', 'Status')
        self.routes_tree = ttk.Treeview(tree_frame, columns=cols, show='headings', height=15)
        for col in cols:
            self.routes_tree.heading(col, text=col)
            if col in ['Source', 'Destination']:
                self.routes_tree.column(col, width=150)
            else:
                self.routes_tree.column(col, width=120)
        self.routes_tree.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.routes_tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.routes_tree.configure(yscrollcommand=scrollbar.set)

        self.refresh_routes_list()

        button_frame = ctk.CTkFrame(display_frame, fg_color="transparent")
        button_frame.pack(fill="x", padx=15, pady=(0, 15))

        update_button = ctk.CTkButton(button_frame, text="✏️ Update Route",
                                    command=self.open_update_route_window,
                                    height=38, font=("Arial", 12, "bold"),
                                    fg_color="#F57C00", hover_color="#E65100")
        update_button.pack(side="left", expand=True, padx=5, pady=5)

        toggle_button = ctk.CTkButton(button_frame, text="🔄 Toggle Active/Inactive",
                                    command=self.toggle_route_status,
                                    height=38, font=("Arial", 12, "bold"),
                                    fg_color="#1976D2", hover_color="#1565C0")
        toggle_button.pack(side="left", expand=True, padx=5, pady=5)

        stops_button = ctk.CTkButton(button_frame, text="🗺️ Manage Route Stops",
                                    command=self.open_manage_stops_for_route_window,
                                    height=38, font=("Arial", 12, "bold"),
                                    fg_color="#673AB7", hover_color="#512DA8")
        stops_button.pack(side="left", expand=True, padx=5, pady=5)

        # Add this button after stops_button.pack()
        details_button = ctk.CTkButton(button_frame, text="📋 View Route Details",
                                    command=self.view_selected_route_details,
                                    height=38, font=("Arial", 12, "bold"),
                                    fg_color="#00897B", hover_color="#00695C")
        details_button.pack(side="left", expand=True, padx=5, pady=5)

    def refresh_routes_list(self):
        print("--- DEBUG: Refreshing routes list...")
        for i in self.routes_tree.get_children():
            self.routes_tree.delete(i)
        conn = db_connect()
        if conn:
            try:
                cursor = conn.cursor()
                query = """
                SELECT route_id, route_number, source, destination, distance, estimated_time, active_status
                FROM routeinfo
                ORDER BY route_id
                """
                cursor.execute(query)
                for row in cursor.fetchall():
                    self.routes_tree.insert("", "end", values=row)
                print("--- DEBUG: Routes list refreshed.")
            except mysql.connector.Error as err:
                print(f"Error refreshing routes list: {err}")
                messagebox.showerror("Database Error", f"Error: {err}")
            finally:
                cursor.close()
                conn.close()

    def open_update_route_window(self):
        selected_item = self.routes_tree.focus()
        if not selected_item:
            messagebox.showwarning("No Selection", "Please select a route to update.")
            return
        route_data = self.routes_tree.item(selected_item)['values']
        self.update_route_window = UpdateRouteWindow(self, route_data)

    def toggle_route_status(self):
        selected_item = self.routes_tree.focus()
        if not selected_item:
            messagebox.showwarning("No Selection", "Please select a route to toggle status.")
            return
        route_data = self.routes_tree.item(selected_item)['values']
        route_id = route_data[0]
        current_status = route_data[6]
        new_status = 'Inactive' if current_status == 'Active' else 'Active'

        conn = db_connect()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute("UPDATE routeinfo SET active_status = %s WHERE route_id = %s",
                               (new_status, route_id))
                conn.commit()
                messagebox.showinfo("Success", f"Route status changed to {new_status}")
                self.refresh_routes_list()
            except mysql.connector.Error as err:
                messagebox.showerror("Database Error", f"Error: {err}")
            finally:
                cursor.close()
                conn.close()

        # -------------------- Student Actions --------------------
    def add_student_action(self):
        # Get student data
        s_id = self.s_id_entry.get()
        s_name = self.s_name_entry.get()
        s_univ = self.s_univ_entry.get()
        s_phone = self.s_phone_entry.get()
        s_email = self.s_email_entry.get()
        s_dob = self.s_dob_entry.get()
        
        # Get fare data
        fare_amount = self.fare_amount_entry.get()
        fare_status = self.fare_status_var.get()
        fare_due_date = self.fare_due_date_entry.get()
        selected_mode = self.student_mode_var.get()
        
        # Get route data
        selected_route = self.student_route_var.get()
        
        # Validate required fields
        if not all([s_id, s_name, s_univ, s_phone, s_email, s_dob]):
            messagebox.showwarning("Input Error", "All student fields are required.")
            return
        
        conn = db_connect()
        if conn:
            try:
                cursor = conn.cursor()
                
                # Step 1: Add student using stored procedure
                student_args = [s_id, s_name, s_univ, s_phone, s_email, s_dob]
                cursor.callproc('AddStudent', student_args)
                conn.commit()
                
                fare_added = False
                route_assigned = False
                
                # Step 2: Add fare if amount is provided
                if fare_amount:
                    # Get mode_id
                    cursor.execute("SELECT mode_id FROM mode WHERE mode_name = %s", (selected_mode,))
                    mode_result = cursor.fetchone()
                    
                    if mode_result:
                        mode_id = mode_result[0]
                        
                        # Insert fare
                        fare_query = """
                        INSERT INTO fare (s_id, mode_id, amount, status, due_date)
                        VALUES (%s, %s, %s, %s, %s)
                        """
                        fare_args = (s_id, mode_id, fare_amount, fare_status, 
                                    fare_due_date if fare_due_date else None)
                        cursor.execute(fare_query, fare_args)
                        conn.commit()
                        fare_added = True
                
                # Step 3: Assign route if selected
                if selected_route and selected_route != "No routes available":
                    route_id = int(selected_route.split(':')[0])
                    
                    # Insert into student_route table
                    route_assign_query = "INSERT INTO student_route (s_id, route_id) VALUES (%s, %s)"
                    cursor.execute(route_assign_query, (s_id, route_id))
                    conn.commit()
                    route_assigned = True
                
                # Build success message
                msg = f"Student {s_name} added successfully"
                if fare_added:
                    msg += " with fare record"
                if route_assigned:
                    msg += " and assigned to route"
                msg += "!"
                
                messagebox.showinfo("Success", msg)
                
                # Refresh both lists
                self.refresh_student_list()
                self.refresh_fares_list()
                
                # Clear all fields
                for entry in [self.s_id_entry, self.s_name_entry, self.s_univ_entry,
                            self.s_phone_entry, self.s_email_entry, self.s_dob_entry,
                            self.fare_amount_entry, self.fare_due_date_entry]:
                    entry.delete(0, 'end')
                
                # Reset route dropdown
                if self.student_routes:
                    self.student_route_var.set(self.student_routes[0])
                    
            except mysql.connector.Error as err:
                messagebox.showerror("Database Error", f"Error: {err}")
            finally:
                cursor.close()
                conn.close()

    def refresh_student_list(self):
        print("--- DEBUG: Refreshing student list...")
        for i in self.student_tree.get_children():
            self.student_tree.delete(i)
        conn = db_connect()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute("SELECT s_id, s_name, s_univ, s_email FROM student")
                for row in cursor.fetchall():
                    self.student_tree.insert("", "end", values=row)
                print("--- DEBUG: Student list refreshed.")
            except mysql.connector.Error as err:
                print(f"Error refreshing student list: {err}")
            finally:
                cursor.close()
                conn.close()

    def open_update_window(self):
        selected_item = self.student_tree.focus()
        if not selected_item:
            messagebox.showwarning("No Selection", "Please select a student to update.")
            return
        s_id = self.student_tree.item(selected_item)['values'][0]
        conn = db_connect()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute("SELECT s_id, s_name, s_univ, phone_number, s_email FROM student WHERE s_id = %s", (s_id,))
                student_data = cursor.fetchone()
                if student_data:
                    self.update_window = UpdateStudentWindow(self, student_data)
                else:
                    messagebox.showerror("Error", "Could not find student data.")
            except mysql.connector.Error as err:
                messagebox.showerror("Database Error", f"Error: {err}")
            finally:
                cursor.close()
                conn.close()

    def delete_student_action(self):
        selected_item = self.student_tree.focus()
        if not selected_item:
            messagebox.showwarning("No Selection", "Please select a student to delete.")
            return
        selected_values = self.student_tree.item(selected_item)['values']
        s_id = selected_values[0]
        s_name = selected_values[1]
        if not messagebox.askyesno("Confirm Delete", f"Delete {s_name} (ID: {s_id})?"):
            return
        conn = db_connect()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM student WHERE s_id = %s", (s_id,))
                conn.commit()
                messagebox.showinfo("Success", f"Student {s_name} deleted successfully.")
                self.refresh_student_list()
            except mysql.connector.Error as err:
                # custom SQL state handling optional
                messagebox.showerror("Database Error", f"Error: {err}")
            finally:
                cursor.close()
                conn.close()

    # -------------------- Routes Details / Utility Methods --------------------
    def get_routes(self):
        print("--- DEBUG: Getting routes...")
        conn = db_connect()
        routes = []
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute("SELECT route_id, route_number, destination FROM routeinfo WHERE active_status = 'Active'")
                routes = [f"{row[0]}: {row[1]} ({row[2]})" for row in cursor.fetchall()]
            except mysql.connector.Error as err:
                print(f"Error fetching routes: {err}")
            finally:
                cursor.close()
                conn.close()
        return routes
    def get_modes_list(self):
        conn = db_connect()
        modes = []
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute("SELECT mode_name FROM mode ORDER BY mode_name")
                modes = [row[0] for row in cursor.fetchall()]
            except mysql.connector.Error as err:
                print(f"Error fetching modes: {err}")
            finally:
                cursor.close()
                conn.close()
        return modes if modes else ["Bus", "Train", "Metro"]

    def display_route_info(self, selected_route_str):
        route_id = int(selected_route_str.split(':')[0])
        conn = db_connect()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.callproc('GetRouteDetails', [route_id])
                details = "🚌 Route Details:\n" + "="*50
                for result in cursor.stored_results():
                    row = result.fetchone()
                    if row:
                        details += (f"\n\nRoute Number:  {row[0]}"
                                f"\nSource:        {row[1]}"
                                f"\nDestination:   {row[2]}"
                                f"\nDistance:      {row[3]} km"
                                f"\nEst. Time:     {row[4]} mins"
                                f"\nMode:          {row[5]}"
                                f"\nVehicle:       {row[6]} ({row[7]})"
                                f"\nOperator:      {row[8]}")
                cursor.execute(f"SELECT GetStudentCountOnRoute({route_id});")
                student_count = cursor.fetchone()[0]
                details += f"\n\n👥 Students on Route: {student_count}"

                cursor.execute("""
                    SELECT s.stop_name, s.location, rs.seq_order
                    FROM route_stop rs
                    JOIN stop s ON rs.stop_id = s.stop_id
                    WHERE rs.route_id = %s
                    ORDER BY rs.seq_order
                """, (route_id,))
                stops = cursor.fetchall()

                if stops:
                    details += f"\n\n🚏 Route Stops ({len(stops)}):\n" + "-"*50
                    for stop in stops:
                        location = stop[1] if stop[1] else "N/A"
                        details += f"\n  {stop[2]}. {stop[0]} - {location}"
                else:
                    details += "\n\n🚏 Route Stops: No stops configured"

                messagebox.showinfo("Route Details", details)
            except mysql.connector.Error as err:
                messagebox.showerror("Database Error", f"Error: {err}")
            finally:
                cursor.close()
                conn.close()


    def view_selected_route_details(self):
        selected_item = self.routes_tree.focus()
        if not selected_item:
            messagebox.showwarning("No Selection", "Please select a route to view details.")
            return
        
        route_data = self.routes_tree.item(selected_item)['values']
        route_id = route_data[0]
        route_number = route_data[1]
        
        # Call the existing display_route_info with a formatted string
        selected_route_str = f"{route_id}: {route_number}"
        self.display_route_info(selected_route_str)

    # -------------------- Utilities Tab --------------------
    def create_utilities_tab(self):
        print("--- DEBUG: Creating Utilities Tab...")
        util_tab = self.tab_view.tab("🛠️ Utilities")

        scroll_frame = ctk.CTkScrollableFrame(util_tab, fg_color="transparent")
        scroll_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Calculate Age Section
        age_frame = ctk.CTkFrame(scroll_frame, fg_color="#2b2b2b", corner_radius=15)
        age_frame.pack(pady=10, padx=10, fill="x")

        ctk.CTkLabel(age_frame, text="🎂 Calculate Student Age",
                    font=("Arial", 16, "bold")).pack(pady=15)

        input_frame = ctk.CTkFrame(age_frame, fg_color="transparent")
        input_frame.pack(pady=10)

        ctk.CTkLabel(input_frame, text="Student ID:", font=("Arial", 12)).pack(side="left", padx=10)
        self.age_sid_entry = ctk.CTkEntry(input_frame, placeholder_text="", width=150, height=35)
        self.age_sid_entry.pack(side="left", padx=5)

        calc_age_button = ctk.CTkButton(input_frame, text="Calculate",
                                        command=self.calculate_age_action,
                                        width=120, height=35, font=("Arial", 12, "bold"))
        calc_age_button.pack(side="left", padx=10)

        self.age_result_label = ctk.CTkLabel(age_frame, text="",
                                            font=("Arial", 14, "bold"),
                                            text_color="#4CAF50")
        self.age_result_label.pack(pady=15)

        # Pending Fares Section
        pending_frame = ctk.CTkFrame(scroll_frame, fg_color="#2b2b2b", corner_radius=15)
        pending_frame.pack(pady=10, padx=10, fill="both", expand=True)

        ctk.CTkLabel(pending_frame, text="💳 Pending Fares",
                    font=("Arial", 16, "bold")).pack(pady=15)

        pending_button = ctk.CTkButton(pending_frame, text="🔄 Refresh Pending Fares",
                                      command=self.show_pending_fares,
                                      height=38, font=("Arial", 12, "bold"),
                                      fg_color="#F57C00", hover_color="#E65100")
        pending_button.pack(pady=10)

        pending_tree_frame = ctk.CTkFrame(pending_frame, fg_color="transparent")
        pending_tree_frame.pack(fill="both", expand=True, padx=15, pady=10)

        self.pending_tree = ttk.Treeview(pending_tree_frame,
                                        columns=("Student", "Email", "Amount", "Due Date", "Mode"),
                                        show='headings', height=8)
        for col in ("Student", "Email", "Amount", "Due Date", "Mode"):
            self.pending_tree.heading(col, text=col)
            self.pending_tree.column(col, width=150)
        self.pending_tree.pack(side="left", fill="both", expand=True)

        pending_scroll = ttk.Scrollbar(pending_tree_frame, orient="vertical",
                                    command=self.pending_tree.yview)
        pending_scroll.pack(side="right", fill="y")
        self.pending_tree.configure(yscrollcommand=pending_scroll.set)

        # Active Routes Section
        routes_frame = ctk.CTkFrame(scroll_frame, fg_color="#2b2b2b", corner_radius=15)
        routes_frame.pack(pady=10, padx=10, fill="both", expand=True)

        ctk.CTkLabel(routes_frame, text="🚍 Active Routes Summary",
                    font=("Arial", 16, "bold")).pack(pady=15)

        active_button = ctk.CTkButton(routes_frame, text="🔄 Refresh Active Routes",
                                    command=self.show_active_routes,
                                    height=38, font=("Arial", 12, "bold"),
                                    fg_color="#1976D2", hover_color="#1565C0")
        active_button.pack(pady=10)

        active_tree_frame = ctk.CTkFrame(routes_frame, fg_color="transparent")
        active_tree_frame.pack(fill="both", expand=True, padx=15, pady=10)

        self.active_tree = ttk.Treeview(active_tree_frame,
                                        columns=("Route ID", "Route Number", "Source", "Destination",
                                                "Mode", "Vehicle", "Operator", "Status"),
                                        show='headings', height=8)
        for col in ("Route ID", "Route Number", "Source", "Destination", "Mode", "Vehicle", "Operator", "Status"):
            self.active_tree.heading(col, text=col)
            self.active_tree.column(col, width=115)
        self.active_tree.pack(side="left", fill="both", expand=True)

        active_scroll = ttk.Scrollbar(active_tree_frame, orient="vertical",
                                    command=self.active_tree.yview)
        active_scroll.pack(side="right", fill="y")
        self.active_tree.configure(yscrollcommand=active_scroll.set)

        # Stop Management Section
        stops_mgmt_frame = ctk.CTkFrame(scroll_frame, fg_color="#2b2b2b", corner_radius=15)
        stops_mgmt_frame.pack(pady=10, padx=10, fill="x")

        ctk.CTkLabel(stops_mgmt_frame, text="🚏 Stop Management",
                    font=("Arial", 16, "bold")).pack(pady=15)

        stops_desc = ctk.CTkLabel(stops_mgmt_frame,
                                 text="Manage all stops in the system and view unassigned stops",
                                 font=("Arial", 11))
        stops_desc.pack(pady=5)

        stops_btn_frame = ctk.CTkFrame(stops_mgmt_frame, fg_color="transparent")
        stops_btn_frame.pack(pady=15)

        manage_stops_btn = ctk.CTkButton(stops_btn_frame, text="🗺️ Manage All Stops",
                                        command=self.open_manage_stops_window,
                                        height=40, font=("Arial", 12, "bold"),
                                        fg_color="#673AB7", hover_color="#512DA8")
        manage_stops_btn.pack(side="left", padx=5)

        unassigned_stops_btn = ctk.CTkButton(stops_btn_frame, text="📍 View Unassigned Stops",
                                            command=self.show_unassigned_stops,
                                            height=40, font=("Arial", 12, "bold"),
                                            fg_color="#00897B", hover_color="#00695C")
        unassigned_stops_btn.pack(side="left", padx=5)

    def calculate_age_action(self):
        s_id = self.age_sid_entry.get()
        if not s_id.isdigit():
            messagebox.showwarning("Input Error", "Please enter a valid numeric Student ID.")
            return
        conn = db_connect()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute(f"SELECT date_of_birth, s_name FROM student WHERE s_id = %s", (s_id,))
                student_data = cursor.fetchone()
                if not student_data:
                    self.age_result_label.configure(text="❌ Student not found")
                    return
                dob, name = student_data
                cursor.execute(f"SELECT CalculateAge(%s)", (dob,))
                age = cursor.fetchone()[0]
                self.age_result_label.configure(text=f"✅ {name} is {age} years old")
            except mysql.connector.Error as err:
                messagebox.showerror("Database Error", f"Error: {err}")
            finally:
                cursor.close()
                conn.close()

    def show_pending_fares(self):
        conn = db_connect()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM pendingfares;")
                rows = cursor.fetchall()
                for i in self.pending_tree.get_children():
                    self.pending_tree.delete(i)
                if rows:
                    for r in rows:
                        self.pending_tree.insert("", "end", values=r)
                    messagebox.showinfo("Success", f"Loaded {len(rows)} pending fares")
                else:
                    messagebox.showinfo("Info", "No pending fares found")
            except mysql.connector.Error as err:
                messagebox.showerror("Database Error", f"Error loading Pending Fares: {err}")
            finally:
                cursor.close()
                conn.close()

    def show_active_routes(self):
        conn = db_connect()
        if conn:
            try:
                cursor = conn.cursor()
                print("--- DEBUG: Executing ActiveRouteSummary query...")
                cursor.execute("SELECT * FROM activeroutesummary;")
                rows = cursor.fetchall()
                print(f"--- DEBUG: Found {len(rows)} active routes")

                for i in self.active_tree.get_children():
                    self.active_tree.delete(i)

                if rows:
                    for r in rows:
                        print(f"--- DEBUG: Inserting row: {r}")
                        self.active_tree.insert("", "end", values=r)
                    messagebox.showinfo("Success", f"Loaded {len(rows)} active routes")
                else:
                    messagebox.showinfo("Info", "No active routes found. Check if activeroutesummary view exists.")
                    print("--- DEBUG: Trying alternative query...")
                    cursor.execute("""
                        SELECT r.route_id, r.route_number, r.source, r.destination,
                               m.mode_name, v.registration_number, o.name, r.active_status
                        FROM routeinfo r
                        LEFT JOIN mode m ON r.mode_id = m.mode_id
                        LEFT JOIN vehicle v ON r.vehicle_id = v.vehicle_id
                        LEFT JOIN operator o ON r.operator_id = o.operator_id
                        WHERE r.active_status = 'Active'
                    """)
                    alt_rows = cursor.fetchall()
                    print(f"--- DEBUG: Alternative query found {len(alt_rows)} routes")
                    if alt_rows:
                        for r in alt_rows:
                            self.active_tree.insert("", "end", values=r)
                        messagebox.showinfo("Success", f"Loaded {len(alt_rows)} routes using direct query")
            except mysql.connector.Error as err:
                messagebox.showerror("Database Error", f"Error loading Active Routes: {err}\n\nMake sure activeroutesummary view exists in your database.")
                print(f"--- DEBUG: Error: {err}")
            finally:
                cursor.close()
                conn.close()

    def open_manage_stops_window(self):
        self.manage_stops_window = ManageStopsWindow(self)

    def open_manage_stops_for_route_window(self):
        selected_item = self.routes_tree.focus()
        if not selected_item:
            messagebox.showwarning("No Selection", "Please select a route to manage stops.")
            return
        route_data = self.routes_tree.item(selected_item)['values']
        self.route_stops_window = ManageRouteStopsWindow(self, route_data)

    def show_unassigned_stops(self):
        conn = db_connect()
        if conn:
            try:
                cursor = conn.cursor()
                query = """
                SELECT s.stop_id, s.stop_name, s.location, s.type
                FROM stop s
                LEFT JOIN route_stop rs ON s.stop_id = rs.stop_id
                WHERE rs.route_id IS NULL
                ORDER BY s.stop_name
                """
                cursor.execute(query)
                unassigned = cursor.fetchall()

                if unassigned:
                    message = f"Found {len(unassigned)} unassigned stops:\n\n"
                    for stop in unassigned:
                        location = stop[2] if stop[2] else "No location"
                        message += f"• {stop[1]} ({location}) - Type: {stop[3] or 'N/A'}\n"
                    messagebox.showinfo("Unassigned Stops", message)
                else:
                    messagebox.showinfo("Unassigned Stops", "All stops are assigned to at least one route!")
            except mysql.connector.Error as err:
                messagebox.showerror("Database Error", f"Error: {err}")
            finally:
                cursor.close()
                conn.close()

    # -------------------- Reporting Helpers --------------------
    def update_report_tree(self, title, columns, data):
        self.report_title.configure(text=title)
        for i in self.report_tree.get_children():
            self.report_tree.delete(i)
        self.report_tree['columns'] = columns
        for col in columns:
            self.report_tree.heading(col, text=col)
            self.report_tree.column(col, width=150)
        for row in data:
            self.report_tree.insert("", "end", values=row)

    def run_join_query(self):
        query = "SELECT s.s_name, m.mode_name, f.amount, f.status FROM student s JOIN fare f ON s.s_id = f.s_id JOIN mode m ON f.mode_id = m.mode_id ORDER BY s.s_name;"
        conn = db_connect()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute(query)
                data = cursor.fetchall()
                self.update_report_tree("💰 Student Fare Details (Join Query)",
                                    ("Student Name", "Transport Mode", "Amount", "Status"), data)
                messagebox.showinfo("Report Generated", f"Found {len(data)} records")
            except mysql.connector.Error as err:
                messagebox.showerror("Database Error", f"Error: {err}")
            finally:
                cursor.close()
                conn.close()

    def run_nested_query(self):
        query = "SELECT s_name, s_email, s_univ FROM student WHERE s_id NOT IN (SELECT s_id FROM student_route);"
        conn = db_connect()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute(query)
                data = cursor.fetchall()
                self.update_report_tree("👤 Unassigned Students (Nested Query)",
                                    ("Student Name", "Email", "University"), data)
                messagebox.showinfo("Report Generated", f"Found {len(data)} unassigned students")
            except mysql.connector.Error as err:
                messagebox.showerror("Database Error", f"Error: {err}")
            finally:
                cursor.close()
                conn.close()

    def run_aggregate_query(self):
        query = "SELECT s_univ, COUNT(*) AS student_count FROM student GROUP BY s_univ ORDER BY student_count DESC;"
        conn = db_connect()
        if conn:
            try:
                cursor = conn.cursor()
                cursor.execute(query)
                data = cursor.fetchall()
                self.update_report_tree("🏫 Student Count per University (Aggregate Query)",
                                    ("University", "Number of Students"), data)
                messagebox.showinfo("Report Generated", f"Found {len(data)} universities")
            except mysql.connector.Error as err:
                messagebox.showerror("Database Error", f"Error: {err}")
            finally:
                cursor.close()
                conn.close()

    def create_reporting_tab(self):
        print("--- DEBUG: Creating Reporting Tab...")
        report_tab = self.tab_view.tab("📊 Reports")

        button_frame = ctk.CTkFrame(report_tab, fg_color="#2b2b2b", corner_radius=15)
        button_frame.pack(pady=15, padx=15, fill="x")

        ctk.CTkLabel(button_frame, text="📈 Generate Reports",
                    font=("Arial", 16, "bold")).pack(pady=12)

        buttons_container = ctk.CTkFrame(button_frame, fg_color="transparent")
        buttons_container.pack(fill="x", padx=15, pady=10)

        join_button = ctk.CTkButton(buttons_container, text="💰 Student Fare Details",
                                    command=self.run_join_query,
                                    height=40, font=("Arial", 12, "bold"),
                                    fg_color="#9C27B0", hover_color="#7B1FA2")
        join_button.pack(side="left", expand=True, padx=5, pady=5)

        nested_button = ctk.CTkButton(buttons_container, text="👤 Unassigned Students",
                                    command=self.run_nested_query,
                                    height=40, font=("Arial", 12, "bold"),
                                    fg_color="#00897B", hover_color="#00695C")
        nested_button.pack(side="left", expand=True, padx=5, pady=5)

        agg_button = ctk.CTkButton(buttons_container, text="🏫 Students per University",
                                command=self.run_aggregate_query,
                                height=40, font=("Arial", 12, "bold"),
                                fg_color="#F57C00", hover_color="#E65100")
        agg_button.pack(side="left", expand=True, padx=5, pady=5)

        results_frame = ctk.CTkFrame(report_tab, fg_color="#2b2b2b", corner_radius=15)
        results_frame.pack(pady=10, padx=15, fill="both", expand=True)

        self.report_title = ctk.CTkLabel(results_frame, text="📊 Select a report to run",
                                        font=("Arial", 16, "bold"))
        self.report_title.pack(pady=15)

        tree_container = ctk.CTkFrame(results_frame, fg_color="transparent")
        tree_container.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        self.report_tree = ttk.Treeview(tree_container, show='headings', height=15)
        self.report_tree.pack(side="left", fill="both", expand=True)

        report_scroll = ttk.Scrollbar(tree_container, orient="vertical",
                                    command=self.report_tree.yview)
        report_scroll.pack(side="right", fill="y")
        self.report_tree.configure(yscrollcommand=report_scroll.set)

# -------------------- Run App --------------------
if __name__ == "__main__":
    print("--- DEBUG: Script started.")
    app = App()
    app.lift()
    app.attributes('-topmost', True)
    app.after(100, lambda: app.attributes('-topmost', False))
    print("--- DEBUG: App initialized. Starting mainloop...")
    app.mainloop()
    print("--- DEBUG: Mainloop finished (window closed).")
