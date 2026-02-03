import customtkinter as ctk
from tkinter import messagebox
import sounddevice as sd
import soundfile as sf
import threading
import queue
import requests
from googletrans import Translator
import numpy as np
import csv
import disease_solution_tts

try:
    from thefuzz import fuzz
    FUZZ_AVAILABLE = True
except ImportError:
    FUZZ_AVAILABLE = False
from difflib import SequenceMatcher

# 🧠 CONFIG
API_KEY_ASSEMBLYAI = "YOUR_API_KEY_HERE"
ASSEMBLYAI_TRANSCRIPT_ENDPOINT = "https://api.assemblyai.com/v2/transcript"
SAMPLERATE = 16000
CHANNELS = 1
FILENAME = "recording.wav"
csv_path = r"C:\Users\User\Desktop\tAgriVoice\disease_mapping.csv"

# 🧾 CSV Loader
def load_csv(filepath):
    disease_map = []
    with open(filepath, encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            desc = row.get('Description')
            disease = row.get('Disease')
            if not desc or not disease:
                continue
            disease_map.append({
                'description': desc.strip().lower(),
                'disease': disease.strip()
            })
    return disease_map


# 🧩 Disease Matching Logic
def find_disease_thefuzz(description, disease_map, threshold=65):
    description = description.lower().strip()
    best_score = 0
    best_match = None
    for entry in disease_map:
        score = fuzz.token_set_ratio(description, entry['description'])
        if score > best_score:
            best_score = score
            best_match = entry
    if best_match and best_score >= threshold:
        return best_match['disease'], best_match['description'], best_score
    return "Disease not found in database.", None, best_score


def find_disease_difflib(description, disease_map, threshold=0.65):
    description = description.lower().strip()
    best_score = 0
    best_match = None
    for entry in disease_map:
        score = SequenceMatcher(None, description, entry['description']).ratio()
        if score > best_score:
            best_score = score
            best_match = entry
    if best_match and best_score >= threshold:
        return best_match['disease'], best_match['description'], round(best_score * 100, 1)
    return "Disease not found in database.", None, best_score


def find_disease(description, disease_map):
    if FUZZ_AVAILABLE:
        return find_disease_thefuzz(description, disease_map)
    else:
        return find_disease_difflib(description, disease_map)


# 🎤 Audio Queue
q = queue.Queue()
def callback(indata, frames, time, status):
    q.put(indata.copy())


# 🌿 Modern Green UI
class VoiceDiseaseApp:
    def __init__(self, master):
        self.master = master
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("green")

        master.title("🌾 AgriVoice - Crop Disease Diagnosis")
        master.geometry("700x500")

        self.is_recording = False
        self.audio_frames = []
        self.disease_map = load_csv(csv_path)

        # 🌳 Background (you can later replace with an image if desired)
        master.configure(bg="#e8f5e9")  # light green background

        # 🌱 Title Label
        self.title_label = ctk.CTkLabel(
            master,
            text="🌿 AgriVoice - Smart Crop Disease Diagnosis",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color="#1b5e20"
        )
        self.title_label.pack(pady=15)

        # 🪴 Subtitle
        self.label = ctk.CTkLabel(
            master,
            text="🎙️ Speak in Kannada to describe your crop issue",
            font=ctk.CTkFont(size=15),
            text_color="#33691e"
        )
        self.label.pack(pady=5)

        # 🎛 Button Frame
        self.button_frame = ctk.CTkFrame(master, fg_color="#c8e6c9", corner_radius=15)
        self.button_frame.pack(pady=15)

        self.start_button = ctk.CTkButton(
            self.button_frame,
            text="🎤 Start Recording",
            fg_color="#2e7d32",
            hover_color="#1b5e20",
            width=160,
            height=40,
            command=self.start_recording
        )
        self.start_button.grid(row=0, column=0, padx=10, pady=10)

        self.stop_button = ctk.CTkButton(
            self.button_frame,
            text="⏹ Stop Recording",
            fg_color="#c62828",
            hover_color="#b71c1c",
            width=160,
            height=40,
            state="disabled",
            command=self.stop_recording
        )
        self.stop_button.grid(row=0, column=1, padx=10, pady=10)

        self.stop_output_button = ctk.CTkButton(
            self.button_frame,
            text="🛑 Stop Output",
            fg_color="#ff7043",
            hover_color="#e64a19",
            width=160,
            height=40,
            command=self.stop_output
        )
        self.stop_output_button.grid(row=0, column=2, padx=10, pady=10)

        # 🪴 Output Textbox
        self.result_box = ctk.CTkTextbox(
            master,
            width=600,
            height=250,
            corner_radius=12,
            font=("Consolas", 12),
            fg_color="#f1f8e9",
            text_color="#1b5e20"
        )
        self.result_box.pack(pady=10)
        self.result_box.insert("end", "🍃 Results will appear here...\n")
        self.result_box.configure(state="disabled")

    # 🎧 Recording Logic
    def start_recording(self):
        if self.is_recording:
            return
        self.is_recording = True
        self.audio_frames.clear()
        self.label.configure(text="🎧 Recording... Press Stop when done.", text_color="#2e7d32")
        self.start_button.configure(state="disabled")
        self.stop_button.configure(state="normal")
        self.stream = sd.InputStream(samplerate=SAMPLERATE, channels=CHANNELS, callback=callback)
        self.stream.start()
        self.master.after(100, self.record_audio)

    def record_audio(self):
        if not self.is_recording:
            return
        while not q.empty():
            data = q.get()
            self.audio_frames.append(data)
        self.master.after(100, self.record_audio)

    def stop_recording(self):
        if not self.is_recording:
            return
        self.is_recording = False
        self.stream.stop()
        self.stream.close()
        self.start_button.configure(state="normal")
        self.stop_button.configure(state="disabled")
        self.label.configure(text="⏳ Processing audio... please wait.", text_color="#33691e")
        audio_np = np.concatenate(self.audio_frames)
        sf.write(FILENAME, audio_np, SAMPLERATE)
        threading.Thread(target=self.process_audio).start()

    def process_audio(self):
        transcript_id = self.upload_to_assemblyai(FILENAME)
        if not transcript_id:
            self.show_error("Failed to upload audio for transcription.")
            return
        transcript_text = self.poll_assemblyai_transcript(transcript_id)
        if not transcript_text:
            self.show_error("Failed to transcribe audio or received empty transcript.")
            return

        translator = Translator()
        try:
            translated = translator.translate(transcript_text, src='kn', dest='en').text
        except Exception:
            translated = transcript_text

        disease, match_text, score = find_disease(translated, self.disease_map)
        output_text = (
            f"🌾 Transcribed (Kannada): {transcript_text}\n\n"
            f"🌐 English Translation: {translated}\n\n"
            f"🧠 Top match in database: {match_text if match_text else 'None'}\n"
            f"📊 Matching score: {score}\n"
            f"💧 Diagnosed Disease: {disease}"
        )
        self.master.after(0, self.show_result, output_text)
        disease_solution_tts.speak_solution(disease)

    def upload_to_assemblyai(self, filename):
        headers = {'authorization': API_KEY_ASSEMBLYAI}
        upload_url = 'https://api.assemblyai.com/v2/upload'
        with open(filename, 'rb') as f:
            response = requests.post(upload_url, headers=headers, data=f)
        if response.status_code == 200:
            return self.submit_transcript(response.json()['upload_url'])
        else:
            return None

    def submit_transcript(self, audio_url):
        headers = {'authorization': API_KEY_ASSEMBLYAI, "content-type": "application/json"}
        data = {'audio_url': audio_url, 'language_code': 'kn'}
        response = requests.post(ASSEMBLYAI_TRANSCRIPT_ENDPOINT, headers=headers, json=data)
        if response.status_code == 200:
            return response.json()['id']
        else:
            return None

    def poll_assemblyai_transcript(self, transcript_id):
        headers = {'authorization': API_KEY_ASSEMBLYAI}
        polling_endpoint = f"{ASSEMBLYAI_TRANSCRIPT_ENDPOINT}/{transcript_id}"
        while True:
            response = requests.get(polling_endpoint, headers=headers).json()
            if response['status'] == 'completed':
                return response['text']
            elif response['status'] == 'error':
                return None
            else:
                import time
                time.sleep(3)

    def show_result(self, output_text):
        self.label.configure(text="Press Start to Record again 🎤", text_color="#1b5e20")
        self.result_box.configure(state="normal")
        self.result_box.delete("1.0", "end")
        self.result_box.insert("end", output_text)
        self.result_box.configure(state="disabled")

    def show_error(self, msg):
        self.label.configure(text="")
        messagebox.showerror("Error", msg)

    def stop_output(self):
        """Stops any ongoing Kannada voice playback."""
        try:
            import pygame
            pygame.mixer.quit()  # stop any sound from gTTS
        except Exception:
            pass
        self.label.configure(text="🛑 Output stopped. Ready to record again.", text_color="#c62828")


if __name__ == "__main__":
    root = ctk.CTk()
    app = VoiceDiseaseApp(root)
    root.mainloop()
