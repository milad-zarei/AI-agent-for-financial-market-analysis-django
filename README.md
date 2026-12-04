# EcoGold Dashboard

**EcoGold Dashboard** is a Persian (RTL) financial-market monitoring dashboard built with Django. It collects public price bulletins from a configurable Telegram channel, uses an AI model through OpenRouter to extract structured market prices, stores the results in SQLite, and presents recent prices, historical trends, and an AI-generated market summary.

> **Disclaimer:** EcoGold is an experimental market-monitoring and commentary tool. Its output is not financial advice, and it should not be used as the sole basis for investment decisions.

## Features

- **Telegram bulletin collection:** Reads recent public posts from a Telegram channel's web preview.
- **AI-assisted price extraction:** Uses an OpenAI-compatible API through OpenRouter to extract prices from Persian-language bulletin text.
- **Market data storage:** Saves each processed bulletin and its extracted values in a Django database (SQLite by default).
- **Price dashboard:** Displays the latest available values for:
  - 18-karat gold
  - Emami coin
  - Bahar Azadi coin
  - Half coin and quarter coin
  - Tether (USDT)
  - Global gold ounce (USD)
  - Silver
- **Historical chart:** Plots recent values for 18-karat gold, Emami coin, and Tether.
- **Trend summary:** Calculates percentage changes and min/max values from collected bulletins.
- **AI market commentary:** Generates a concise Persian summary based on the latest saved prices and calculated trends.
- **Bulletin archive:** Provides a page for browsing up to the latest 100 saved bulletins.
- **Django admin:** Allows administrators to inspect stored bulletin records.
- **Persian RTL interface:** Includes a responsive, right-to-left dashboard interface.

## Technology Stack

- Python
- Django
- SQLite
- OpenRouter API (OpenAI-compatible chat completions)
- Beautiful Soup 4
- Requests
- Chart.js
- HTML and CSS

The exact Python dependencies are listed in [`requirements.txt`](requirements.txt).

## Project Structure

```text
.
├── dashboard/
│   ├── migrations/             # Database schema migrations
│   ├── admin.py                # Bulletin admin configuration
│   ├── models.py               # Bulletin database model
│   ├── services.py             # Telegram collection, AI extraction and trend logic
│   ├── urls.py                 # Dashboard application routes
│   └── views.py                # Dashboard and bulletin views
├── ecogold_dashboard/
│   ├── settings.py             # Django settings
│   ├── urls.py                 # Project URL configuration
│   └── wsgi.py
├── static/                     # Project static assets
├── templates/
│   ├── base.html
│   └── dashboard/
│       ├── home.html
│       └── bulletins.html
├── .env.example                # Create this file locally; do not commit secrets
├── .gitignore
├── manage.py
└── requirements.txt
```

## Requirements

- Python 3.10 or newer
- pip
- An OpenRouter API key for AI extraction and commentary
- Internet access to retrieve the public Telegram channel page and call OpenRouter

## Installation on Windows

The following commands use **PowerShell**. Run them from the project directory (the directory containing `manage.py`).

### 1. Clone the repository

```powershell
git clone https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
cd YOUR-REPOSITORY
```

Replace the URL and directory name with your GitHub repository details.

### 2. Create and activate a virtual environment

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation scripts, you can activate the environment for the current terminal session with:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Alternatively, use Command Prompt:

```bat
.venv\Scripts\activate.bat
```

### 3. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a file named `.env` in the project root (next to `manage.py`). Add your own credentials and settings:

```dotenv
DJANGO_SECRET_KEY=replace-with-a-long-random-secret
DJANGO_DEBUG=1

OPENROUTER_API_KEY=your-openrouter-api-key
OPENROUTER_MODEL=openai/gpt-oss-20b

TELEGRAM_CHANNEL=ecogold_ir
POST_LIMIT=20
```

Notes:

- `OPENROUTER_API_KEY` is required for AI-based extraction and commentary.
- `OPENROUTER_MODEL` selects the model used through OpenRouter. The default in the application is `openai/gpt-oss-20b`.
- `TELEGRAM_CHANNEL` is the public Telegram channel name without the `@` symbol. The default is `ecogold_ir`.
- `POST_LIMIT` controls how many of the latest channel posts are inspected per refresh. The default is `20`.
- `DJANGO_SECRET_KEY` should be a private, randomly generated value. The application currently has a development fallback, but you should set your own key.
- `DJANGO_DEBUG=1` enables Django debug mode for local development. Do not use debug mode in a public deployment.

