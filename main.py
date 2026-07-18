
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import pandas as pd
import re
import io
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend to prevent new windows
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from data_ingestion import DataIngestion
from data_profiling import DataProfiler
from data_cleaning import DataCleaner
from eda import EDA
from llm_assistant import LLMAssistant


class BusinessAIApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Data Analytics Platform")
        self.root.geometry("1400x900")
        self.root.minsize(1000, 700)
        
        # Light color scheme (professional)
        self.colors = {
            "primary": "#0078D7",  # Microsoft Blue (professional)
            "secondary": "#E1E1E1",
            "accent": "#F3F3F3",
            "text": "#1A1A1A",
            "bg": "#FFFFFF",
            "light_bg": "#F8F9FA",
            "button_hover": "#106EBE",
            "user_bubble": "#0078D7",
            "user_text": "#FFFFFF",
            "ai_bubble": "#F1F1F1",
            "ai_text": "#1A1A1A"
        }
        
        self.root.configure(bg=self.colors["bg"])
        
        self.df = None
        self.cleaned_df = None
        self.data_ingestion = DataIngestion()
        self.llm_assistant = LLMAssistant()
        
        # Chat history to track messages (each can be text or a figure)
        self.chat_history = []
        
        self.style_widgets()
        self.create_widgets()
        
    def style_widgets(self):
        style = ttk.Style()
        style.theme_use("clam")
        
        # Configure styles
        style.configure("TNotebook", background=self.colors["bg"], borderwidth=0)
        style.configure("TNotebook.Tab", 
                        background=self.colors["light_bg"], 
                        foreground=self.colors["text"], 
                        padding=[20, 10],
                        font=("Segoe UI", 11))
        style.map("TNotebook.Tab",
                 background=[("selected", self.colors["primary"])],
                 foreground=[("selected", "#FFFFFF")])
        
        style.configure("TFrame", background=self.colors["bg"])
        
        style.configure("Treeview", 
                        background=self.colors["bg"],
                        foreground=self.colors["text"],
                        fieldbackground=self.colors["bg"],
                        font=("Segoe UI", 10),
                        rowheight=25)
        style.configure("Treeview.Heading", 
                        background=self.colors["primary"],
                        foreground="#FFFFFF",
                        font=("Segoe UI", 11, "bold"),
                        relief="flat")
        style.map("Treeview", background=[("selected", self.colors["secondary"])])
        
        style.configure("TScrollbar", background=self.colors["secondary"], troughcolor=self.colors["bg"], borderwidth=0, gripcount=0)
        style.map("TScrollbar", background=[('active', self.colors["primary"])])
        
    def create_widgets(self):
        # Upload Frame (top section)
        upload_frame = tk.Frame(self.root, bg=self.colors["bg"], pady=25)
        upload_frame.pack(fill="x", padx=20)
        
        upload_btn = tk.Button(
            upload_frame,
            text="Upload Dataset",
            command=self.upload_file,
            font=("Segoe UI", 12, "bold"),
            bg=self.colors["primary"],
            fg="#FFFFFF",
            activebackground=self.colors["button_hover"],
            activeforeground="#FFFFFF",
            padx=35,
            pady=12,
            relief="flat",
            cursor="hand2"
        )
        upload_btn.pack()
        
        # Notebook (Tabs)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(expand=True, fill="both", padx=20, pady=(0, 20))
        
        # Tab 1: Data Preview
        self.data_tab = tk.Frame(self.notebook, bg=self.colors["bg"])
        self.notebook.add(self.data_tab, text="Data Preview")
        
        # Treeview for data preview
        tree_frame = tk.Frame(self.data_tab, bg=self.colors["bg"])
        tree_frame.pack(expand=True, fill="both", padx=15, pady=15)
        
        self.data_tree = ttk.Treeview(tree_frame)
        data_scroll_y = ttk.Scrollbar(tree_frame, orient="vertical", command=self.data_tree.yview)
        data_scroll_x = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.data_tree.xview)
        self.data_tree.configure(yscrollcommand=data_scroll_y.set, xscrollcommand=data_scroll_x.set)
        
        data_scroll_y.pack(side="right", fill="y")
        data_scroll_x.pack(side="bottom", fill="x")
        self.data_tree.pack(expand=True, fill="both")
        
        # Tab 2: Data Profiling
        self.profiling_tab = tk.Frame(self.notebook, bg=self.colors["bg"])
        self.notebook.add(self.profiling_tab, text="Data Profiling")
        
        self.profiling_text = scrolledtext.ScrolledText(
            self.profiling_tab,
            wrap=tk.NONE,  # No word wrap to preserve table formatting
            font=("Consolas", 10),  # Monospace font for better alignment
            bg=self.colors["light_bg"],
            fg=self.colors["text"],
            insertbackground=self.colors["text"],
            relief="flat",
            padx=20,
            pady=20,
            state="disabled"
        )
        # Add horizontal scrollbar for profiling text
        prof_scroll_x = ttk.Scrollbar(self.profiling_tab, orient="horizontal", command=self.profiling_text.xview)
        self.profiling_text.configure(xscrollcommand=prof_scroll_x.set)
        
        prof_scroll_x.pack(side="bottom", fill="x", padx=20)
        self.profiling_text.pack(expand=True, fill="both", padx=20, pady=(20, 0))
        
        # Tab3: Data Cleaning
        self.cleaning_tab = tk.Frame(self.notebook, bg=self.colors["bg"])
        self.notebook.add(self.cleaning_tab, text="Data Cleaning")
        
        self.cleaning_text = scrolledtext.ScrolledText(
            self.cleaning_tab,
            wrap=tk.WORD,
            font=("Consolas", 11),
            bg=self.colors["light_bg"],
            fg=self.colors["text"],
            insertbackground=self.colors["text"],
            relief="flat",
            padx=20,
            pady=20,
            state="disabled"
        )
        self.cleaning_text.pack(expand=True, fill="both", padx=20, pady=20)
        
        # Tab4: EDA
        self.eda_tab = tk.Frame(self.notebook, bg=self.colors["bg"])
        self.notebook.add(self.eda_tab, text="Exploratory Analysis")
        
        self.eda_text = scrolledtext.ScrolledText(
            self.eda_tab,
            wrap=tk.NONE,  # No word wrap to preserve table formatting
            font=("Consolas", 10),  # Monospace font
            bg=self.colors["light_bg"],
            fg=self.colors["text"],
            insertbackground=self.colors["text"],
            relief="flat",
            padx=20,
            pady=20,
            state="disabled"
        )
        # Add horizontal scrollbar for EDA text
        eda_scroll_x = ttk.Scrollbar(self.eda_tab, orient="horizontal", command=self.eda_text.xview)
        self.eda_text.configure(xscrollcommand=eda_scroll_x.set)
        
        eda_scroll_x.pack(side="bottom", fill="x", padx=20)
        self.eda_text.pack(expand=True, fill="both", padx=20, pady=(20, 0))
        
        # Tab5: AI Assistant
        self.assistant_tab = tk.Frame(self.notebook, bg=self.colors["bg"])
        self.notebook.add(self.assistant_tab, text="AI Assistant")
        
        # Chat container
        chat_container = tk.Frame(self.assistant_tab, bg=self.colors["bg"])
        chat_container.pack(expand=True, fill="both", padx=20, pady=20)
        
        # Create a canvas for scrollable chat area
        self.chat_canvas = tk.Canvas(chat_container, bg=self.colors["light_bg"], highlightthickness=0)
        chat_scrollbar = ttk.Scrollbar(chat_container, orient="vertical", command=self.chat_canvas.yview)
        self.chat_scrollable_frame = tk.Frame(self.chat_canvas, bg=self.colors["light_bg"])
        
        self.chat_scrollable_frame.bind(
            "<Configure>",
            lambda e: self.chat_canvas.configure(scrollregion=self.chat_canvas.bbox("all"))
        )
        
        self.chat_canvas.create_window((0, 0), window=self.chat_scrollable_frame, anchor="nw")
        self.chat_canvas.configure(yscrollcommand=chat_scrollbar.set)
        
        # Bind mouse wheel for scrolling
        def _on_mousewheel(event):
            self.chat_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        self.chat_canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        self.chat_canvas.pack(side="left", fill="both", expand=True)
        chat_scrollbar.pack(side="right", fill="y")
        
        # Input area
        input_frame = tk.Frame(self.assistant_tab, bg=self.colors["bg"])
        input_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        self.input_text = tk.Text(
            input_frame,
            height=4,
            font=("Segoe UI", 11),
            bg=self.colors["light_bg"],
            fg=self.colors["text"],
            insertbackground=self.colors["text"],
            relief="flat",
            padx=20,
            pady=15
        )
        self.input_text.pack(side="left", expand=True, fill="x", padx=(0,15))
        
        send_btn = tk.Button(
            input_frame,
            text="Send",
            command=self.send_query,
            font=("Segoe UI", 12, "bold"),
            bg=self.colors["primary"],
            fg="#FFFFFF",
            activebackground=self.colors["button_hover"],
            activeforeground="#FFFFFF",
            padx=30,
            pady=12,
            relief="flat",
            cursor="hand2"
        )
        send_btn.pack(side="right")
        
        # Bind Enter key to send (Shift+Enter for new line)
        self.input_text.bind("<Return>", lambda e: self.send_query())
        
    def upload_file(self):
        file_path = filedialog.askopenfilename(
            title="Open Dataset",
            filetypes=[
                ("All Files", "*.*"),
                ("CSV Files", "*.csv"),
                ("Excel Files", "*.xlsx *.xls"),
                ("XML Files", "*.xml"),
                ("JSON Files", "*.json")
            ]
        )
        if file_path:
            self.load_data(file_path)
            
    def load_data(self, file_path):
        def task():
            try:
                self.df = self.data_ingestion.load_data(file_path)
                # Reset chat history when new data is loaded
                self.chat_history = []
                self.llm_assistant.chat_history = []
                self.root.after(0, lambda: self.display_data(self.df))
                self.root.after(0, lambda: self.profile_data(self.df))
                # Auto-run data cleaning
                self.root.after(0, lambda: self.clean_data())
            except Exception as e:
                error_msg = str(e)
                self.root.after(0, lambda: messagebox.showerror("Error", error_msg))
        
        threading.Thread(target=task, daemon=True).start()
        
    def display_data(self, df):
        # Clear existing data
        for item in self.data_tree.get_children():
            self.data_tree.delete(item)
            
        # Set columns
        self.data_tree["columns"] = list(df.columns)
        self.data_tree["show"] = "headings"
        for col in df.columns:
            self.data_tree.heading(col, text=col)
            self.data_tree.column(col, width=120)
            
        # Insert rows
        for i, row in df.iterrows():
            self.data_tree.insert("", "end", values=list(row))
            
    def profile_data(self, df):
        profiler = DataProfiler(df)
        profile_report = profiler.generate_profile()
        self.profiling_text.config(state="normal")
        self.profiling_text.delete(1.0, tk.END)
        self.profiling_text.insert(tk.END, profile_report)
        self.profiling_text.config(state="disabled")
        
    def clean_data(self):
        if self.df is None:
            return
            
        def task():
            try:
                cleaner = DataCleaner(self.df)
                self.cleaned_df = cleaner.clean()
                cleaning_report = cleaner.generate_report()
                
                def update_ui():
                    self.cleaning_text.config(state="normal")
                    self.cleaning_text.delete(1.0, tk.END)
                    self.cleaning_text.insert(tk.END, cleaning_report)
                    self.cleaning_text.config(state="disabled")
                    self.display_data(self.cleaned_df)
                    # Auto-run EDA after cleaning
                    self.run_eda()
                
                self.root.after(0, update_ui)
            except Exception as e:
                error_msg = str(e)
                self.root.after(0, lambda: messagebox.showerror("Error", error_msg))
        
        threading.Thread(target=task, daemon=True).start()
        
    def run_eda(self):
        df_to_use = self.cleaned_df if self.cleaned_df is not None else self.df
        if df_to_use is None:
            return
            
        def task():
            try:
                eda = EDA(df_to_use)
                eda_report = eda.generate_eda_report()
                
                def update_ui():
                    self.eda_text.config(state="normal")
                    self.eda_text.delete(1.0, tk.END)
                    self.eda_text.insert(tk.END, eda_report)
                    self.eda_text.config(state="disabled")
                
                self.root.after(0, update_ui)
            except Exception as e:
                error_msg = str(e)
                self.root.after(0, lambda: messagebox.showerror("Error", error_msg))
        
        threading.Thread(target=task, daemon=True).start()
        
    def extract_python_code(self, text):
        # Extract Python code between ```python and ``` tags
        pattern = r"```python(.*?)```"
        matches = re.findall(pattern, text, re.DOTALL)
        return matches if matches else []

    def fix_column_names(self, code, valid_columns):
        """Fix column names in code to match valid_columns exactly"""
        import re
        fixed_code = code
        # First, find all quoted strings that might be column names
        pattern = r"'([^']+)'|\"([^\"]+)\""
        matches = re.findall(pattern, fixed_code)
        
        for match in matches:
            col_candidate = match[0] if match[0] else match[1]
            # Clean the candidate: remove extra spaces, normalize
            cleaned_candidate = ' '.join(col_candidate.strip().split())
            # Find best match in valid_columns
            best_match = None
            # First check exact match (case-insensitive)
            for valid_col in valid_columns:
                if valid_col.lower() == cleaned_candidate.lower():
                    best_match = valid_col
                    break
            # If no exact match, check partial
            if not best_match:
                for valid_col in valid_columns:
                    if cleaned_candidate.lower() in valid_col.lower() or valid_col.lower() in cleaned_candidate.lower():
                        best_match = valid_col
                        break
            # If we found a match, replace in code
            if best_match and best_match != col_candidate:
                # Replace both single and double quoted versions
                fixed_code = fixed_code.replace(f"'{col_candidate}'", f"'{best_match}'")
                fixed_code = fixed_code.replace(f'"{col_candidate}"', f'"{best_match}"')
        return fixed_code

    def execute_code(self, code, df):
        figures = []
        text_output = ""
        try:
            # First, fix any column names in the code
            valid_columns = list(df.columns)
            code = self.fix_column_names(code, valid_columns)
            
            # Remove any plt.show() calls
            code = re.sub(r'plt\.show\(\)', '', code)
            plt.close('all')
            
            # Check for vague code: result_text = 'column_name' (just a string literal)
            vague_pattern = r"result_text\s*=\s*['\"](.*?)['\"]"
            match = re.search(vague_pattern, code)
            if match:
                assigned_value = match.group(1)
                # If the assigned value is a single column name (with no analysis), reject it
                if assigned_value in valid_columns or assigned_value.lower() in [col.lower() for col in valid_columns]:
                    return f"Error: Vague code detected. You must perform a meaningful analysis (count, sum, groupby, etc.), not just assign a column name to result_text.", []
            
            namespace = {
                'df': df,
                'plt': plt,
                'pd': pd,
                'np': __import__('numpy'),
                'sns': __import__('seaborn')
            }
            
            import io
            import sys
            old_stdout = sys.stdout
            sys.stdout = captured_output = io.StringIO()
            
            try:
                exec(code, namespace)
            except SyntaxError as se:
                text_output = f"Syntax Error: {se.msg} (line {se.lineno})"
            except NameError as ne:
                text_output = f"Name Error: {str(ne)}"
            except Exception as e:
                text_output = f"Error: {str(e)}"
            else:
                sys.stdout = old_stdout
                printed_text = captured_output.getvalue()
                
                for i in plt.get_fignums():
                    fig = plt.figure(i)
                    figures.append(fig)
                
                # Use result_text first, then printed output
                if 'result_text' in namespace:
                    text_output = namespace['result_text']
                    if printed_text:
                        text_output += f"\n\nAdditional output:\n{printed_text}"
                elif printed_text:
                    text_output = printed_text
                else:
                    text_output = "Code executed successfully but produced no text output."
            
            return text_output, figures
        except Exception as e:
            import traceback
            traceback.print_exc()
            return f"Unexpected error: {str(e)}", []

    def send_query(self):
        query = self.input_text.get(1.0, tk.END).strip()
        if not query:
            return
            
        df_to_use = self.cleaned_df if self.cleaned_df is not None else self.df
        if df_to_use is None:
            messagebox.showwarning("Warning", "Please upload a dataset first!")
            return
            
        # Clear input
        self.input_text.delete(1.0, tk.END)
        
        # Record original chat history length
        original_history_length = len(self.chat_history)
        
        # Add user query to chat history and display
        self.chat_history.append({"role": "user", "content": query})
        self.display_chat_messages()
        
        def task():
            try:
                max_retries = 3
                retry_count = 0
                final_response = ""
                all_figures = []
                success = False
                last_error = ""
                
                # Step 1: Get initial code from LLM (don't add to history yet)
                response = self.llm_assistant.process_query(query, df_to_use, add_to_history=False)
                
                while retry_count < max_retries and not success:
                    # Extract code blocks
                    code_blocks = self.extract_python_code(response)
                    all_text_output = ""
                    all_figures = []
                    code_error = ""
                    
                    # Execute all code blocks
                    for code in code_blocks:
                        text_out, figs = self.execute_code(code, df_to_use)
                        all_text_output += text_out
                        all_figures.extend(figs)
                        if "Error" in text_out or "error" in text_out:
                            code_error = text_out
                    
                    # Check if any errors occurred
                    if code_error:
                        retry_count += 1
                        last_error = code_error
                        if retry_count < max_retries:
                            # Ask LLM to fix the code with specific instructions
                            fix_prompt = f"""The code you generated failed with the following error:
{code_error}

CRITICAL REMINDERS TO FIX THIS:
- NEVER assign result_text = 'column name'!
- ALWAYS perform a meaningful analysis (count, sum, mean, groupby, etc.)!
- For "demand" or "popularity" questions: group by category and sum a numeric column like quantity or sales!
- Make sure to use the exact column names from the dataset!

Please fix the code and provide a corrected version in a ```python block."""
                            response = self.llm_assistant.process_query(fix_prompt, df_to_use, add_to_history=False)
                        else:
                            # Max retries reached, use error as final response
                            final_response = f"Could not execute code successfully after {max_retries} attempts.\nLast error: {last_error}"
                    else:
                        success = True
                        # Now ask LLM to explain the results simply (don't add to history)
                        explain_prompt = f"""Here are the results of the analysis:
{all_text_output}

Please explain these results in simple, to-the-point terms that directly answer the original question: '{query}'.
Do NOT include any code in your response."""
                        final_response = self.llm_assistant.process_query(explain_prompt, df_to_use, add_to_history=False)
                        # Add the execution results to the final response
                        if all_text_output:
                            final_response += "\n\n**Supporting Data:**\n" + all_text_output
                
                # Add the original user query and final assistant response to history
                self.llm_assistant.chat_history.append({"role": "user", "content": query})
                self.llm_assistant.chat_history.append({"role": "assistant", "content": final_response})
                
                # Add final response and figures to UI chat history
                self.chat_history.append({"role": "assistant", "content": final_response, "figures": all_figures})
                self.root.after(0, lambda: self.display_chat_messages())
            except Exception as e:
                error_msg = str(e)
                import traceback
                traceback.print_exc()
                self.root.after(0, lambda: messagebox.showerror("Error", error_msg))
        
        threading.Thread(target=task, daemon=True).start()
        
    def display_chat_messages(self):
        # Clear existing chat widgets
        for widget in self.chat_scrollable_frame.winfo_children():
            widget.destroy()
        
        for msg in self.chat_history:
            if msg["role"] == "user":
                # User message label with copy button
                user_header = tk.Frame(self.chat_scrollable_frame, bg=self.colors["light_bg"])
                user_header.pack(fill="x", padx=30, pady=(15, 5))
                
                user_label = tk.Label(
                    user_header,
                    text="You",
                    bg=self.colors["light_bg"],
                    fg=self.colors["primary"],
                    font=("Segoe UI", 11, "bold"),
                    anchor="w"
                )
                user_label.pack(side="left")
                
                # Copy button for user message
                user_copy_btn = tk.Button(
                    user_header,
                    text="Copy",
                    command=lambda text=msg["content"]: self.copy_to_clipboard(text),
                    bg=self.colors["light_bg"],
                    fg=self.colors["primary"],
                    font=("Segoe UI", 9),
                    relief="flat",
                    cursor="hand2"
                )
                user_copy_btn.pack(side="right")
                
                # User message bubble
                user_bubble = tk.Label(
                    self.chat_scrollable_frame,
                    text=msg["content"],
                    bg=self.colors["user_bubble"],
                    fg=self.colors["user_text"],
                    font=("Segoe UI", 11),
                    wraplength=800,
                    justify="left",
                    anchor="w",
                    padx=15,
                    pady=10
                )
                user_bubble.pack(fill="x", padx=30, pady=(0, 15))
            else:
                # AI message label with copy button
                ai_header = tk.Frame(self.chat_scrollable_frame, bg=self.colors["light_bg"])
                ai_header.pack(fill="x", padx=30, pady=(15, 5))
                
                ai_label = tk.Label(
                    ai_header,
                    text="AI Assistant",
                    bg=self.colors["light_bg"],
                    fg="#666666",
                    font=("Segoe UI", 11, "bold"),
                    anchor="w"
                )
                ai_label.pack(side="left")
                
                # Copy button for AI message
                ai_copy_btn = tk.Button(
                    ai_header,
                    text="Copy",
                    command=lambda text=msg["content"]: self.copy_to_clipboard(text),
                    bg=self.colors["light_bg"],
                    fg=self.colors["primary"],
                    font=("Segoe UI", 9),
                    relief="flat",
                    cursor="hand2"
                )
                ai_copy_btn.pack(side="right")
                
                # AI message bubble
                ai_bubble = tk.Label(
                    self.chat_scrollable_frame,
                    text=msg["content"],
                    bg=self.colors["ai_bubble"],
                    fg=self.colors["ai_text"],
                    font=("Segoe UI", 11),
                    wraplength=800,
                    justify="left",
                    anchor="w",
                    padx=15,
                    pady=10
                )
                ai_bubble.pack(fill="x", padx=30, pady=(0, 15))
                # Display figures
                if "figures" in msg:
                    for fig in msg["figures"]:
                        # Create a frame to contain the figure with a background for contrast
                        fig_frame = tk.Frame(self.chat_scrollable_frame, bg="#FFFFFF", padx=10, pady=10)
                        fig_frame.pack(fill="x", padx=30, pady=(0, 15))
                        
                        # Figure header with download button
                        fig_header = tk.Frame(fig_frame, bg="#FFFFFF")
                        fig_header.pack(fill="x", pady=(0, 5))
                        
                        download_btn = tk.Button(
                            fig_header,
                            text="Download",
                            command=lambda f=fig: self.download_figure(f),
                            bg="#0078D7",
                            fg="white",
                            font=("Segoe UI", 9),
                            relief="flat",
                            cursor="hand2"
                        )
                        download_btn.pack(side="right")
                        
                        canvas = FigureCanvasTkAgg(fig, master=fig_frame)
                        canvas.draw()
                        # Make the canvas widget resize with the frame
                        canvas_widget = canvas.get_tk_widget()
                        canvas_widget.pack(fill="both", expand=True)
        
        # Scroll to bottom
        self.chat_canvas.update_idletasks()
        self.chat_canvas.yview_moveto(1)
        
    def copy_to_clipboard(self, text):
        """Copy text to clipboard"""
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.root.update()
    
    def download_figure(self, fig):
        """Download figure as PNG file"""
        from tkinter import filedialog
        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG Files", "*.png"), ("PDF Files", "*.pdf"), ("All Files", "*.*")],
            title="Save Figure As"
        )
        if file_path:
            fig.savefig(file_path, dpi=300, bbox_inches='tight')


def main():
    root = tk.Tk()
    app = BusinessAIApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

