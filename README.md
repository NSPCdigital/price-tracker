# 💰 Smart Price Tracker

Automated price monitoring system for Polish e-commerce stores with real-time alerts and price history visualization.

## 🚀 Features

- **Multi-Store Support**: Tracks prices from x-kom, MediaExpert, Morele, and more
- **Price History**: Stores and visualizes price changes over time
- **Smart Alerts**: Notifies when price drops below target
- **Beautiful Dashboard**: Modern UI with charts and statistics
- **Automated Checks**: Background price monitoring
- **Database Storage**: SQLite for reliable data persistence

## 🛠️ Tech Stack

- **Backend**: Python, Flask, SQLAlchemy
- **Frontend**: HTML5, CSS3, JavaScript, Chart.js
- **Scraping**: Playwright (headless browser automation)
- **Database**: SQLite
- **Tools**: BeautifulSoup4, Threading

## ⚙️ Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/price-tracker.git
cd price-tracker
Create virtual environment:
Bash

python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac
Install dependencies:
Bash

pip install -r requirements.txt
playwright install chromium
Run the application:
Bash

python app.py
Open browser: http://localhost:5000
📝 Usage
Add Product: Paste product URL and optionally set target price
Monitor: App automatically tracks price changes
View History: Click "Historia" to see price chart
Get Alerts: Receive notification when price drops below target
🔧 Configuration
Default check interval: Manual (click "Check All")
Database: SQLite (automatic setup)
Port: 5000 (configurable in app.py)
📊 Supported Stores
✅ x-kom.pl
✅ MediaExpert.pl
✅ Morele.net
✅ Euro.com.pl
🔄 More coming soon...
🤝 Contributing
Feel free to submit issues and enhancement requests!

📄 License
MIT License - feel free to use this project for your needs.

👨‍💻 Author
**NSPC Digital**
- GitHub: [@NSPCserwis](https://github.com/NSPCserwis)
- Website: [nspcdigital.pl](https://nspcdigital.pl)

Created with ❤️ to track the best deals.