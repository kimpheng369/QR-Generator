import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk
from PIL import Image
import subprocess
import pyperclip

import formatters
import generator

class QRCodeStudioApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("QR Code Studio Pro")
        self.geometry("1100x680")
        self.minsize(1000, 600)

        # State Variables
        self.current_type = "Link"  # Default selected QR type
        self.qr_image = None        # Stores the current PIL image
        self.temp_filename = "temp_qr.png" # Temporary file for clipboard actions
        
        # Color palettes presets (Name, Fore, Back)
        self.presets = [
            ("Classic Dark", "#1F2937", "#FFFFFF"),
            ("Neon Blue", "#2563EB", "#0F172A"),
            ("Royal Purple", "#7C3AED", "#FFFFFF"),
            ("Forest Green", "#059669", "#FFFFFF"),
            ("Sunset Gold", "#D97706", "#FFFBEB"),
            ("Dual Shadow", "#312E81", "#EEF2F6")
        ]

        self.setup_ui()
        self.select_type("Link")
        self.generate_qr()

    def setup_ui(self):
        # Configure Grid Layout (3-Column Layout)
        self.grid_columnconfigure(0, weight=0, minsize=280)
        self.grid_columnconfigure(1, weight=1, minsize=420)
        self.grid_columnconfigure(2, weight=0, minsize=380)
        self.grid_rowconfigure(0, weight=1)

        # ------------------- LEFT SIDEBAR -------------------
        self.sidebar = ctk.CTkFrame(self, width=280, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)
        
        # Sidebar Logo / Title
        self.logo_label = ctk.CTkLabel(
            self.sidebar, 
            text="QR Studio Pro", 
            font=ctk.CTkFont(size=22, weight="bold", family="Segoe UI")
        )
        self.logo_label.pack(padx=20, pady=(30, 20))

        # Divider
        self.div1 = ctk.CTkFrame(self.sidebar, height=2, fg_color="gray30")
        self.div1.pack(fill="x", padx=20, pady=10)

        # Category Buttons (Navigation)
        self.nav_label = ctk.CTkLabel(
            self.sidebar, 
            text="INPUT TYPE", 
            text_color="gray50",
            font=ctk.CTkFont(size=11, weight="bold")
        )
        self.nav_label.pack(anchor="w", padx=25, pady=(5, 5))

        self.nav_buttons = {}
        types = [
            ("Link / URL", "Link"),
            ("Plain Text", "Text"),
            ("Wi-Fi Network", "WiFi"),
            ("Contact (vCard)", "Contact"),
            ("Email Message", "Email"),
            ("SMS Message", "SMS")
        ]
        
        for name, key in types:
            btn = ctk.CTkButton(
                self.sidebar,
                text=name,
                fg_color="transparent",
                text_color=("gray10", "gray90"),
                anchor="w",
                font=ctk.CTkFont(size=14, weight="bold"),
                height=40,
                corner_radius=8,
                command=lambda k=key: self.select_type(k)
            )
            btn.pack(fill="x", padx=15, pady=2)
            self.nav_buttons[key] = btn

        # Divider
        self.div2 = ctk.CTkFrame(self.sidebar, height=2, fg_color="gray30")
        self.div2.pack(fill="x", padx=20, pady=(20, 10))

        # Appearance Settings
        self.theme_label = ctk.CTkLabel(
            self.sidebar, 
            text="THEME MODE", 
            text_color="gray50",
            font=ctk.CTkFont(size=11, weight="bold")
        )
        self.theme_label.pack(anchor="w", padx=25, pady=(5, 5))

        self.theme_switch = ctk.CTkSwitch(
            self.sidebar, 
            text="Dark Theme", 
            command=self.toggle_theme,
            font=ctk.CTkFont(size=13)
        )
        self.theme_switch.select()  # Set switch state to ON (Dark Mode)
        self.theme_switch.pack(anchor="w", padx=25, pady=5)

        # Info footer
        self.version_label = ctk.CTkLabel(
            self.sidebar, 
            text="v1.0.0 • Powered by Python", 
            text_color="gray50",
            font=ctk.CTkFont(size=10)
        )
        self.version_label.pack(side="bottom", pady=15)

        # ------------------- MIDDLE PANEL (CONFIG FORM) -------------------
        self.form_panel = ctk.CTkFrame(self, corner_radius=15, fg_color="transparent")
        self.form_panel.grid(row=0, column=1, sticky="nsew", padx=25, pady=25)
        self.form_panel.grid_rowconfigure(0, weight=0) # Title
        self.form_panel.grid_rowconfigure(1, weight=1) # Form fields scrollbox
        self.form_panel.grid_columnconfigure(0, weight=1)

        # Header for the active mode
        self.form_title = ctk.CTkLabel(
            self.form_panel, 
            text="Configure QR Code", 
            font=ctk.CTkFont(size=20, weight="bold")
        )
        self.form_title.grid(row=0, column=0, sticky="w", pady=(0, 20))

        # A container that holds our dynamically swapped forms
        self.form_container = ctk.CTkScrollableFrame(self.form_panel, fg_color=("gray95", "gray15"), corner_radius=12)
        self.form_container.grid(row=1, column=0, sticky="nsew")
        self.form_container.grid_columnconfigure(0, weight=1)

        # Pre-create all type-specific forms
        self.create_forms()

        # ------------------- RIGHT PANEL (PREVIEW & EXPORT) -------------------
        self.preview_panel = ctk.CTkFrame(self, width=380, corner_radius=15, fg_color=("gray90", "gray18"))
        self.preview_panel.grid(row=0, column=2, sticky="nsew", padx=(0, 25), pady=25)
        self.preview_panel.grid_columnconfigure(0, weight=1)
        self.preview_panel.grid_rowconfigure(1, weight=1) # Preview Box

        # Header
        self.preview_title = ctk.CTkLabel(
            self.preview_panel, 
            text="Live Preview", 
            font=ctk.CTkFont(size=18, weight="bold")
        )
        self.preview_title.pack(anchor="w", padx=25, pady=(20, 10))

        # QR Code Display area inside a Card
        self.qr_card = ctk.CTkFrame(self.preview_panel, fg_color=("white", "gray10"), corner_radius=12, width=280, height=280)
        self.qr_card.pack(padx=25, pady=10, fill="both", expand=True)
        self.qr_card.pack_propagate(False)

        self.qr_preview_label = ctk.CTkLabel(self.qr_card, text="Generating Preview...")
        self.qr_preview_label.pack(fill="both", expand=True, padx=15, pady=15)

        # Status indicator
        self.status_label = ctk.CTkLabel(
            self.preview_panel, 
            text="Status: Ready", 
            text_color="gray50",
            font=ctk.CTkFont(size=12)
        )
        self.status_label.pack(pady=5)

        # Customization Settings (Inside Preview Panel for spacing layout)
        self.custom_settings_frame = ctk.CTkFrame(self.preview_panel, fg_color="transparent")
        self.custom_settings_frame.pack(fill="x", padx=25, pady=10)

        # Color customizer dropdown/presets
        ctk.CTkLabel(self.custom_settings_frame, text="Style Presets & Design", font=ctk.CTkFont(size=13, weight="bold")).grid(row=0, column=0, columnspan=2, sticky="w", pady=(5, 5))
        
        self.preset_menu = ctk.CTkOptionMenu(
            self.custom_settings_frame,
            values=[p[0] for p in self.presets] + ["Custom Color"],
            command=self.apply_preset,
            height=30
        )
        self.preset_menu.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 10))
        self.preset_menu.set("Classic Dark")

        # Custom hex entries (shown/enabled when Custom is selected)
        self.fg_color_label = ctk.CTkLabel(self.custom_settings_frame, text="FG Hex:", font=ctk.CTkFont(size=12))
        self.fg_color_label.grid(row=2, column=0, sticky="w")
        self.fg_color_entry = ctk.CTkEntry(self.custom_settings_frame, placeholder_text="#1F2937", width=110, height=28)
        self.fg_color_entry.grid(row=2, column=1, sticky="w", pady=2)
        self.fg_color_entry.insert(0, "#1F2937")
        self.fg_color_entry.bind("<KeyRelease>", lambda e: self.trigger_live_update())

        self.bg_color_label = ctk.CTkLabel(self.custom_settings_frame, text="BG Hex:", font=ctk.CTkFont(size=12))
        self.bg_color_label.grid(row=3, column=0, sticky="w")
        self.bg_color_entry = ctk.CTkEntry(self.custom_settings_frame, placeholder_text="#FFFFFF", width=110, height=28)
        self.bg_color_entry.grid(row=3, column=1, sticky="w", pady=2)
        self.bg_color_entry.insert(0, "#FFFFFF")
        self.bg_color_entry.bind("<KeyRelease>", lambda e: self.trigger_live_update())

        # Module Design Drawer (Dynamic styled PIL)
        self.drawer_label = ctk.CTkLabel(self.custom_settings_frame, text="Module Shape:", font=ctk.CTkFont(size=12))
        self.drawer_label.grid(row=4, column=0, sticky="w", pady=(5, 2))
        self.drawer_menu = ctk.CTkOptionMenu(
            self.custom_settings_frame,
            values=["Square", "Rounded", "Dots / Circle", "Gapped Square"],
            command=lambda v: self.trigger_live_update(),
            height=28
        )
        self.drawer_menu.grid(row=4, column=1, sticky="w", pady=(5, 2))
        self.drawer_menu.set("Square")
        if not generator.STYLED_PIL_AVAILABLE:
            self.drawer_menu.configure(state="disabled")
            self.drawer_label.configure(text_color="gray50")

        # Disable Hex Entries by default (since Preset is set to "Classic Dark")
        self.toggle_color_entries(False)

        # Action Buttons
        self.action_frame = ctk.CTkFrame(self.preview_panel, fg_color="transparent")
        self.action_frame.pack(fill="x", padx=25, pady=(15, 20))

        self.btn_generate = ctk.CTkButton(
            self.action_frame, 
            text="Generate QR Code", 
            command=self.generate_qr,
            font=ctk.CTkFont(size=14, weight="bold"),
            height=40,
            fg_color="#7C3AED",
            hover_color="#6D28D9"
        )
        self.btn_generate.pack(fill="x", pady=5)

        self.btn_copy = ctk.CTkButton(
            self.action_frame, 
            text="Copy Image to Clipboard", 
            command=self.copy_to_clipboard,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="gray30",
            hover_color="gray40",
            height=35
        )
        self.btn_copy.pack(fill="x", pady=2)

        self.btn_save = ctk.CTkButton(
            self.action_frame, 
            text="Save Image File...", 
            command=self.save_image_dialog,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="gray30",
            hover_color="gray40",
            height=35
        )
        self.btn_save.pack(fill="x", pady=2)

    def select_type(self, key):
        self.current_type = key
        for k, btn in self.nav_buttons.items():
            if k == key:
                btn.configure(fg_color="#2563EB", text_color="white")
            else:
                btn.configure(fg_color="transparent", text_color=("gray10", "gray90"))
        
        # Hide all forms
        for form in self.forms.values():
            form.grid_forget()
            
        # Display selected form
        self.forms[key].grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        self.form_title.configure(text=f"QR Config: {key} Data")
        self.generate_qr()

    def toggle_theme(self):
        if self.theme_switch.get() == 1:
            ctk.set_appearance_mode("Dark")
        else:
            ctk.set_appearance_mode("Light")

    def toggle_color_entries(self, enable):
        state = "normal" if enable else "disabled"
        self.fg_color_entry.configure(state=state)
        self.bg_color_entry.configure(state=state)
        if not enable:
            self.fg_color_label.configure(text_color="gray50")
            self.bg_color_label.configure(text_color="gray50")
        else:
            self.fg_color_label.configure(text_color=("gray10", "white"))
            self.bg_color_label.configure(text_color=("gray10", "white"))

    def apply_preset(self, choice):
        if choice == "Custom Color":
            self.toggle_color_entries(True)
        else:
            self.toggle_color_entries(False)
            for name, fg, bg in self.presets:
                if name == choice:
                    self.fg_color_entry.configure(state="normal")
                    self.bg_color_entry.configure(state="normal")
                    self.fg_color_entry.delete(0, tk.END)
                    self.fg_color_entry.insert(0, fg)
                    self.bg_color_entry.delete(0, tk.END)
                    self.bg_color_entry.insert(0, bg)
                    self.fg_color_entry.configure(state="disabled")
                    self.bg_color_entry.configure(state="disabled")
                    break
        self.generate_qr()

    def trigger_live_update(self):
        self.generate_qr()

    # ------------------- FORM CREATION -------------------
    def create_forms(self):
        self.forms = {}
        
        # 1. URL Form
        form_url = ctk.CTkFrame(self.form_container, fg_color="transparent")
        ctk.CTkLabel(form_url, text="Website Link / URL:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(5, 5))
        self.url_entry = ctk.CTkEntry(form_url, placeholder_text="https://example.com", height=35)
        self.url_entry.pack(fill="x", pady=(0, 10))
        self.url_entry.insert(0, "https://google.com")
        self.url_entry.bind("<KeyRelease>", lambda e: self.trigger_live_update())
        self.forms["Link"] = form_url

        # 2. Text Form
        form_text = ctk.CTkFrame(self.form_container, fg_color="transparent")
        ctk.CTkLabel(form_text, text="Plain Text Content:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(5, 5))
        self.text_box = ctk.CTkTextbox(form_text, height=150)
        self.text_box.pack(fill="x", pady=(0, 10))
        self.text_box.insert("1.0", "Type your messages or text details here.")
        self.text_box.bind("<KeyRelease>", lambda e: self.trigger_live_update())
        self.forms["Text"] = form_text

        # 3. Wi-Fi Form
        form_wifi = ctk.CTkFrame(self.form_container, fg_color="transparent")
        
        ctk.CTkLabel(form_wifi, text="Network SSID (Name):", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(5, 2))
        self.wifi_ssid = ctk.CTkEntry(form_wifi, placeholder_text="My Home WiFi", height=32)
        self.wifi_ssid.pack(fill="x", pady=(0, 10))
        self.wifi_ssid.bind("<KeyRelease>", lambda e: self.trigger_live_update())

        ctk.CTkLabel(form_wifi, text="Password:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(5, 2))
        self.wifi_pass = ctk.CTkEntry(form_wifi, placeholder_text="••••••••", show="*", height=32)
        self.wifi_pass.pack(fill="x", pady=(0, 10))
        self.wifi_pass.bind("<KeyRelease>", lambda e: self.trigger_live_update())

        # Show/Hide password checkbox
        self.show_pass_var = tk.IntVar(value=0)
        self.show_pass_cb = ctk.CTkCheckBox(form_wifi, text="Show Password", variable=self.show_pass_var, command=self.toggle_wifi_password_visibility, font=ctk.CTkFont(size=12))
        self.show_pass_cb.pack(anchor="w", pady=(0, 10))

        ctk.CTkLabel(form_wifi, text="Security Type:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(5, 2))
        self.wifi_sec = ctk.CTkOptionMenu(form_wifi, values=["WPA/WPA2", "WEP", "None", "WPA3"], command=lambda v: self.trigger_live_update())
        self.wifi_sec.pack(fill="x", pady=(0, 10))
        self.wifi_sec.set("WPA/WPA2")
        
        self.forms["WiFi"] = form_wifi

        # 4. Contact Form (vCard)
        form_contact = ctk.CTkFrame(self.form_container, fg_color="transparent")
        
        ctk.CTkLabel(form_contact, text="First Name:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(5, 1))
        self.contact_fn = ctk.CTkEntry(form_contact, placeholder_text="John", height=30)
        self.contact_fn.pack(fill="x", pady=(0, 8))
        self.contact_fn.bind("<KeyRelease>", lambda e: self.trigger_live_update())

        ctk.CTkLabel(form_contact, text="Last Name:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(5, 1))
        self.contact_ln = ctk.CTkEntry(form_contact, placeholder_text="Doe", height=30)
        self.contact_ln.pack(fill="x", pady=(0, 8))
        self.contact_ln.bind("<KeyRelease>", lambda e: self.trigger_live_update())

        ctk.CTkLabel(form_contact, text="Phone Number:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(5, 1))
        self.contact_phone = ctk.CTkEntry(form_contact, placeholder_text="+1234567890", height=30)
        self.contact_phone.pack(fill="x", pady=(0, 8))
        self.contact_phone.bind("<KeyRelease>", lambda e: self.trigger_live_update())

        ctk.CTkLabel(form_contact, text="Email Address:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(5, 1))
        self.contact_email = ctk.CTkEntry(form_contact, placeholder_text="john.doe@example.com", height=30)
        self.contact_email.pack(fill="x", pady=(0, 8))
        self.contact_email.bind("<KeyRelease>", lambda e: self.trigger_live_update())

        ctk.CTkLabel(form_contact, text="Company / Organization:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(5, 1))
        self.contact_org = ctk.CTkEntry(form_contact, placeholder_text="Acme Corp", height=30)
        self.contact_org.pack(fill="x", pady=(0, 8))
        self.contact_org.bind("<KeyRelease>", lambda e: self.trigger_live_update())

        ctk.CTkLabel(form_contact, text="Job Title:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(5, 1))
        self.contact_title = ctk.CTkEntry(form_contact, placeholder_text="Software Developer", height=30)
        self.contact_title.pack(fill="x", pady=(0, 8))
        self.contact_title.bind("<KeyRelease>", lambda e: self.trigger_live_update())

        ctk.CTkLabel(form_contact, text="Website:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(5, 1))
        self.contact_url = ctk.CTkEntry(form_contact, placeholder_text="https://example.com", height=30)
        self.contact_url.pack(fill="x", pady=(0, 8))
        self.contact_url.bind("<KeyRelease>", lambda e: self.trigger_live_update())

        self.forms["Contact"] = form_contact

        # 5. Email Form
        form_email = ctk.CTkFrame(self.form_container, fg_color="transparent")
        
        ctk.CTkLabel(form_email, text="Recipient Email:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(5, 2))
        self.email_to = ctk.CTkEntry(form_email, placeholder_text="hello@example.com", height=32)
        self.email_to.pack(fill="x", pady=(0, 10))
        self.email_to.bind("<KeyRelease>", lambda e: self.trigger_live_update())

        ctk.CTkLabel(form_email, text="Subject Line:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(5, 2))
        self.email_sub = ctk.CTkEntry(form_email, placeholder_text="Inquiry", height=32)
        self.email_sub.pack(fill="x", pady=(0, 10))
        self.email_sub.bind("<KeyRelease>", lambda e: self.trigger_live_update())

        ctk.CTkLabel(form_email, text="Email Body:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(5, 2))
        self.email_body = ctk.CTkTextbox(form_email, height=120)
        self.email_body.pack(fill="x", pady=(0, 10))
        self.email_body.bind("<KeyRelease>", lambda e: self.trigger_live_update())

        self.forms["Email"] = form_email

        # 6. SMS Form
        form_sms = ctk.CTkFrame(self.form_container, fg_color="transparent")
        
        ctk.CTkLabel(form_sms, text="Recipient Phone Number:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(5, 2))
        self.sms_phone = ctk.CTkEntry(form_sms, placeholder_text="+1234567890", height=32)
        self.sms_phone.pack(fill="x", pady=(0, 10))
        self.sms_phone.bind("<KeyRelease>", lambda e: self.trigger_live_update())

        ctk.CTkLabel(form_sms, text="SMS Text Message:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(5, 2))
        self.sms_body = ctk.CTkTextbox(form_sms, height=120)
        self.sms_body.pack(fill="x", pady=(0, 10))
        self.sms_body.bind("<KeyRelease>", lambda e: self.trigger_live_update())

        self.forms["SMS"] = form_sms

    def toggle_wifi_password_visibility(self):
        if self.show_pass_var.get() == 1:
            self.wifi_pass.configure(show="")
        else:
            self.wifi_pass.configure(show="*")

    # ------------------- DATA RETRIEVER -------------------
    def get_qr_payload(self):
        if self.current_type == "Link":
            url = self.url_entry.get().strip()
            if url and "." in url and not url.startswith(("http://", "https://", "ftp://", "mailto:", "tel:")):
                url = "https://" + url
            return url
        elif self.current_type == "Text":
            return self.text_box.get("1.0", tk.END).strip()
        elif self.current_type == "WiFi":
            return formatters.format_wifi_payload(
                self.wifi_ssid.get(), 
                self.wifi_pass.get(), 
                self.wifi_sec.get()
            )
        elif self.current_type == "Contact":
            return formatters.format_vcard_payload(
                self.contact_fn.get(),
                self.contact_ln.get(),
                self.contact_phone.get(),
                self.contact_email.get(),
                self.contact_org.get(),
                self.contact_title.get(),
                self.contact_url.get()
            )
        elif self.current_type == "Email":
            return formatters.format_email_payload(
                self.email_to.get(),
                self.email_sub.get(),
                self.email_body.get("1.0", tk.END)
            )
        elif self.current_type == "SMS":
            return formatters.format_sms_payload(
                self.sms_phone.get(),
                self.sms_body.get("1.0", tk.END)
            )
        return ""

    # ------------------- GENERATION & RENDER -------------------
    def generate_qr(self):
        payload = self.get_qr_payload()
        
        if not payload:
            self.qr_preview_label.configure(image=None, text="Please enter valid content\nfields to generate QR code.")
            self.status_label.configure(text="Status: Waiting for input...", text_color="orange")
            self.qr_image = None
            return

        try:
            fg_hex = self.fg_color_entry.get().strip()
            bg_hex = self.bg_color_entry.get().strip()
            shape = self.drawer_menu.get()

            # Call helper to generate PIL image
            self.qr_image = generator.generate_qr_code(payload, fg_hex, bg_hex, shape)

            if self.qr_image:
                # Resize and render inside window
                preview_img = self.qr_image.resize((240, 240), Image.Resampling.LANCZOS)
                ctk_img = ctk.CTkImage(light_image=preview_img, dark_image=preview_img, size=(240, 240))
                
                self.qr_preview_label.configure(image=ctk_img, text="")
                self.qr_preview_label.image = ctk_img  # Reference to avoid garbage collection
                
                char_count = len(payload)
                self.status_label.configure(text=f"Status: Success ({char_count} chars)", text_color="#10B981")
            else:
                raise Exception("Generation returned empty image")
            
        except Exception as e:
            self.qr_preview_label.configure(image=None, text="Error rendering QR Code.")
            self.status_label.configure(text="Status: Render Error", text_color="red")
            print(f"Error: {e}")

    # ------------------- EXPORTS & CLIPBOARD -------------------
    def save_image_dialog(self):
        if not self.qr_image:
            messagebox.showwarning("Warning", "No QR Code generated yet.")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG Image", "*.png"), ("JPEG Image", "*.jpg"), ("All Files", "*.*")],
            title="Save QR Code"
        )
        if file_path:
            try:
                self.qr_image.save(file_path)
                messagebox.showinfo("Success", f"QR Code saved successfully to:\n{file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Could not save image:\n{e}")

    def copy_to_clipboard(self):
        if not self.qr_image:
            messagebox.showwarning("Warning", "No QR Code generated yet.")
            return

        temp_path = os.path.join(os.environ.get("TEMP", "."), self.temp_filename)
        try:
            self.qr_image.save(temp_path)
            
            if os.name == 'nt':
                abs_path = os.path.abspath(temp_path)
                script = f"Add-Type -AssemblyName System.Windows.Forms; [System.Windows.Forms.Clipboard]::SetImage([System.Drawing.Image]::FromFile('{abs_path}'))"
                
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                
                result = subprocess.run(
                    ["powershell", "-Command", script],
                    capture_output=True,
                    startupinfo=startupinfo,
                    shell=True
                )
                
                if result.returncode == 0:
                    messagebox.showinfo("Success", "QR Code image copied to your clipboard!")
                    pyperclip.copy(self.get_qr_payload())
                else:
                    raise Exception(result.stderr.decode("utf-8", errors="ignore"))
            else:
                pyperclip.copy(self.get_qr_payload())
                messagebox.showinfo("Copied Text", "QR Code text payload copied to clipboard.")
                
        except Exception as e:
            pyperclip.copy(self.get_qr_payload())
            messagebox.showinfo("Copied Text", f"Image copy failed, but QR payload text has been copied to clipboard.\nError details: {e}")
            
        finally:
            if os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except:
                    pass
