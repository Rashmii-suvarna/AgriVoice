# 🌾 AgriVoice

AgriVoice is a voice-based crop disease diagnosis system designed to help farmers
identify crop diseases using Kannada voice input.

---

## 🔍 Problem Statement
Many farmers face difficulty using text-based systems due to language and literacy barriers.
AgriVoice enables farmers to describe crop symptoms using voice in Kannada and receive
both diagnosis and solution in audio form.

---

## ⚙️ System Workflow
1. User speaks crop symptoms in Kannada
2. Speech is converted to text using AssemblyAI
3. Text is translated to English
4. Disease is identified using fuzzy logic matching
5. Solution is provided as Kannada voice output

---

## 🧠 Technologies Used
- Python
- CustomTkinter (User Interface)
- AssemblyAI (Speech-to-Text)
- Google Translate
- Fuzzy Logic (thefuzz)
- gTTS (Text-to-Speech)

---

## 📊 Dataset Overview
- **disease_mapping.csv**  
  Contains English symptom descriptions mapped to crop diseases.

  Example:
  - **disease_mapping.csv**  
  Contains English symptom descriptions mapped to crop diseases.

  Example:  
Old leaves are the first to get sick.,Leaf Blight
Leaflets die from the tips downwards.,Leaf Blight

 
- **disease_solution_tts.py**  
Contains Kannada voice solutions for identified diseases.

---

## 📦 Dependencies / Prerequisites
- Python 3.10+
- Internet connection (for speech-to-text & translation)
- AssemblyAI API key

Required Python libraries:
- sounddevice
- soundfile
- requests
- googletrans
- thefuzz
- numpy
- gTTS
- customtkinter

---

## ▶️ How to Run
1. Clone the repository
 ```bash
 git clone https://github.com/Rashmii-suvarna/AgriVoice.git
```
2.Navigate to project folder
```bash
cd AgriVoice
```

3.Create and activate virtual environment
```bash
python -m venv .venv
.\.venv\Scripts\activate
```

4.Install dependencies
```bash
pip install -r requirements.txt
```

5.Add your AssemblyAI API key in agri_voice_app.py

6.Run the application
```bash
python agri_voice_app.py
```
🎯 Key Highlights

Voice-first design for accessibility

Supports Kannada language

Lightweight fuzzy logic instead of heavy ML models

Farmer-friendly UI

🔐 Note

This project requires an AssemblyAI API key.
The key is not included in this repository for security reasons.


---

