# Smart Campus Chatbot - Rajiv Gandhi Institute of Technology

An intelligent campus chatbot and smart facial recognition attendance management system built with Flask, OpenCV, MTCNN, and FaceNet.

---

## 📌 Features

- **Automated Face Recognition Attendance**:
  - Face detection and alignment using MTCNN.
  - Deep face embeddings and recognition using FaceNet (`20170512-110547`).
  - Real-time webcam face capture, student dataset creation, and automated attendance logging.
  - CSV attendance report exports with timestamped logs.

- **Student & Department Management**:
  - Add, update, and manage student details (Name, USN, Department, Section, Contact).
  - SQLite backend database for persistence.

- **Study Materials Repository**:
  - Centralized portal for lecture notes, study materials, PDFs, audio lectures, and video resources.
  - Categorized uploads with role-based access.

- **College Information Portal**:
  - Interactive web interface showcasing campus highlights, leadership, photo gallery, event videos, and digital notice board.

- **Telegram Bot Integration**:
  - Telegram bot integration for real-time notifications and student queries.

---

## 🛠️ Tech Stack

- **Backend**: Python, Flask
- **Computer Vision & ML**: OpenCV, TensorFlow, MTCNN, FaceNet, NumPy, SciPy
- **Database**: SQLite3
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap
- **Messaging**: Telepot (Telegram Bot API)

---

## 🚀 Getting Started

### 1. Prerequisites
- Python 3.8+ installed.
- Git & Git LFS installed.

### 2. Installation

Clone the repository:
```bash
git clone https://github.com/rachanakj31-gowda/smart-campus-chatbot.git
cd smart-campus-chatbot
```

Install the required dependencies:
```bash
pip install flask opencv-python tensorflow numpy scipy telepot requests werkzeug
```

### 3. Run the Application

```bash
python app.py
```

Access the portal in your browser at:
```
http://127.0.0.1:5000
```

---

## 📁 Project Structure

```
├── 20170512-110547/        # Pre-trained FaceNet model and student face datasets
│   ├── 20170512-110547.pb  # Frozen FaceNet graph
│   └── ids/                # Aligned face images per student ID
├── static/                 # CSS, JavaScript, images, PDFs, videos, and study material uploads
├── templates/              # Jinja2 HTML templates for the web portal
├── app.py                  # Main Flask web application entry point
├── database.py             # SQLite database models and initialization
├── dataset.py              # Script to capture and align faces for new students
├── detect_and_align.py     # MTCNN face detection and alignment utilities
├── recognition.py          # Real-time face recognition and attendance engine
├── attendance.db           # SQLite database for students and attendance
└── .gitignore              # Git ignore rules
```

---

## 👩‍💻 Author

- **Rachana** - [@rachanakj31-gowda](https://github.com/rachanakj31-gowda)
