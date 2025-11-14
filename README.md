
## 🚀 Installation Guide

### 1. Clone or download the project

```bash
git clone https://github.com/LenguyenhungCS/Demo-Agent-Ecommerce.git
cd Demo-Agent-Ecommerce
```

### 2. Create a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the `.env` file

Create a `.env` file in the root directory and add the following:

```
GOOGLE_API_KEY=your_google_api_key_here
```

**Note:** Replace `your_google_api_key_here` with your API key from [Google AI Studio](https://aistudio.google.com/app/apikey)

### 5. Build the database

```bash
python build_database.py
```

This script will:
- Read all CSV files from the `data/` folder
- Create tables in the SQLite database (`shop.db`)
- Import product data

### 6. Run the application

```bash
streamlit run app.py
```

The application will open at: `http://localhost:8501`
