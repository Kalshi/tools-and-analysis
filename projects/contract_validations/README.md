# Kalshi Contract Analysis

This repository provides a minimal example of:

1. A script (`downloader.py`) that uses Selenium to navigate a site, locate PDF links, and download them.
2. A script (`contract_analyzer.py`) that extracts text from PDFs, checks for suspicious keywords and patterns, and validates the presence of required sections.

---

## Setup and Installation

1. **Clone this repository**:
   ```bash
   git clone https://github.com/YourUsername/fargate-selenium-project.git
   ```

2. **Create a virtual environment** (optional but recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # or venv\Scripts\activate on Windows
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure API keys and Selenium driver details**:
   - Edit `config.py` to set your API key placeholders.
   - Or export the necessary environment variables:
     ```bash
     export API_PUBLIC="YOUR-PLACEHOLDER-API-PUBLIC"
     export API_PRIVATE="YOUR-PLACEHOLDER-API-PRIVATE"
     export EVENTS_API_URL="https://api.elections.kalshi.com/trade-api/v2/events"
     ```
   - Ensure your Selenium driver (ChromeDriver, GeckoDriver, etc.) is installed and in your PATH.

5. **Run the PDF downloader**:
   ```bash
   python downloader.py
   ```
   This will download PDFs to the local `pdfs/` directory.

6. **Analyze the PDFs**:
   ```bash
   python contract_analyzer.py
   ```
   The analyzer script will extract text from each PDF in the `pdfs/` directory, check for suspicious keywords, special characters, missing required sections, contact info, explicit words, and more. It then ranks documents by a "suspicion" score.

---

## Contributing

Feel free to open issues or submit pull requests for improvements or feature requests.
