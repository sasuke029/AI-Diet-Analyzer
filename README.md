# AI Diet Analyzer

An intelligent dietary tracking app that identifies food from photos using computer vision, looks up nutritional data, and gives personalized recommendations based on your fitness goals.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-1.57-red)
![PyTorch](https://img.shields.io/badge/PyTorch-2.x-orange)
![Ollama](https://img.shields.io/badge/LLM-Ollama%20%2F%20LLaMA%203.2-green)

---

## How It Works

1. **Upload a food photo** — drop any meal photo into the app
2. **CNN detects the food** — EfficientNet-B0 fine-tuned on Food101 (101 classes) identifies what's in the image
3. **LLM resolves ambiguity** — if you add a text hint ("bowl of mixed nuts"), LLaMA 3.2 reconciles it with the CNN prediction for better accuracy
4. **Nutrition lookup** — fetches macros from the USDA FoodData Central API, with a local database as fallback when offline
5. **Log & track** — meals are saved to your profile; daily totals and progress toward your targets are shown in real time
6. **Recommendations** — rule-based tips compare your intake against goal-specific targets (muscle gain, weight loss, general health)

---

## Features

- **Food photo recognition** — 101 food classes via EfficientNet-B0
- **LLM + CNN fusion** — combine text description with image prediction for improved accuracy
- **Manual correction** — override the detected food name before logging
- **User profiles** — create multiple profiles, each with independent meal history
- **Auto-calculated targets** — BMR + TDEE formula (Mifflin-St Jeor) sets personalized calorie and macro goals based on age, weight, height, activity level, and goal
- **Editable targets** — adjust any target at any time from the sidebar
- **Daily meal history** — all meals logged today shown with timestamps and macros
- **Progress tracking** — progress bars compare running daily totals against your targets
- **Offline fallback** — local nutrition database covers 50+ common foods when the USDA API is unavailable

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Computer Vision | EfficientNet-B0 (PyTorch), fine-tuned on Food101 |
| LLM | LLaMA 3.2 via Ollama (runs locally, no API key needed) |
| Nutrition Data | USDA FoodData Central API + local fallback DB |
| Web App | Streamlit |
| Meal Parsing | Ollama structured JSON extraction |
| Profile Storage | JSON files (per-profile meal logs) |

---

## Project Structure

```
ai_diet_analyzer/
├── app.py                          # Streamlit web app
├── main.py                         # CLI entry point
├── .env.example                    # Environment variable template
│
├── src/
│   ├── cv/
│   │   ├── food101_predictor.py    # EfficientNet-B0 inference
│   │   ├── train_food101.py        # Model training script
│   │   └── data_loader.py          # Food101 data loader
│   │
│   ├── nlp/
│   │   ├── meal_parser.py          # LLM meal text parser + food name resolver
│   │   └── meal_logger.py          # Per-profile meal logging
│   │
│   ├── nutrition/
│   │   ├── usda_api.py             # USDA FoodData Central API client
│   │   └── food_database.py        # Local nutrition database (50+ foods)
│   │
│   ├── pipeline/
│   │   └── unified_pipeline.py     # CNN → LLM → nutrition → log pipeline
│   │
│   ├── recommendation/
│   │   └── recommendation_engine.py # Goal-based nutrition recommendations
│   │
│   └── utils/
│       └── profile_manager.py      # Profile CRUD + BMR/TDEE calculation
│
├── models/                         # Trained model weights (not in git — see below)
└── data/                           # Food101 dataset + meal logs (not in git)
```

---

## Setup

### Prerequisites

- Python 3.10+
- [Ollama](https://ollama.com) installed and running locally
- LLaMA 3.2 model pulled: `ollama pull llama3.2`
- Food101 dataset (for training) or a pre-trained `.pth` file (for inference)

### 1. Clone the repository

```bash
git clone https://github.com/your-username/ai-diet-analyzer.git
cd ai-diet-analyzer
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install torch torchvision streamlit requests ollama python-dotenv pillow
```

### 4. Set up environment variables

```bash
cp .env.example .env
```

Edit `.env` and add your [USDA FoodData Central API key](https://fdc.nal.usda.gov/api-key-signup.html) (free):

```
USDA_API_KEY=your_api_key_here
```

### 5. Add the model weights

Place your trained model file at:

```
models/food101_efficientnet_b0_best.pth
```

To train from scratch using the Food101 dataset:

```bash
python src/cv/train_food101.py
```

### 6. Run the web app

```bash
streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser.

---

## Usage

### First run — create a profile

1. Open the app; you'll be prompted to create a profile
2. Enter your name, age, weight, height, activity level, and fitness goal
3. Daily nutrition targets are auto-calculated — adjust them if needed

### Analyzing a meal

1. Upload a food photo (JPG, PNG, or WebP)
2. Optionally type a description to help the model (e.g. *"bowl of mixed cashews and almonds"*)
3. Click **Detect Food** — the CNN identifies the food, LLM refines if a hint was given
4. Correct the food name if needed, then click **Log & Get Nutrition**
5. See meal macros, today's running totals, and personalized recommendations

### Switching profiles

Select a different profile from the sidebar dropdown. Each profile has its own independent meal history and daily targets.

---

## Known Limitations

- The CNN is limited to **101 Food101 classes** — foods outside this set (e.g. mixed nuts, exotic dishes) will be misidentified. Use the text hint or manual correction in these cases.
- Nutrition values are **per 100g estimates** scaled by the LLM's portion estimate, which may not match actual serving sizes precisely.
- Ollama must be **running locally** for LLM features to work. If Ollama is not running, the app falls back to the raw CNN prediction.
- The USDA API requires an **internet connection**. When offline, the local database covers ~50 common foods.

---

## License

MIT
