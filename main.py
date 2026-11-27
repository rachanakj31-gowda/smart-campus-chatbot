import tkinter as tk
from tkinter import ttk, messagebox
import pygame
import time
from PIL import Image, ImageTk
import os
import speech_recognition as sr
import sounddevice as sd
import wave
import numpy as np
from gtts import gTTS
from mutagen.mp3 import MP3
import threading
from difflib import SequenceMatcher

class QRCodeApp():
    def __init__(self, root):
        self.root = root
        self.root.title("Department QR Code Finder & Question Answering")
        self.root.geometry("900x700")
        self.root.configure(bg='#f0f0f0')
        self.root.minsize(700, 600)  # Minimum window size for responsiveness
        
        # Initialize pygame for sound
        pygame.mixer.init()
        
        # Department to QR code mapping
        self.departments = {
            "electronics": "ecdepartment.jpg"
        }
        
        # Question to answer mapping
        self.qa_pairs = {
            "welcome to rajiv gandhi institute of technology": "Welcome to Rajiv Gandhi Institute of Technology! How can I help you?",
            "what are all the different facilities available in campus": "We have excellent facilities including Libraries, Instrumental lab facilities, Transport facilities, Affordable fees structure, and Hostel facilities.",
            "what facilities are available": "Our campus offers Libraries, Instrumental labs, Transport, Affordable fees, and Hostel facilities.",
            "what facilities do you have": "We provide Library facilities, Instrumental labs, Transport services, Affordable fee structure, and Hostel accommodations.",
            "how do i get around campus": "You can get around campus using our transport facilities or by walking. The campus is designed for easy navigation.",
            "what are the courses offered by college": "We offer Biomedical Engineering, Computer Science and Engineering, Electronics and Communication Engineering, Information Science and Engineering, AI and Machine Learning, Mechanical Engineering, Electrical and Electronics Engineering, Post Graduation programs including M.Tech and MBA, and Research programmes including PhD.",
            "what courses are available": "Available courses: Biomedical Engineering, Computer Science, Electronics, Information Science, AI and ML, Mechanical, Electrical Engineering, M.Tech, MBA, and PhD programs.",
            "what programs do you offer": "We offer undergraduate programs in various engineering disciplines, post graduation programs like M.Tech and MBA, and research programs including PhD.",
            "what are college and office hours and contact information": "College opens at 8:30 AM and closes by 4:30 PM. Contact: Mobile - 987654321, Telephone - 987654321.",
            "what are your timings": "Our college timings are from 8:30 AM to 4:30 PM.",
            "when is the college timings": "The college is open from 8:30 AM to 4:30 PM.",
            "how can i contact the college": "You can contact us at Mobile: 987654321 or Telephone: 987654321.",
            "what is your contact number": "Our contact number is 987654321.",
            "tell me about rajiv gandhi institute of technology": "Rajiv Gandhi Institute of Technology offers excellent engineering education with state-of-the-art facilities, experienced faculty, and comprehensive campus amenities.",
            "about the college": "Rajiv Gandhi Institute of Technology is a premier institution offering quality education in various engineering and management streams with excellent infrastructure.",
            "what about hostel facilities": "We provide separate hostel facilities for boys and girls with all necessary amenities and security.",
            "is transport available": "Yes, we have transport facilities for students and staff.",
            "what about library facilities": "Our library is well-stocked with books, journals, and digital resources to support academic learning.",
            "tell me about lab facilities": "We have advanced instrumental lab facilities for practical learning across all engineering departments.",
            "is the fee structure affordable": "Yes, we offer an affordable fee structure with various payment options and scholarships.",
            "what engineering branches are available": "We offer Biomedical, Computer Science, Electronics, Information Science, AI and ML, Mechanical, and Electrical Engineering.",
            "do you offer post graduation courses": "Yes, we offer M.Tech and MBA programs for post graduation.",
            "are research programs available": "Yes, we offer PhD programs for research scholars.",
            "what is ai and machine learning course": "AI and Machine Learning is a cutting-edge program focusing on artificial intelligence, data science, and machine learning technologies.",
            "tell me about computer science department": "The Computer Science department offers comprehensive education in software development, algorithms, and computer systems.",
            "information about mechanical engineering": "Mechanical Engineering department focuses on design, manufacturing, and thermal sciences with modern lab facilities.",
            "about electronics department": "Electronics and Communication Engineering department covers electronics, telecommunications, and embedded systems.",
            "what is information science engineering": "Information Science Engineering focuses on information systems, database management, and software engineering.",
            "about electrical engineering": "Electrical and Electronics Engineering covers power systems, electronics, and electrical machines.",
            "what is biomedical engineering": "Biomedical Engineering combines engineering principles with medical sciences for healthcare applications.",
        }
        
        # Path to QR code images folder
        self.qr_folder = "qr_codes"  # Change this to your folder path
        
        # Mode tracking (QR code or Q&A)
        self.current_mode = "qr"  # Default mode
        
        # Create main frame
        self.main_frame = ttk.Frame(root, padding=20)
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create header
        self.create_header()
        
        # Create mode selector
        self.create_mode_selector()
        
        # Create mic button
        self.create_mic_button()
        
        # Create status label
        self.status_label = ttk.Label(
            self.main_frame,
            text="Ready to listen",
            font=('Helvetica', 12),
            foreground='#7f8c8d'
        )
        self.status_label.pack(pady=10)
        
        # Create result area
        self.create_result_area()
        
        # Create department list
        self.create_department_list()
        
        # Load default QR code
        self.default_qr = self.generate_default_qr()
        self.current_qr_image = None
        
        # Bind window resize event
        self.root.bind('<Configure>', self.on_resize)
        
    def create_header(self):
        header_frame = ttk.Frame(self.main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 20))
        
        title = ttk.Label(
            header_frame, 
            text="Rajiv Gandhi Institute of Technology Assistant", 
            font=('Helvetica', 20, 'bold'),
            foreground='#2c3e50'
        )
        title.pack()
        
        self.instructions_label = ttk.Label(
            header_frame,
            text="Click the microphone and say a department name to display its QR code",
            font=('Helvetica', 12),
            foreground='#7f8c8d',
            wraplength=600
        )
        self.instructions_label.pack(pady=(10, 0))
        
    def create_mode_selector(self):
        mode_frame = ttk.Frame(self.main_frame)
        mode_frame.pack(pady=10)
        
        ttk.Label(
            mode_frame,
            text="Mode:",
            font=('Helvetica', 10, 'bold'),
            foreground='#34495e'
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        self.mode_var = tk.StringVar(value="qr")
        
        qr_radio = ttk.Radiobutton(
            mode_frame,
            text="QR Code Finder",
            variable=self.mode_var,
            value="qr",
            command=self.on_mode_change
        )
        qr_radio.pack(side=tk.LEFT, padx=5)
        
        qa_radio = ttk.Radiobutton(
            mode_frame,
            text="Question Answering",
            variable=self.mode_var,
            value="qa",
            command=self.on_mode_change
        )
        qa_radio.pack(side=tk.LEFT, padx=5)
        
    def on_mode_change(self):
        self.current_mode = self.mode_var.get()
        if self.current_mode == "qr":
            self.instructions_label.config(text="Click the microphone and say a department name to display its QR code")
            self.department_list_frame.pack(fill=tk.X, pady=(0, 10))
            self.qr_label.pack(fill=tk.BOTH, expand=True)
            self.answer_text.pack_forget()
        else:
            self.instructions_label.config(text="Click the microphone and ask a question about the college")
            self.department_list_frame.pack_forget()
            self.qr_label.pack_forget()
            self.answer_text.pack(fill=tk.BOTH, expand=True)
            
        # Clear previous results
        self.department_label.config(text="No department selected")
        self.qr_label.config(image=self.default_qr, text="")
        self.answer_text.config(state=tk.NORMAL)
        self.answer_text.delete(1.0, tk.END)
        self.answer_text.insert(tk.END, "Ask a question to see the answer here")
        self.answer_text.config(state=tk.DISABLED)
        self.status_label.config(text="Ready to listen")
        
    def create_mic_button(self):
        button_frame = ttk.Frame(self.main_frame)
        button_frame.pack(pady=20)
        
        # Create a round mic button
        self.mic_button = tk.Button(
            button_frame,
            text="🎤",
            command=self.on_mic_click,
            font=('Helvetica', 24),
            bg='#e74c3c',
            fg='white',
            activebackground='#c0392b',
            activeforeground='white',
            relief=tk.FLAT,
            bd=0,
            padx=20,
            pady=10,
            cursor="hand2",
            width=5,
            height=2
        )
        self.mic_button.pack()
        
    def create_result_area(self):
        result_frame = ttk.LabelFrame(self.main_frame, text="Result", padding=15)
        result_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        # Container for QR code and text
        self.qr_container = ttk.Frame(result_frame)
        self.qr_container.pack(fill=tk.BOTH, expand=True)
        
        self.qr_label = ttk.Label(
            self.qr_container, 
            text="QR code will appear here",
            image=None,
            compound=tk.TOP,
            font=('Helvetica', 10),
            foreground='#7f8c8d',
            anchor=tk.CENTER
        )
        self.qr_label.pack(fill=tk.BOTH, expand=True)
        
        self.department_label = ttk.Label(
            self.qr_container,
            text="No department selected",
            font=('Helvetica', 14, 'bold'),
            foreground='#2c3e50'
        )
        self.department_label.pack(pady=(10, 0))
        
        # Text widget for Q&A answers
        self.answer_text = tk.Text(
            result_frame,
            wrap=tk.WORD,
            font=('Helvetica', 12),
            foreground='#2c3e50',
            bg='#f8f9fa',
            relief=tk.FLAT,
            padx=10,
            pady=10,
            height=8
        )
        self.answer_text.insert(tk.END, "Ask a question to see the answer here")
        self.answer_text.config(state=tk.DISABLED)
        
    def create_department_list(self):
        self.department_list_frame = ttk.Frame(self.main_frame)
        self.department_list_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(
            self.department_list_frame,
            text="Available Departments:",
            font=('Helvetica', 10, 'bold'),
            foreground='#34495e'
        ).pack(anchor=tk.W)
        
        # Create a scrollable frame for departments
        canvas = tk.Canvas(self.department_list_frame, height=40, bg='#f0f0f0', highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.department_list_frame, orient=tk.HORIZONTAL, command=canvas.xview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(xscrollcommand=scrollbar.set)
        
        for dept in self.departments.keys():
            btn = ttk.Button(
                scrollable_frame,
                text=dept,
                command=lambda d=dept: self.show_qr_code(d),
                width=len(dept) + 2
            )
            btn.pack(side=tk.LEFT, padx=2, pady=2)
        
        canvas.pack(side=tk.TOP, fill=tk.X, expand=True)
        scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        
    def generate_default_qr(self):
        # Create a default placeholder image
        from PIL import Image, ImageDraw, ImageFont
        
        size = 250
        img = Image.new('RGB', (size, size), color='white')
        d = ImageDraw.Draw(img)
        
        # Draw a simple pattern
        d.rectangle([10, 10, size-10, size-10], outline='black', width=2)
        d.rectangle([50, 50, 200, 200], fill='black')
        d.rectangle([70, 70, 180, 180], fill='white')
        
        # Add text
        try:
            font = ImageFont.truetype("arial.ttf", 16)
        except:
            font = ImageFont.load_default()
            
        d.text((size/2, size-15), "Select a department", fill="black", font=font, anchor="mt")
        
        return ImageTk.PhotoImage(img)
    
    def load_qr_image(self, department_name):
        """Load QR code image from file based on department name"""
        try:
            # Get the filename from the departments dictionary
            filename = self.departments.get(department_name)
            if not filename:
                return None
                
            # Construct the full path
            filepath = os.path.join(self.qr_folder, filename)
            
            # Check if file exists
            if not os.path.exists(filepath):
                messagebox.showerror("File Not Found", f"QR code image not found: {filepath}")
                return None
                
            # Load and resize the image
            img = Image.open(filepath)
            img = img.resize((250, 250), Image.Resampling.LANCZOS)
            return ImageTk.PhotoImage(img)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load QR code image: {str(e)}")
            return None
    
    def record_audio(self):
        duration = 5
        fs = 44100
        channels = 2
        filename = "input_audio.wav"
        
        self.status_label.config(text="Recording...")
        self.root.update()
        
        print("Recording...")
        audio_data = sd.rec(int(duration * fs), samplerate=fs, channels=channels, dtype=np.int16)
        sd.wait()
        print("Recording complete.")
        
        # Save the recorded audio to a WAV file
        with wave.open(filename, 'wb') as wf:
            wf.setnchannels(channels)
            wf.setsampwidth(2)
            wf.setframerate(fs)
            wf.writeframes(audio_data.tobytes())
            
        return filename
    
    def recognize_speech(self, filename):
        self.status_label.config(text="Processing speech...")
        self.root.update()
        
        # Perform speech recognition
        recognizer = sr.Recognizer()
        with sr.AudioFile(filename) as source:
            recognizer.adjust_for_ambient_noise(source)
            audio_data = recognizer.record(source)
            try:
                text = recognizer.recognize_google(audio_data, language='en')
                print("Recognized text:", text)
                return text
            except sr.UnknownValueError:
                return "Speech Recognition could not understand audio"
            except sr.RequestError as e:
                return f"Could not request results from Google Speech Recognition service; {e}"
    
    def text_to_speech(self, text):
        try:
            myobj = gTTS(text=text, lang='en-us', tld='com', slow=False)
            myobj.save("voice.mp3")
            
            song = MP3("voice.mp3")
            pygame.mixer.init()
            pygame.mixer.music.load('voice.mp3')
            pygame.mixer.music.play()
            # Wait for the speech to finish
            time.sleep(song.info.length)
            pygame.mixer.quit()
        except Exception as e:
            print(f"Error in text-to-speech: {e}")
        
    def on_mic_click(self):
        # Disable button during processing
        self.mic_button.config(state=tk.DISABLED, bg='#95a5a6')
        self.root.update()
        
        # Run audio processing in a separate thread to avoid freezing the UI
        threading.Thread(target=self.process_audio, daemon=True).start()
        
    def process_audio(self):
        # Record audio
        audio_file = self.record_audio()
        
        # Recognize speech
        recognized_text = self.recognize_speech(audio_file)
        
        # Update UI in the main thread
        self.root.after(0, self.update_ui_after_recognition, recognized_text)
        
    def update_ui_after_recognition(self, recognized_text):
        if self.current_mode == "qr":
            self.handle_qr_mode(recognized_text)
        else:
            self.handle_qa_mode(recognized_text)
        
        # Re-enable the button
        self.mic_button.config(state=tk.NORMAL, bg='#e74c3c')
        
    def handle_qr_mode(self, recognized_text):
        # Check if the recognized text matches any department
        matched_department = None
        for dept in self.departments.keys():
            if dept.lower() in recognized_text.lower():
                matched_department = dept
                break
                
        if matched_department:
            self.show_qr_code(matched_department)
            self.status_label.config(text=f"Recognized: {matched_department}")
            # Speak the result
            threading.Thread(target=self.text_to_speech, args=(f"Showing QR code for {matched_department}",), daemon=True).start()
        else:
            self.status_label.config(text=f"Could not find department: {recognized_text}")
            self.department_label.config(text="Department not found")
            self.qr_label.config(image=self.default_qr, text="")
            # Speak the error
            threading.Thread(target=self.text_to_speech, args=("Sorry, I could not recognize that department.",), daemon=True).start()

    def handle_qa_mode(self, recognized_text):
        recognized_lower = recognized_text.lower()
        
        # Convert recognized text into keywords
        recognized_words = set(recognized_lower.split())
        
        best_match = None
        highest_score = 0

        for question, answer in self.qa_pairs.items():
            question_words = set(question.split())
            # Calculate overlap between question and recognized text
            common_words = recognized_words.intersection(question_words)
            # Calculate keyword match ratio
            score = len(common_words) / len(question_words) if question_words else 0
            
            # Add a fallback similarity ratio using SequenceMatcher (for partial matches)
            seq_score = SequenceMatcher(None, question, recognized_lower).ratio()
            
            # Weighted combination (keywords + sequence similarity)
            final_score = (score * 0.7) + (seq_score * 0.3)
            
            if final_score > highest_score:
                highest_score = final_score
                best_match = (question, answer)
        
        # Define a threshold (you can tune between 0.3–0.5)
        if best_match and highest_score > 0.35:
            question, answer = best_match
            self.show_answer(recognized_text, answer)
            self.status_label.config(text=f"Answered (match: {round(highest_score, 2)}): {question}")
            threading.Thread(target=self.text_to_speech, args=(answer,), daemon=True).start()
        else:
            self.status_label.config(text=f"Could not find a strong match for: {recognized_text}")
            self.answer_text.config(state=tk.NORMAL)
            self.answer_text.delete(1.0, tk.END)
            self.answer_text.insert(tk.END, f"Sorry, I couldn't find an answer for: {recognized_text}\n\nTry asking about:\n- College facilities\n- Courses offered\n- Contact info\n- Timings")
            self.answer_text.config(state=tk.DISABLED)
            threading.Thread(target=self.text_to_speech, args=("Sorry, I couldn't find an answer for that question.",), daemon=True).start()
    
    def show_qr_code(self, department_name):
        self.department_label.config(text=department_name)
        
        # Load the QR code image from file
        qr_image = self.load_qr_image(department_name)
        
        if qr_image:
            # Keep a reference to prevent garbage collection
            self.current_qr_image = qr_image
            self.qr_label.config(image=qr_image, text="")
        else:
            # Use default image if loading failed
            self.qr_label.config(image=self.default_qr, text="")
            self.status_label.config(text=f"Failed to load QR code for {department_name}")
    
    def show_answer(self, question, answer):
        self.answer_text.config(state=tk.NORMAL)
        self.answer_text.delete(1.0, tk.END)
        self.answer_text.insert(tk.END, f"Question: {question}\n\n")
        self.answer_text.insert(tk.END, f"Answer: {answer}")
        self.answer_text.config(state=tk.DISABLED)
        
    def on_resize(self, event):
        # Make the interface responsive
        if event.widget == self.root:
            # Adjust font sizes based on window width
            width = event.width
            if width < 600:
                # Small window
                font_size = 10
                title_size = 16
            elif width < 900:
                # Medium window
                font_size = 12
                title_size = 18
            else:
                # Large window
                font_size = 14
                title_size = 20
                
            # Update fonts
            try:
                self.department_label.config(font=('Helvetica', font_size, 'bold'))
                self.status_label.config(font=('Helvetica', font_size-2))
                self.answer_text.config(font=('Helvetica', font_size-1))
            except:
                pass

if __name__ == "__main__":
    root = tk.Tk()
    app = QRCodeApp(root)
    root.mainloop()