**Never commit your real `.env` file or expose your API key.** Keep `.env` ignored by Git and share only placeholder values in `.env.example`.

### 5. Apply database migrations

```powershell
python manage.py migrate
```

This creates the database tables. Migration files in `dashboard/migrations/` are part of the source code and should be committed to Git.

### 6. (Optional) Create an administrator account

```powershell
python manage.py createsuperuser
```

Follow the prompts to create an account for the Django admin site.

### 7. Start the development server

```powershell
python manage.py runserver
```

Open the dashboard in your browser:

- Dashboard: http://127.0.0.1:8000/
- Bulletin history: http://127.0.0.1:8000/bulletins/
- Django admin: http://127.0.0.1:8000/admin/

Stop the server with `Ctrl+C`.

## Using the Dashboard

1. Open the dashboard at `http://127.0.0.1:8000/`.
2. Select **دریافت بولتن‌های جدید** (Fetch new bulletins).
3. The application retrieves recent public posts from the configured Telegram channel.
4. Posts that match the application's price-bulletin filters are sent to the configured AI model for structured price extraction.
5. New qualifying bulletins are saved to the database. Existing posts with an already stored Telegram post ID are skipped.
6. The dashboard displays the latest stored prices, recent chart data, calculated trends, and AI-generated commentary.
7. Open **بولتن‌ها و تاریخچه** to browse the latest saved bulletins.

The application currently processes data when the refresh action is triggered; it does not include a built-in scheduled background task.

## How It Works

At a high level, the data flow is:

```text
Public Telegram channel
          |
          v
Fetch recent channel posts
          |
          v
Filter likely price bulletins
          |
          v
OpenRouter AI extracts structured prices
          |
          v
Save bulletin and extracted data in SQLite
          |
          v
Dashboard, history, charts and trend calculations
          |
          v
AI-generated Persian market commentary
```

The extraction prompt asks the model to return structured values for the supported price fields and to leave missing or ambiguous values empty rather than guessing. The application also checks for a minimum set of extracted prices before saving a bulletin.

## Data and Limitations

- Source data comes from public posts on the configured Telegram channel. The application does not represent an official exchange or market data provider.
- The collection process depends on Telegram's public web preview and may be affected by changes to Telegram's page structure, network access, or channel availability.
- AI extraction can make mistakes, especially when source posts contain ambiguous formatting, mixed currencies, or unclear units. Review important values against the original bulletin.
- The extraction instructions explicitly avoid converting Rial to Toman when the unit is unclear.
- Trend calculations describe only the bulletins currently stored in the local database. They are not a complete representation of the market.
- AI commentary is generated from the available stored data and may be incomplete or incorrect.
- OpenRouter API usage may incur costs depending on the selected model and provider pricing.
- The dashboard uses SQLite by default. For a production deployment, evaluate an appropriate production database and deployment configuration.

## Useful Django Commands

Run these commands from the directory containing `manage.py`:

```powershell
# Check the Django project configuration
python manage.py check

# Create migration files after changing models
python manage.py makemigrations

# Apply database migrations
python manage.py migrate

# Create an admin user
python manage.py createsuperuser

# Run the local development server
python manage.py runserver
```

If you modify a model, commit the generated migration files along with the model changes. Other installations can then apply the same schema changes with `python manage.py migrate`.

## Security Notes

Before deploying or sharing the project:

- Keep `.env`, API keys, passwords, and production credentials out of Git.
- Use a strong private `DJANGO_SECRET_KEY`.
- Set `DJANGO_DEBUG=0` in production.
- Configure `ALLOWED_HOSTS` for the actual deployment domain. The current project settings allow only `127.0.0.1` and `localhost`, so production hosting requires a settings update.
- Use HTTPS and secure cookie settings in production.
- Review access to the refresh endpoint and Django admin before exposing the application publicly.
- Do not commit local databases or private user data.

## Contributing

Contributions and suggestions are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Make your changes and add or update migrations when models change.
4. Run `python manage.py check` and test the affected functionality.
5. Open a pull request describing the changes.

## License

No license has been specified yet. Unless a license is added to this repository, the default copyright rules apply and others do not automatically receive permission to reuse, modify, or distribute the code.
