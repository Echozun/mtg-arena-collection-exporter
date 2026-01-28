#!/usr/bin/env python3
"""
MTG Arena Collection Exporter
Simple GUI tool to export your Arena collection to text format.
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import subprocess
import requests
import time
import threading
from pathlib import Path
import sys

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from collection_parser import CollectionParser
from card_database import CardDatabase


class ArenaExporterGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("MTG Arena Collection Exporter")
        self.root.geometry("900x750")
        self.root.resizable(True, True)

        self.daemon_process = None
        self.daemon_running = False
        self.collection_data = None
        self.card_db = CardDatabase()
        self.dark_mode = True  # Default to dark mode
        self.total_cards = 0
        self.unknown_cards = 0
        self.unknown_grpids = []  # Track unknown IDs for debugging

        self.setup_ui()
        self.apply_theme()
        self.start_daemon()

    def setup_ui(self):
        """Create the GUI interface."""
        # Title
        title_frame = ttk.Frame(self.root, padding=10)
        title_frame.pack(fill=tk.X)

        title_label = ttk.Label(
            title_frame,
            text="MTG Arena Collection Exporter",
            font=("Arial", 16, "bold")
        )
        title_label.pack()

        subtitle_label = ttk.Label(
            title_frame,
            text="Export your Arena collection to text format",
            font=("Arial", 10)
        )
        subtitle_label.pack()

        # Status Section
        status_frame = ttk.LabelFrame(self.root, text="Status", padding=10)
        status_frame.pack(fill=tk.X, padx=10, pady=5)

        self.status_text = tk.StringVar(value="Initializing...")
        status_label = ttk.Label(status_frame, textvariable=self.status_text)
        status_label.pack()

        # Control Buttons
        button_frame = ttk.Frame(self.root, padding=10)
        button_frame.pack(fill=tk.X)

        self.scan_button = ttk.Button(
            button_frame,
            text="Scan Collection",
            command=self.scan_collection,
            state=tk.DISABLED
        )
        self.scan_button.pack(side=tk.LEFT, padx=5)

        self.copy_button = ttk.Button(
            button_frame,
            text="Copy to Clipboard",
            command=self.copy_to_clipboard,
            state=tk.DISABLED
        )
        self.copy_button.pack(side=tk.LEFT, padx=5)

        self.save_button = ttk.Button(
            button_frame,
            text="Save to File",
            command=self.save_to_file,
            state=tk.DISABLED
        )
        self.save_button.pack(side=tk.LEFT, padx=5)

        # Debug button for unknown cards
        self.debug_button = ttk.Button(
            button_frame,
            text="Debug Unknown Cards",
            command=self.debug_unknown_cards,
            state=tk.DISABLED
        )
        self.debug_button.pack(side=tk.RIGHT, padx=5)

        # Theme toggle button
        self.theme_button = ttk.Button(
            button_frame,
            text="☀ Light Mode",
            command=self.toggle_theme
        )
        self.theme_button.pack(side=tk.RIGHT, padx=5)

        # Stats Section
        stats_frame = ttk.Frame(self.root, padding=5)
        stats_frame.pack(fill=tk.X, padx=10)

        self.stats_label = ttk.Label(
            stats_frame,
            text="Total Cards: 0 | Unknown Cards: 0",
            font=("Arial", 10, "bold")
        )
        self.stats_label.pack()

        # Collection Output
        output_frame = ttk.LabelFrame(self.root, text="Collection", padding=10)
        output_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.output_text = scrolledtext.ScrolledText(
            output_frame,
            wrap=tk.WORD,
            width=80,
            height=30,
            font=("Consolas", 9)
        )
        self.output_text.pack(fill=tk.BOTH, expand=True)

        # Progress bar
        self.progress = ttk.Progressbar(
            self.root,
            mode='determinate'
        )
        self.progress.pack(fill=tk.X, padx=10, pady=5)

        # Progress label
        self.progress_label = ttk.Label(
            self.root,
            text="",
            font=("Arial", 8)
        )
        self.progress_label.pack()

        # Footer
        footer_frame = ttk.Frame(self.root, padding=5)
        footer_frame.pack(fill=tk.X)

        footer_label = ttk.Label(
            footer_frame,
            text="Make sure MTG Arena is running and you've opened your Collection tab",
            font=("Arial", 8)
        )
        footer_label.pack()

    def apply_theme(self):
        """Apply dark or light theme."""
        style = ttk.Style()

        if self.dark_mode:
            # Dark mode colors
            bg_color = "#2b2b2b"
            fg_color = "#e0e0e0"
            text_bg = "#1e1e1e"
            text_fg = "#d4d4d4"
            select_bg = "#404040"
            button_bg = "#3c3c3c"
            frame_bg = "#363636"

            self.root.configure(bg=bg_color)

            # Configure ttk styles for dark mode
            style.theme_use('clam')

            style.configure('.',
                background=bg_color,
                foreground=fg_color,
                fieldbackground=text_bg,
                bordercolor=bg_color,
                darkcolor=bg_color,
                lightcolor=bg_color
            )

            style.configure('TFrame',
                background=bg_color
            )

            style.configure('TLabelframe',
                background=bg_color,
                foreground=fg_color,
                bordercolor=frame_bg,
                darkcolor=bg_color,
                lightcolor=bg_color
            )

            style.configure('TLabelframe.Label',
                background=bg_color,
                foreground=fg_color
            )

            style.configure('TLabel',
                background=bg_color,
                foreground=fg_color
            )

            style.configure('TButton',
                background=button_bg,
                foreground=fg_color,
                bordercolor=frame_bg,
                focuscolor=select_bg,
                lightcolor=button_bg,
                darkcolor=button_bg
            )

            style.map('TButton',
                background=[('active', select_bg), ('pressed', select_bg)],
                foreground=[('active', fg_color)]
            )

            style.configure('TProgressbar',
                background='#0078d7',
                troughcolor=frame_bg,
                bordercolor=bg_color,
                lightcolor='#0078d7',
                darkcolor='#0078d7'
            )

            self.output_text.configure(
                bg=text_bg,
                fg=text_fg,
                insertbackground=text_fg,
                selectbackground=select_bg,
                selectforeground=text_fg
            )

        else:
            # Light mode colors
            bg_color = "#f0f0f0"
            fg_color = "#000000"
            text_bg = "#ffffff"
            text_fg = "#000000"
            select_bg = "#0078d7"

            self.root.configure(bg=bg_color)

            # Use default theme for light mode
            style.theme_use('vista' if sys.platform == 'win32' else 'clam')

            style.configure('.',
                background=bg_color,
                foreground=fg_color
            )

            self.output_text.configure(
                bg=text_bg,
                fg=text_fg,
                insertbackground=text_fg,
                selectbackground=select_bg,
                selectforeground="#ffffff"
            )

    def toggle_theme(self):
        """Toggle between dark and light mode."""
        self.dark_mode = not self.dark_mode
        self.apply_theme()

    def debug_unknown_cards(self):
        """Export unknown card grpIds for debugging."""
        if not self.unknown_grpids:
            messagebox.showinfo("Debug", "No unknown cards to debug")
            return

        # Test first 10 unknown IDs against Scryfall
        debug_output = []
        debug_output.append(f"Debugging {len(self.unknown_grpids)} unknown cards\n")
        debug_output.append("=" * 60 + "\n\n")
        debug_output.append("Testing first 10 unknown grpIds against Scryfall:\n\n")

        for i, grp_id in enumerate(self.unknown_grpids[:10]):
            try:
                url = f"https://api.scryfall.com/cards/arena/{grp_id}"
                response = requests.get(url, timeout=5)
                debug_output.append(f"grpId {grp_id}: HTTP {response.status_code}\n")
                if response.status_code == 200:
                    data = response.json()
                    debug_output.append(f"  → Found: {data.get('name')} ({data.get('set').upper()})\n")
                elif response.status_code == 404:
                    debug_output.append(f"  → Not found in Scryfall database\n")
                else:
                    debug_output.append(f"  → Response: {response.text[:100]}\n")
                time.sleep(0.2)
            except Exception as e:
                debug_output.append(f"grpId {grp_id}: Error - {e}\n")

        debug_output.append("\n" + "=" * 60 + "\n")
        debug_output.append(f"\nAll {len(self.unknown_grpids)} unknown grpIds:\n")
        debug_output.append(", ".join(self.unknown_grpids))

        # Save to file in data directory
        debug_file = Path(__file__).parent / "data" / "debug_unknown_cards.txt"
        debug_file.parent.mkdir(exist_ok=True)
        debug_file.write_text("".join(debug_output), encoding='utf-8')

        # Also show in a message box
        summary = f"Found {len(self.unknown_grpids)} unknown cards.\n\n"
        summary += "First 10 test results:\n"
        for line in debug_output[4:14]:  # Get test results
            if line.startswith("grpId"):
                summary += line

        result = messagebox.askquestion(
            "Debug Complete",
            f"{summary}\n\nDebug file saved to:\n{debug_file}\n\nOpen the file now?",
            icon='info'
        )

        if result == 'yes':
            import os
            os.startfile(str(debug_file))

    def start_daemon(self):
        """Start the mtga-tracker-daemon."""
        self.status_text.set("Starting daemon...")

        def _start():
            daemon_path = Path(__file__).parent / "bin" / "mtga-tracker-daemon.exe"

            if not daemon_path.exists():
                self.status_text.set("ERROR: Daemon not found!")
                messagebox.showerror(
                    "Error",
                    f"mtga-tracker-daemon.exe not found at:\n{daemon_path}"
                )
                return

            # Check if already running
            try:
                response = requests.get("http://localhost:6842/status", timeout=1)
                if response.status_code == 200:
                    self.daemon_running = True
                    self.status_text.set("✓ Daemon already running")
                    self.scan_button.config(state=tk.NORMAL)
                    return
            except:
                pass

            # Start daemon
            try:
                self.daemon_process = subprocess.Popen(
                    [str(daemon_path)],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
                )

                # Wait for it to start
                for _ in range(10):
                    time.sleep(0.5)
                    try:
                        response = requests.get("http://localhost:6842/status", timeout=1)
                        if response.status_code == 200:
                            self.daemon_running = True
                            self.status_text.set("✓ Daemon started successfully")
                            self.scan_button.config(state=tk.NORMAL)
                            return
                    except:
                        continue

                self.status_text.set("ERROR: Daemon failed to start")
                messagebox.showerror(
                    "Error",
                    "Failed to start daemon.\nMake sure MTG Arena is running."
                )

            except Exception as e:
                self.status_text.set(f"ERROR: {e}")
                messagebox.showerror("Error", f"Failed to start daemon:\n{e}")

        threading.Thread(target=_start, daemon=True).start()

    def scan_collection(self):
        """Scan the Arena collection."""
        self.scan_button.config(state=tk.DISABLED)
        self.output_text.delete(1.0, tk.END)
        self.output_text.insert(tk.END, "Scanning collection...\n\n")
        self.progress['value'] = 0
        self.progress_label.config(text="")

        def _scan():
            try:
                # Scan collection
                parser = CollectionParser()
                self.collection_data = parser.scan_collection()

                cards = self.collection_data.get('cards', {})
                total = len(cards)

                self.output_text.insert(tk.END, f"Fetching card names for {total} cards...\n")
                self.output_text.insert(tk.END, "(This may take a few minutes on first run)\n\n")

                # Fetch card data with progress
                grp_ids = list(cards.keys())
                card_info_map = {}
                unknown_count = 0

                # Track all unknowns for debugging
                self.unknown_grpids = []
                skipped_count = 0

                for i, grp_id in enumerate(grp_ids):
                    # Update progress bar
                    progress = int((i / total) * 100)
                    self.progress['value'] = progress
                    self.progress_label.config(text=f"Fetching card {i+1}/{total}")
                    self.root.update_idletasks()

                    # Try to get card info
                    card_info = self.card_db.get_card_info_with_fallback(grp_id, log_errors=False, skip_tokens=True)
                    if card_info == "SKIP":
                        # Skip tokens/cosmetics - don't include in output
                        skipped_count += 1
                        continue
                    elif card_info:
                        card_info_map[grp_id] = card_info
                    else:
                        unknown_count += 1
                        self.unknown_grpids.append(grp_id)

                # Complete progress
                self.progress['value'] = 100
                self.progress_label.config(text="Formatting output...")

                # Format output - group by unique card print (name + set + collector_num)
                card_map = {}  # key: (name, set, collector_num), value: total_quantity

                for grp_id, quantity in cards.items():
                    card_info = card_info_map.get(grp_id)
                    if card_info:
                        name = card_info.get('name', 'Unknown')
                        set_code = card_info.get('set', 'XXX').upper()
                        collector_num = card_info.get('collector_number', '0')
                        key = (name, set_code, collector_num)
                    else:
                        # Keep unknown cards with grpId as identifier
                        key = (f'Unknown Card (grpId: {grp_id})', 'UNK', grp_id)

                    # Sum quantities for duplicate prints
                    if key in card_map:
                        card_map[key] += quantity
                    else:
                        card_map[key] = quantity

                # Sort by card name, then set, then collector number
                sorted_cards = sorted(card_map.items(), key=lambda x: (x[0][0], x[0][1], x[0][2]))

                # Create output lines
                output_lines = []
                for (name, set_code, collector_num), quantity in sorted_cards:
                    if name.startswith('Unknown Card'):
                        output_lines.append(f"{quantity} {name}")
                    else:
                        output_lines.append(f"{quantity} {name} ({set_code}) {collector_num}")

                # Display
                self.output_text.delete(1.0, tk.END)
                self.output_text.insert(tk.END, "\n".join(output_lines))

                # Update stats
                actual_cards = len(card_info_map)
                self.total_cards = actual_cards
                self.unknown_cards = unknown_count

                stats_text = f"Total Cards: {actual_cards} | Skipped (tokens/cosmetics): {skipped_count}"
                if unknown_count > 0:
                    stats_text += f" | Unknown: {unknown_count}"
                    if self.unknown_grpids:
                        stats_text += f" (Sample: {', '.join(self.unknown_grpids[:3])})"

                self.stats_label.config(text=stats_text)

                status_msg = f"✓ Scanned {actual_cards} cards"
                if skipped_count > 0:
                    status_msg += f" (skipped {skipped_count} tokens/cosmetics)"
                if unknown_count > 0:
                    status_msg += f" ({unknown_count} unknown - click Debug to investigate)"

                self.status_text.set(status_msg)
                self.copy_button.config(state=tk.NORMAL)
                self.save_button.config(state=tk.NORMAL)
                self.debug_button.config(state=tk.NORMAL if unknown_count > 0 else tk.DISABLED)
                self.progress_label.config(text="✓ Complete!")

            except Exception as e:
                self.output_text.delete(1.0, tk.END)
                self.output_text.insert(tk.END, f"ERROR: {e}\n\n")
                self.output_text.insert(tk.END, "Troubleshooting:\n")
                self.output_text.insert(tk.END, "1. Make sure MTG Arena is running\n")
                self.output_text.insert(tk.END, "2. Open your Collection tab in Arena\n")
                self.output_text.insert(tk.END, "3. Browse through some cards\n")
                self.output_text.insert(tk.END, "4. Try scanning again\n")
                self.status_text.set("ERROR: Scan failed")
                self.progress_label.config(text="✗ Scan failed")

            finally:
                self.progress['value'] = 0
                self.scan_button.config(state=tk.NORMAL)

        threading.Thread(target=_scan, daemon=True).start()

    def copy_to_clipboard(self):
        """Copy collection to clipboard."""
        content = self.output_text.get(1.0, tk.END).strip()
        self.root.clipboard_clear()
        self.root.clipboard_append(content)
        self.status_text.set("✓ Copied to clipboard")
        messagebox.showinfo("Success", "Collection copied to clipboard!")

    def save_to_file(self):
        """Save collection to text file."""
        content = self.output_text.get(1.0, tk.END).strip()

        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            initialfile="arena_collection.txt"
        )

        if file_path:
            try:
                Path(file_path).write_text(content, encoding='utf-8')
                self.status_text.set(f"✓ Saved to {Path(file_path).name}")
                messagebox.showinfo("Success", f"Collection saved to:\n{file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save file:\n{e}")

    def cleanup(self):
        """Cleanup on exit."""
        if self.daemon_process:
            self.daemon_process.terminate()


def main():
    root = tk.Tk()
    app = ArenaExporterGUI(root)
    root.protocol("WM_DELETE_WINDOW", lambda: (app.cleanup(), root.destroy()))
    root.mainloop()


if __name__ == "__main__":
    main()
