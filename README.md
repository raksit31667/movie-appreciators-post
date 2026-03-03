# Movie Appreciators Post Generator

Automatically generates monthly movie voting posts for the Movie Appreciators social club by fetching upcoming movies from SF Cinema API and formatting them into a Google Chat-ready message.

## Features

- 🎬 Fetches upcoming movies from SF Cinema API
- 📅 Automatically detects current month
- 🎯 Selects 9 movies evenly distributed across weeks
- 🚫 Excludes concerts, live viewings, and documentaries
- 📝 Formats output ready for Google Chat copy/paste
- ⚡ Simple single-file Python script

## Requirements

- Python 3.7 or higher (pre-installed on macOS)
- Internet connection

## Installation

1. **Clone or download this repository**

2. **Install dependencies:**
   ```bash
   pip3 install -r requirements.txt
   ```

   Or install directly:
   ```bash
   pip3 install requests
   ```

## Usage

Simply run the script:

```bash
python3 generate_post.py
```

The script will:
1. Fetch movies from SF Cinema API
2. Filter movies for the current month
3. Exclude concerts and live viewings
4. Select 9 movies evenly distributed across weeks
5. Print formatted post to console

### Example Output

```
Movie Appreciators - March 2026

Let's vote which movie we gonna watch reimburse this month:

1️⃣ ทั้งวัน 1,000 เรื่องบ้า
2️⃣ ฮินด์ ราจาบ เสียงร่ำไห้จากกาซา
3️⃣ เจ้าสาว!
4️⃣ โมบิลสูท กันดั้มวิง - เอนด์เลส วอลซ์
5️⃣ กล่องผีสุ่มวิญญาณ
6️⃣ คืนสยอง ห้องดับจิต
7️⃣ นับหนึ่งถึงมื้อแม่
8️⃣ มาร์ตี้ สุพรีม
9️⃣ มาสค์ไรเดอร์ กาบุ Guilty Parfait
*️⃣ Others

Also feel free to suggest any other movies! Cheers!
```

### Copy and Paste

1. Run the script
2. Copy the generated post from the console
3. Paste directly into Google Chat
4. Members can vote using emoji reactions

## How It Works

### Movie Selection Algorithm

The script uses a **round-robin distribution** algorithm to ensure movies are evenly spread across the month:

1. **Fetch** all upcoming movies from SF Cinema API
2. **Filter** by current month (e.g., March 2026)
3. **Exclude** concerts, live viewings, and documentaries
4. **Group** movies by week (Week 1: days 1-7, Week 2: days 8-14, etc.)
5. **Select** 9 movies using round-robin across weeks
6. **Sort** selected movies by release date
7. **Format** into Google Chat template with emoji numbers

### Week Calculation

- **Week 1:** Days 1-7
- **Week 2:** Days 8-14
- **Week 3:** Days 15-21
- **Week 4:** Days 22-28
- **Week 5:** Days 29-31

### Excluded Content

The script automatically excludes:
- Movies with "Live Viewing" in genre
- Movies with "Musical" in genre (often concerts)
- Movies with "Documentary" in genre (often concert films)

## Troubleshooting

### No movies found

```
⚠️  No suitable movies found for March 2026
```

**Possible reasons:**
- No movies scheduled for current month
- All movies are concerts or live viewings
- API is temporarily unavailable

**Solution:** Try again next month or check SF Cinema website manually

### Network error

```
❌ Network Error: Failed to fetch movies
```

**Solution:** Check your internet connection and try again

### API error

```
❌ Data Error: API returned error
```

**Solution:** The SF Cinema API might be temporarily down. Try again later.

## Project Structure

```
movie-appreciators-post/
├── generate_post.py          # Main script
├── requirements.txt           # Python dependencies
├── README.md                 # This file
├── .gitignore               # Git ignore rules
├── implementation_plan.md    # Detailed implementation plan
└── planning-conversation.md  # Planning process documentation
```

## Configuration

### Change Number of Movies

Edit `generate_post.py` and modify the `count` parameter:

```python
selected = select_movies_evenly(filtered, count=9)  # Change 9 to desired number
```

### Change Excluded Genres

Edit the `EXCLUDED_GENRES` constant in `generate_post.py`:

```python
EXCLUDED_GENRES = ["Live Viewing", "Musical", "Documentary"]
```

### Change API Endpoint

Edit the `API_URL` and `API_PARAMS` constants:

```python
API_URL = "https://onl.sfcinema.com/ticket/data/content"
API_PARAMS = {
    "locale": "en",
    "channel": "web",
    "type": "coming_soon",
    "is_short": "false"
}
```

## Development

### Running Tests

Manual testing checklist:

- [ ] Script runs without errors
- [ ] Output format matches template
- [ ] Movies are from current month only
- [ ] No concerts or live viewings included
- [ ] 9 movies selected (or fewer if not enough)
- [ ] 10th option is *️⃣ Others
- [ ] Movies distributed across weeks
- [ ] Emoji numbers display correctly
- [ ] Can copy/paste to Google Chat

### Code Structure

The script is organized into clear functions:

- **API Functions:** `fetch_movies()`
- **Filtering Functions:** `filter_by_month()`, `exclude_concerts_and_live_viewings()`, `filter_movies()`
- **Selection Functions:** `get_week_of_month()`, `group_movies_by_week()`, `select_movies_evenly()`
- **Formatting Functions:** `get_emoji_number()`, `get_month_name()`, `format_post()`
- **Utility Functions:** `get_current_month()`
- **Main Function:** `main()`

## Future Enhancements

Potential improvements:

- [ ] Add command-line arguments (`--month`, `--count`)
- [ ] Support multiple cinema venues
- [ ] Add genre preferences
- [ ] Export to different formats (JSON, CSV)
- [ ] Schedule automatic posting
- [ ] Add web interface
- [ ] Support multiple languages

## License

This project is created for internal use by the Movie Appreciators social club.

## Support

For issues or questions:
1. Check the Troubleshooting section
2. Review the implementation plan
3. Contact the project maintainer

## Credits

- **SF Cinema API:** https://www.sfcinemacity.com/
- **Venue:** SFX Cinema Central Rama 9
- **Club:** Movie Appreciators Social Club

---

**Last Updated:** March 3, 2026  
**Version:** 1.0.0
