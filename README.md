
# Datheon Python Programming Internship

A collection of Python projects built during the internship program. Each task is in its own folder.

## Projects

| Task | Folder | Description |
|------|--------|-------------|
| 1 | `task1-hangman/` | Console Hangman game with ASCII gallows art, masked word display, and victory/defeat screens |
| 2 | `task2-portfolio/` | Stock portfolio tracker that calculates invested capital, current value, and gain/loss, and saves a CSV summary |
| 3 | `task3-organizer/` | File organizer that sorts a folder into category subfolders by extension, with logging and a dry-run mode |
| 4 | `task4-chatbot/` | Rule-based terminal chatbot that answers FAQs from a JSON file, handles greetings and multiple intents, and exits on bye/exit/quit |

## Requirements

- Python 3.8 or newer
- Optional: `yfinance` for live stock prices in Task 2 (`pip install yfinance`)

## How to Run

### Task 1: Hangman
```bash
cd task1-hangman
python hangman.py
```

### Task 2: Portfolio Tracker
```bash
cd task2-portfolio
python portfolio.py
```
Optional: place the S&P 500 company list in the same folder as `sp500_companies.csv` to show company names.

### Task 3: File Organizer
```bash
cd task3-organizer
python organizer.py "path/to/folder" --dry-run
python organizer.py "path/to/folder"
```
Always run with `--dry-run` first to preview the changes. Without a path, the script organizes your Downloads folder.

### Task 4: Chatbot
```bash
cd task4-chatbot
python chatbot.py
```
Both `chatbot.py` and `faq_data.json` must be in the same folder. Type `bye`, `exit`, or `quit` to leave.

## Output Files
- `task1-hangman/task1_output.png`: screenshot of the Hangman game
- `task2-portfolio/task2_output.txt`: sample output from the portfolio tracker
- `task3-organizer/organizer.log`: log of the file organizer's actions
