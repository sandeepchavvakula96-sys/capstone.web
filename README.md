# SloganMaker AI — Capstone Project

A Streamlit web application that creates brand slogan ideas from a brand name, business category, product description, and preferred tone.

## Features
- Brand name and product description input
- Five tones: Creative, Professional, Funny, Emotional, and Modern
- Generate 3–10 slogan ideas
- AI generation using `google/flan-t5-base`
- Offline demo mode that works without downloading a model
- Download generated slogans as a text file
- Basic input validation

## Requirements
- Windows 10/11, macOS, or Linux
- Python 3.9 or later (Python 3.10 or 3.11 recommended)
- Internet connection for first-time AI model download

## Run on Windows

1. Extract `SloganMaker_AI.zip`.
2. Open the extracted `SloganMaker_AI` folder.
3. Click the folder address bar, type `cmd`, and press Enter.
4. Create a virtual environment:

   ```bash
   python -m venv venv
   ```

5. Activate it:

   ```bash
   venv\Scripts\activate
   ```

6. Upgrade pip:

   ```bash
   python -m pip install --upgrade pip
   ```

7. Install the requirements:

   ```bash
   pip install -r requirements.txt
   ```

8. Start the application:

   ```bash
   streamlit run app.py
   ```

9. Your browser should open automatically. If not, open the local address printed in the terminal, usually `http://localhost:8501`.

## First-time AI model setup
Choose **AI model (recommended)** in the sidebar. The first run downloads `google/flan-t5-base`, which can take some time and disk space. Later runs use the cached model.

If model download or installation fails, select **Offline demo (no download)**. This mode works without the AI model and still demonstrates the application's user flow.

## Project structure

```text
SloganMaker_AI/
├── app.py
├── requirements.txt
├── README.md
└── assets/
```

## Example input
- Brand: FreshDrop
- Category: Food & Beverage
- Description: Natural fruit juice made from fresh fruits
- Tone: Creative

## Academic note
This is a student capstone prototype. The AI mode uses a pretrained text-to-text model. Offline demo mode uses predefined templates and is included as a fallback, not as machine-learning output. Generated slogans should be reviewed for originality and trademark availability before commercial use.
