"""
Reports Module
Display attendance reports and statistics
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, timedelta
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
import os


class Reports:
    """Reports interface for attendance statistics"""
    
    def __init__(self, root, db_manager, auth_manager, config, on_back):
        self.root = root
        self.db = db_manager
        self.auth = auth_manager
        self.config = config
        self.on_back = on_back
        
        self.date_from_entry = None
        self.date_to_entry = None
        self.section_var = None
        self.section_dict = {}
    
    def show(self):
        """Display reports interface"""
        # Clear the window
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Title
        title_frame = tk.Frame(self.root, bg='#1e3a5f')
        title_frame.pack(pady=0, fill='x')
        
        top_bar = tk.Frame(title_frame, bg='#1e3a5f')
        top_bar.pack(fill='x', padx=30, pady=18)
        
        # Back button on left
        back_btn = tk.Button(top_bar, text="← Back", 
                           font=('Segoe UI', 10, 'bold'),
                           bg='#34495e', fg='white',
                           relief='flat', cursor='hand2',
                           activebackground='#2c3e50',
                           padx=15, pady=5,
                           command=self.on_back)
        back_btn.pack(side='left', padx=(0, 20))
        
        title_label = tk.Label(top_bar, text="Attendance Reports", 
                             font=('Segoe UI', 22, 'bold'), 
                             fg='#ffffff', bg='#1e3a5f')
        title_label.pack(side='left')
        
        user = self.auth.get_current_user()
        user_info = tk.Label(top_bar, 
                            text=f"{user['username']} • {user['role'].upper()}", 
                            font=('Segoe UI', 10), 
                            fg='#b8d4f1', bg='#1e3a5f')
        user_info.pack(side='right')
        
        # Main content frame
        content_frame = tk.Frame(self.root, bg='#f5f7fa', relief='flat', bd=0)
        content_frame.pack(pady=0, padx=0, fill='both', expand=True)
        
        # Create notebook for tabs
        notebook = ttk.Notebook(content_frame)
        notebook.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Daily Report Tab
        daily_frame = tk.Frame(notebook, bg='white')
        notebook.add(daily_frame, text='Daily Report')
        self._create_daily_report_tab(daily_frame)
        
        # Section Report Tab
        section_frame = tk.Frame(notebook, bg='white')
        notebook.add(section_frame, text='Section Report')
        self._create_section_report_tab(section_frame)
        
        # Student Report Tab
        student_frame = tk.Frame(notebook, bg='white')
        notebook.add(student_frame, text='Student Report')
        self._create_student_report_tab(student_frame)
    
    def _create_daily_report_tab(self, parent):
        """Create daily attendance report tab"""
        # Filter frame
        filter_frame = tk.LabelFrame(parent, text="Select Date", 
                                    font=('Segoe UI', 11, 'bold'),
                                    bg='white', padx=15, pady=15)
        filter_frame.pack(pady=15, padx=15, fill='x')
        
        tk.Label(filter_frame, text="Date (YYYY-MM-DD):", 
                font=('Segoe UI', 10), bg='white').grid(row=0, column=0, sticky='w', pady=5, padx=5)
        
        date_entry = tk.Entry(filter_frame, font=('Segoe UI', 10), width=15)
        date_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))
        date_entry.grid(row=0, column=1, pady=5, padx=5)
        
        def show_daily_report():
            date = date_entry.get()
            try:
                datetime.strptime(date, '%Y-%m-%d')
            except ValueError:
                messagebox.showerror("Error", "Invalid date format! Use YYYY-MM-DD")
                return
            
            records = self.db.get_attendance_by_date(date)
            self._display_records(results_frame, records, 
                                ['Student Name', 'Reg No', 'Section', 'Time', 'Camera'])
        
        tk.Button(filter_frame, text="Generate Report", 
                 font=('Segoe UI', 10, 'bold'),
                 bg='#1e3a5f', fg='white',
                 relief='flat', cursor='hand2',
                 padx=20, pady=8,
                 command=show_daily_report).grid(row=0, column=2, padx=10)
        
        # Results frame
        results_frame = tk.Frame(parent, bg='white')
        results_frame.pack(fill='both', expand=True, padx=15, pady=10)
        
        # Initial load
        show_daily_report()
    
    def _create_section_report_tab(self, parent):
        """Create section-wise attendance report"""
        # Filter frame
        filter_frame = tk.LabelFrame(parent, text="Filter Options", 
                                    font=('Segoe UI', 11, 'bold'),
                                    bg='white', padx=15, pady=15)
        filter_frame.pack(pady=15, padx=15, fill='x')
        
        # Section selection
        tk.Label(filter_frame, text="Section:", 
                font=('Segoe UI', 10), bg='white').grid(row=0, column=0, sticky='w', pady=5, padx=5)
        
        sections = self.db.get_sections()
        self.section_dict = {f"{s[1]} ({s[2]})": s[0] for s in sections}
        
        self.section_var = tk.StringVar()
        if self.section_dict:
            self.section_var.set(list(self.section_dict.keys())[0])
        
        section_menu = ttk.Combobox(filter_frame, textvariable=self.section_var,
                                   values=list(self.section_dict.keys()),
                                   font=('Segoe UI', 10), width=18, state='readonly')
        section_menu.grid(row=0, column=1, pady=5, padx=5)
        
        # Date range
        tk.Label(filter_frame, text="From:", 
                font=('Segoe UI', 10), bg='white').grid(row=0, column=2, sticky='w', pady=5, padx=5)
        
        self.date_from_entry = tk.Entry(filter_frame, font=('Segoe UI', 10), width=12)
        self.date_from_entry.insert(0, (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d'))
        self.date_from_entry.grid(row=0, column=3, pady=5, padx=5)
        
        tk.Label(filter_frame, text="To:", 
                font=('Segoe UI', 10), bg='white').grid(row=0, column=4, sticky='w', pady=5, padx=5)
        
        self.date_to_entry = tk.Entry(filter_frame, font=('Segoe UI', 10), width=12)
        self.date_to_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))
        self.date_to_entry.grid(row=0, column=5, pady=5, padx=5)
        
        def show_section_report():
            if not self.section_dict:
                messagebox.showerror("Error", "No sections available!")
                return
            
            section_id = self.section_dict[self.section_var.get()]
            date_from = self.date_from_entry.get()
            date_to = self.date_to_entry.get()
            
            records = self.db.get_attendance_by_section(section_id, date_from, date_to)
            self._display_records(results_frame, records,
                                ['Student Name', 'Reg No', 'Date', 'Time', 'Camera'])
        
        tk.Button(filter_frame, text="Generate Report", 
                 font=('Segoe UI', 10, 'bold'),
                 bg='#1e3a5f', fg='white',
                 relief='flat', cursor='hand2',
                 padx=20, pady=8,
                 command=show_section_report).grid(row=0, column=6, padx=10)
        
        # Results frame
        results_frame = tk.Frame(parent, bg='white')
        results_frame.pack(fill='both', expand=True, padx=15, pady=10)
    
    def _create_student_report_tab(self, parent):
        """Create individual student report"""
        # Filter frame
        filter_frame = tk.LabelFrame(parent, text="Search Student", 
                                    font=('Segoe UI', 11, 'bold'),
                                    bg='white', padx=15, pady=15)
        filter_frame.pack(pady=15, padx=15, fill='x')
        
        tk.Label(filter_frame, text="Registration No:", 
                font=('Segoe UI', 10), bg='white').grid(row=0, column=0, sticky='w', pady=5, padx=5)
        
        reg_entry = tk.Entry(filter_frame, font=('Segoe UI', 10), width=15)
        reg_entry.grid(row=0, column=1, pady=5, padx=5)
        
        tk.Label(filter_frame, text="From:", 
                font=('Segoe UI', 10), bg='white').grid(row=0, column=2, sticky='w', pady=5, padx=5)
        
        date_from = tk.Entry(filter_frame, font=('Segoe UI', 10), width=12)
        date_from.insert(0, (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d'))
        date_from.grid(row=0, column=3, pady=5, padx=5)
        
        tk.Label(filter_frame, text="To:", 
                font=('Segoe UI', 10), bg='white').grid(row=0, column=4, sticky='w', pady=5, padx=5)
        
        date_to = tk.Entry(filter_frame, font=('Segoe UI', 10), width=12)
        date_to.insert(0, datetime.now().strftime('%Y-%m-%d'))
        date_to.grid(row=0, column=5, pady=5, padx=5)
        
        def show_student_report():
            reg_no = reg_entry.get().strip()
            if not reg_no:
                messagebox.showerror("Error", "Please enter registration number!")
                return
            
            records = self.db.get_attendance_by_student(reg_no, date_from.get(), date_to.get())
            if not records:
                messagebox.showinfo("Info", "No attendance records found for this student!")
            
            self._display_records(results_frame, records,
                                ['Date', 'Time', 'Section', 'Camera'])
        
        tk.Button(filter_frame, text="Generate Report", 
                 font=('Segoe UI', 10, 'bold'),
                 bg='#1e3a5f', fg='white',
                 relief='flat', cursor='hand2',
                 padx=20, pady=8,
                 command=show_student_report).grid(row=0, column=6, padx=10)
        
        # Results frame
        results_frame = tk.Frame(parent, bg='white')
        results_frame.pack(fill='both', expand=True, padx=15, pady=10)
    
    def _display_records(self, parent, records, columns):
        """Display records in treeview"""
        # Clear previous content
        for widget in parent.winfo_children():
            widget.destroy()
        
        if not records:
            tk.Label(parent, text="No records found", 
                    font=('Segoe UI', 12), 
                    bg='white', fg='#7f8c8d').pack(pady=50)
            return
        
        # Create treeview
        tree_frame = tk.Frame(parent, bg='white')
        tree_frame.pack(fill='both', expand=True)
        
        # Scrollbars
        vsb = ttk.Scrollbar(tree_frame, orient="vertical")
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal")
        
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings',
                           yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        vsb.config(command=tree.yview)
        hsb.config(command=tree.xview)
        
        # Configure columns
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120, anchor='center')
        
        # Insert data
        for record in records:
            tree.insert('', 'end', values=record)
        
        # Pack elements
        vsb.pack(side='right', fill='y')
        hsb.pack(side='bottom', fill='x')
        tree.pack(fill='both', expand=True)
        
        # Export button
        export_btn_frame = tk.Frame(parent, bg='white')
        export_btn_frame.pack(fill='x', pady=5)
        
        tk.Button(export_btn_frame, text="📥 Export to Excel", 
                 font=('Segoe UI', 10, 'bold'),
                 bg='#27ae60', fg='white',
                 relief='flat', cursor='hand2',
                 padx=20, pady=8,
                 command=lambda: self._export_to_excel(records, columns)).pack()
        
        # Summary
        summary_frame = tk.Frame(parent, bg='#e8f4f8', relief='solid', bd=1)
        summary_frame.pack(fill='x', pady=10)
        
        tk.Label(summary_frame, text=f"Total Records: {len(records)}", 
                font=('Segoe UI', 10, 'bold'),
                bg='#e8f4f8', fg='#2c3e50').pack(pady=10)
    
    def _export_to_excel(self, records, columns):
        """Export records to Excel file"""
        if not records:
            messagebox.showwarning("No Data", "No records to export!")
            return
        
        try:
            # Ask user for save location
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            default_filename = f"attendance_report_{timestamp}.xlsx"
            
            file_path = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
                initialfile=default_filename
            )
            
            if not file_path:
                return  # User cancelled
            
            # Create workbook
            wb = Workbook()
            ws = wb.active
            ws.title = "Attendance Report"
            
            # Style for header
            header_fill = PatternFill(start_color="1e3a5f", end_color="1e3a5f", fill_type="solid")
            header_font = Font(bold=True, color="FFFFFF", size=12)
            header_alignment = Alignment(horizontal="center", vertical="center")
            
            # Write headers
            for col_idx, column_name in enumerate(columns, 1):
                cell = ws.cell(row=1, column=col_idx, value=column_name)
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = header_alignment
            
            # Write data
            for row_idx, record in enumerate(records, 2):
                for col_idx, value in enumerate(record, 1):
                    cell = ws.cell(row=row_idx, column=col_idx, value=value)
                    cell.alignment = Alignment(horizontal="center")
            
            # Auto-adjust column widths
            for column in ws.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(cell.value)
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                ws.column_dimensions[column_letter].width = adjusted_width
            
            # Add summary at bottom
            summary_row = len(records) + 3
            ws.cell(row=summary_row, column=1, value="Total Records:")
            ws.cell(row=summary_row, column=2, value=len(records))
            ws.cell(row=summary_row, column=1).font = Font(bold=True)
            
            ws.cell(row=summary_row + 1, column=1, value="Generated On:")
            ws.cell(row=summary_row + 1, column=2, value=datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
            
            # Save workbook
            wb.save(file_path)
            
            messagebox.showinfo("Success", f"Report exported successfully!\n\nSaved to:\n{file_path}")
            
            # Ask to open file
            if messagebox.askyesno("Open File", "Do you want to open the exported file?"):
                os.startfile(file_path)
        
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export report:\n{str(e)}")
