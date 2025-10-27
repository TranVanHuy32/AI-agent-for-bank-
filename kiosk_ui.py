import customtkinter as ctk
import requests
import threading
from PIL import Image
import os
import speech_recognition as sr
import pyttsx3

# --- Cấu hình ---
API_URL = "http://localhost:8000/api/v1/chat/query"
APP_TITLE = "Trợ lý Ảo Ngân hàng"
WINDOW_SIZE = "800x600"
IDLE_TIMEOUT = 300000  # 5 phút (300,000 mili giây)

# --- Màu sắc và Font chữ ---
BG_COLOR_WELCOME = "white"
BG_COLOR_CHAT = "#242424"
INPUT_BG_COLOR = "#343638"
USER_BUBBLE_COLOR = "#2b59b5"
AI_BUBBLE_COLOR = "#3e4042"
TEXT_COLOR_DARK = "white"
TEXT_COLOR_LIGHT = "black"
FONT_FAMILY = "Roboto"

class ChatApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry(WINDOW_SIZE)
        
        # --- Các biến trạng thái ---
        self.idle_timer = None
        self.chat_history = []
        self.ai_bubble_label = None
        
        # --- Khởi tạo TTS ---
        self.tts_engine = None
        try:
            self.tts_engine = pyttsx3.init()
        except Exception as e:
            print(f"Lỗi khi khởi tạo TTS: {e}")

        # --- Tạo các khung cho từng màn hình ---
        self.welcome_frame = None
        self.chat_container_frame = None
        
        # Bắt đầu với màn hình chờ
        self.show_welcome_screen()

    def show_welcome_screen(self):
        """Hiển thị màn hình chờ và dọn dẹp màn hình chat nếu có."""
        if self.chat_container_frame:
            self.chat_container_frame.destroy()
            self.chat_container_frame = None
        
        # Hủy bộ đếm thời gian cũ nếu có
        if self.idle_timer:
            self.after_cancel(self.idle_timer)
            self.idle_timer = None
            
        self.configure(fg_color=BG_COLOR_WELCOME)
        self.welcome_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.welcome_frame.pack(expand=True, fill="both")

        # Sử dụng grid để căn giữa nội dung trong welcome_frame
        self.welcome_frame.grid_rowconfigure(0, weight=1)
        self.welcome_frame.grid_columnconfigure(0, weight=1)
        
        content_frame = ctk.CTkFrame(self.welcome_frame, fg_color="transparent")
        content_frame.grid(row=0, column=0)

        # Load logo (bạn cần có file bank_logo.png)
        try:
            logo_image = ctk.CTkImage(Image.open("bank_logo.png"), size=(200, 50))
            logo_label = ctk.CTkLabel(content_frame, image=logo_image, text="")
            logo_label.pack(pady=(0, 20))
        except FileNotFoundError:
            logo_label = ctk.CTkLabel(content_frame, text="BankKioskAI", font=(FONT_FAMILY, 32, "bold"), text_color="#007AFF")
            logo_label.pack(pady=(0, 20))

        title_label = ctk.CTkLabel(content_frame, text="Xin chào quý khách, tôi có thể hỗ trợ gì hôm nay?", font=(FONT_FAMILY, 24), text_color=TEXT_COLOR_LIGHT)
        title_label.pack(pady=10)

        start_button = ctk.CTkButton(content_frame, text="Bắt đầu tư vấn", command=self.show_chat_screen, font=(FONT_FAMILY, 16, "bold"), height=40, corner_radius=20)
        start_button.pack(pady=20)

    def show_chat_screen(self):
        """Hiển thị màn hình chat và dọn dẹp màn hình chờ."""
        if self.welcome_frame:
            self.welcome_frame.destroy()
            self.welcome_frame = None
            
        self.configure(fg_color=BG_COLOR_CHAT)
        self.chat_container_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.chat_container_frame.pack(expand=True, fill="both", padx=10, pady=10)
        
        self.chat_container_frame.grid_rowconfigure(0, weight=1)
        self.chat_container_frame.grid_columnconfigure(0, weight=1)

        # --- Tạo các thành phần giao diện chat ---
        self.chat_frame = ctk.CTkScrollableFrame(self.chat_container_frame, fg_color="transparent")
        self.chat_frame.grid(row=0, column=0, sticky="nsew")
        
        input_frame = ctk.CTkFrame(self.chat_container_frame, fg_color="transparent")
        input_frame.grid(row=1, column=0, sticky="ew", pady=(10, 0))
        input_frame.grid_columnconfigure(0, weight=1)

        self.send_icon = self.load_icon("send_icon.png")
        self.mic_icon = self.load_icon("mic_icon.png")

        self.user_input_entry = ctk.CTkEntry(
            input_frame, placeholder_text="Nhập câu hỏi của bạn...",
            font=(FONT_FAMILY, 16), height=40, corner_radius=20,
            fg_color=INPUT_BG_COLOR, border_width=0, text_color=TEXT_COLOR_DARK
        )
        self.user_input_entry.grid(row=0, column=0, sticky="ew")
        self.user_input_entry.bind("<Return>", self.on_send_pressed)
        self.user_input_entry.bind("<Key>", self.reset_idle_timer)

        self.mic_button = ctk.CTkButton(
            input_frame, image=self.mic_icon, text="",
            width=40, height=40, corner_radius=20,
            fg_color="transparent", hover_color="#4a4d50",
            command=self.on_mic_pressed
        )
        self.mic_button.grid(row=0, column=1, padx=(10, 5))

        self.send_button = ctk.CTkButton(
            input_frame, image=self.send_icon, text="",
            width=40, height=40, corner_radius=20,
            fg_color=USER_BUBBLE_COLOR, hover_color="#1e418a",
            command=self.on_send_pressed
        )
        self.send_button.grid(row=0, column=2, padx=(0, 0))

        # --- Khởi tạo lại cuộc trò chuyện ---
        self.chat_history = []
        self.add_chat_bubble("ai", "Xin chào! Tôi có thể giúp gì cho bạn hôm nay?")
        self.reset_idle_timer()

    def reset_idle_timer(self, event=None):
        """Reset lại bộ đếm thời gian chờ."""
        if self.idle_timer:
            self.after_cancel(self.idle_timer)
        self.idle_timer = self.after(IDLE_TIMEOUT, self.show_welcome_screen)

    def speak(self, text):
        if not self.tts_engine or not text: return
        def run_tts():
            try:
                self.tts_engine.stop()
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
            except Exception as e:
                print(f"Lỗi khi đang phát giọng nói: {e}")
        threading.Thread(target=run_tts, daemon=True).start()

    def load_icon(self, filename, size=(20, 20)):
        if os.path.exists(filename):
            try:
                return ctk.CTkImage(Image.open(filename), size=size)
            except Exception as e:
                print(f"Lỗi khi tải ảnh '{filename}': {e}")
        print(f"Cảnh báo: Không tìm thấy file icon '{filename}'.")
        return None

    def add_chat_bubble(self, role, text):
        if role == "user":
            bubble_color = USER_BUBBLE_COLOR
            justify = "right"; anchor = "e"; padx = (50, 0)
        else:
            bubble_color = AI_BUBBLE_COLOR
            justify = "left"; anchor = "w"; padx = (0, 50)
            
        bubble_frame = ctk.CTkFrame(self.chat_frame, fg_color=bubble_color, corner_radius=15)
        bubble_frame.pack(anchor=anchor, padx=padx, pady=4, fill="x", expand=True)
        
        message_label = ctk.CTkLabel(
            bubble_frame, text=text, font=(FONT_FAMILY, 16),
            wraplength=500, justify=justify, text_color=TEXT_COLOR_DARK
        )
        message_label.pack(padx=15, pady=10)
        return message_label
    
    def on_mic_pressed(self):
        self.reset_idle_timer()
        self.user_input_entry.delete(0, "end")
        self.user_input_entry.insert(0, "Đang lắng nghe, mời bạn nói...")
        self.mic_button.configure(state="disabled")
        self.send_button.configure(state="disabled")
        threading.Thread(target=self.recognize_and_send, daemon=True).start()

    def recognize_and_send(self):
        recognizer = sr.Recognizer()
        with sr.Microphone() as source:
            try:
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)
                text = recognizer.recognize_google(audio, language="vi-VN")
                self.after(0, self.process_recognized_text, text)
            except Exception as e:
                print(f"Lỗi nhận dạng giọng nói: {e}")
                self.after(0, self.update_input_placeholder, "Lỗi: Không thể nhận dạng giọng nói.")
            finally:
                self.after(0, self.reset_input_state)

    def process_recognized_text(self, text):
        self.user_input_entry.delete(0, "end")
        self.user_input_entry.insert(0, text)
        self.on_send_pressed()

    def update_input_placeholder(self, text):
        self.user_input_entry.delete(0, "end")
        self.user_input_entry.insert(0, text)

    def reset_input_state(self):
        self.mic_button.configure(state="normal")
        self.send_button.configure(state="normal")
        current_text = self.user_input_entry.get()
        if any(keyword in current_text for keyword in ["Đang lắng nghe", "Lỗi", "Không"]):
            self.user_input_entry.delete(0, "end")
            
    def on_send_pressed(self, event=None):
        self.reset_idle_timer()
        user_text = self.user_input_entry.get()
        if not user_text.strip(): return
        self.add_chat_bubble("user", user_text)
        self.chat_history.append({"role": "user", "content": user_text})
        self.user_input_entry.delete(0, "end")
        self.send_button.configure(state="disabled")
        self.mic_button.configure(state="disabled")
        threading.Thread(target=self.get_ai_response, args=(user_text,)).start()

    def update_ai_bubble_text(self, chunk):
        if self.ai_bubble_label:
            current_text = self.ai_bubble_label.cget("text")
            self.ai_bubble_label.configure(text=current_text + chunk)

    def get_ai_response(self, question):
        self.ai_bubble_label = self.add_chat_bubble("ai", "")
        full_ai_response = ""
        try:
            response = requests.post(
                API_URL,
                json={"question": question, "history": self.chat_history[:-1]},
                stream=True
            )
            response.raise_for_status()
            for chunk in response.iter_content(chunk_size=None, decode_unicode=True):
                if chunk:
                    self.after(0, self.update_ai_bubble_text, chunk)
                    full_ai_response += chunk
        except requests.exceptions.RequestException as e:
            error_message = f"[Lỗi kết nối: {e}]"
            self.after(0, self.update_ai_bubble_text, error_message)
            full_ai_response = error_message
        
        self.chat_history.append({"role": "ai", "content": full_ai_response.strip()})
        self.ai_bubble_label = None
        self.speak(full_ai_response.strip())
        self.after(0, self.reset_input_state)

if __name__ == "__main__":
    app = ChatApp()
    app.mainloop()

