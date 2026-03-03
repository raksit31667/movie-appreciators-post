# Implementation Plan

## [Overview]
Create a Python script that automatically generates monthly movie voting posts for the Movie Appreciators social club by fetching upcoming movies from SF Cinema API, filtering and selecting 8 movies evenly distributed across the current month, and formatting them into a Google Chat-ready message.

The script will be a single Python file executed manually from the local machine. It will detect the current month automatically, exclude concerts and live viewings, and output formatted text that can be copied and pasted directly into Google Chat. The solution prioritizes simplicity and minimal maintenance with zero build steps and minimal dependencies.

## [Types]
Python uses duck typing, but we'll document expected data structures for clarity.

**Movie Dictionary Structure:**
```python
{
    'id': str,
    'type': str,
    'title': str,
    'genre': str,
    'rating': str,
    'releaseDate': str,  # Format: "YYYY-MM-DD"
    'contentLength': int,
    'media': {
        'portrait': str,
        'landscape': str,
        'shareBanner': str,
        'video': str
    },
    'synopsis': str,
    'actor': [{'name': str, 'image': str | None}],
    'director': str | None,
    'eventId': str | None,
    'ribbon': {'name': str, 'startColor': str, 'endColor': str} | None,
    'rerelease': Any,
    'contentFormat': [str]
}
```

**API Response Structure:**
```python
{
    'success': bool,
    'meta': {
        'status': int,
        'error': {
            'code': str,
            'message': {'en': str, 'th': str}
        }
    },
    'data': [Movie]  # List of movie dictionaries
}
```

**Selected Movie Tuple:**
```python
(title: str, release_date: str, genre: str, week_number: int)
```

## [Files]
Single file implementation for maximum simplicity.

**New Files to Create:**
- `generate_post.py` - Main script containing all logic (fetching, filtering, selecting, formatting)
- `requirements.txt` - Python dependencies (just `requests`)
- `README.md` - Usage instructions and documentation
- `.gitignore` - Ignore Python cache files

**File Structure:**
```
movie-appreciators-post/
├── generate_post.py      # Main script (~200 lines)
├── requirements.txt      # Dependencies
├── README.md            # Documentation
└── .gitignore          # Git ignore
```

**No separate modules needed** - All functionality in one file for easy maintenance and portability.

## [Functions]
All functions will be defined in `generate_post.py` with clear docstrings.

**API Functions:**
- `fetch_movies() -> list[dict]`
  - Makes GET request to SF Cinema API
  - Returns list of movie dictionaries
  - Raises exception on API failure with clear error message

**Filtering Functions:**
- `filter_by_month(movies: list[dict], target_month: str) -> list[dict]`
  - Filters movies where releaseDate matches target month (YYYY-MM format)
  - Returns filtered list

- `exclude_concerts_and_live_viewings(movies: list[dict]) -> list[dict]`
  - Excludes movies with genre containing "Live Viewing", "Musical", "Documentary"
  - Returns filtered list

- `filter_movies(movies: list[dict], target_month: str) -> list[dict]`
  - Combines both filters
  - Returns final filtered list

**Selection Functions:**
- `get_week_of_month(date_str: str) -> int`
  - Parses "YYYY-MM-DD" string
  - Returns week number (1-5) within the month
  - Week 1 = days 1-7, Week 2 = days 8-14, etc.

- `group_movies_by_week(movies: list[dict]) -> dict[int, list[dict]]`
  - Groups movies by week number
  - Returns dictionary: {week_number: [movies]}

- `select_movies_evenly(movies: list[dict], count: int = 8) -> list[dict]`
  - Selects up to `count` movies distributed evenly across weeks
  - Algorithm: Round-robin selection from each week
  - Returns selected movies sorted by release date

**Formatting Functions:**
- `get_emoji_number(index: int) -> str`
  - Returns emoji for numbers 1-8 (1️⃣, 2️⃣, etc.)
  - Returns *️⃣ for "Others" option

- `get_month_name(month_str: str) -> str`
  - Converts "2026-03" to "March 2026"
  - Uses Python's datetime.strftime

- `format_post(movies: list[dict], month: str) -> str`
  - Formats movies into Google Chat post template
  - Returns complete formatted string ready to paste

**Utility Functions:**
- `get_current_month() -> str`
  - Returns current month in "YYYY-MM" format
  - Uses datetime.now()

**Main Function:**
- `main() -> None`
  - Orchestrates entire workflow
  - Handles errors and prints user-friendly messages
  - Prints formatted post to console

## [Classes]
No classes needed. Pure functional approach for simplicity.

## [Dependencies]
Minimal dependencies for easy maintenance.

**Production Dependencies:**
- `requests==2.31.0` - HTTP library for API calls (only external dependency)

**Standard Library (No Installation Needed):**
- `datetime` - Date manipulation and formatting
- `json` - JSON parsing (API response)
- `sys` - Exit codes and error handling
- `calendar` - Month name formatting

**Installation:**
```bash
pip3 install requests
```

Or using requirements.txt:
```bash
pip3 install -r requirements.txt
```

## [Testing]
Manual testing strategy with clear validation steps.

**Test Scenarios:**
1. **Normal Month (March 2026)**
   - Run: `python3 generate_post.py`
   - Verify: 8 movies selected from March 2026
   - Check: Movies spread across different weeks
   - Validate: No concerts/live viewings included

2. **Month with Few Movies**
   - Test with month having <8 suitable movies
   - Verify: Returns all available movies
   - Check: No errors or crashes

3. **Month with Many Movies**
   - Test with month having >20 movies
   - Verify: Exactly 8 movies selected
   - Check: Even distribution across weeks

4. **API Error Handling**
   - Disconnect internet and run
   - Verify: Clear error message displayed
   - Check: Script exits gracefully

5. **Edge Cases**
   - Month with all movies in one week
   - Month with no suitable movies
   - Malformed API response

**Validation Checklist:**
- [ ] Script runs without errors
- [ ] Output format matches template exactly
- [ ] Movies are from current month only
- [ ] No concerts or live viewings included
- [ ] 8 movies selected (or fewer if not enough)
- [ ] Movies distributed across weeks
- [ ] Emoji numbers display correctly
- [ ] Month name is correct
- [ ] Can copy/paste output directly to Google Chat

**Manual Test Commands:**
```bash
# Test basic execution
python3 generate_post.py

# Test with verbose output (if implemented)
python3 generate_post.py --verbose

# Test error handling (disconnect internet first)
python3 generate_post.py
```

## [Implementation Order]
Step-by-step implementation to build incrementally.

**1. Project Setup (5 minutes)**
   - Create `generate_post.py` file
   - Create `requirements.txt` with `requests==2.31.0`
   - Install dependencies: `pip3 install -r requirements.txt`
   - Add shebang and basic imports

**2. Constants and Configuration (5 minutes)**
   - Define API URL constant
   - Define excluded genres list
   - Add emoji mapping dictionary
   - Set up basic script structure

**3. API Fetching (15 minutes)**
   - Implement `fetch_movies()` function
   - Add error handling for network failures
   - Test with actual API call
   - Print raw response to verify structure

**4. Date Utilities (10 minutes)**
   - Implement `get_current_month()`
   - Implement `get_week_of_month()`
   - Test with various dates
   - Verify week calculations are correct

**5. Movie Filtering (15 minutes)**
   - Implement `filter_by_month()`
   - Implement `exclude_concerts_and_live_viewings()`
   - Implement `filter_movies()` wrapper
   - Test with sample data

**6. Movie Selection (20 minutes)**
   - Implement `group_movies_by_week()`
   - Implement `select_movies_evenly()` with round-robin algorithm
   - Test with various distributions
   - Handle edge cases (empty weeks, single week)

**7. Post Formatting (15 minutes)**
   - Implement `get_emoji_number()`
   - Implement `get_month_name()`
   - Implement `format_post()`
   - Test output format matches template

**8. Main Orchestration (10 minutes)**
   - Implement `main()` function
   - Add try-except error handling
   - Add user-friendly console messages
   - Test end-to-end flow

**9. Documentation (10 minutes)**
   - Create `README.md` with:
     - Installation instructions
     - Usage examples
     - Troubleshooting section
   - Add docstrings to all functions
   - Add inline comments for complex logic

**10. Testing and Refinement (20 minutes)**
    - Run with current month data
    - Verify output can be pasted to Google Chat
    - Test error scenarios
    - Refine selection algorithm if needed
    - Add any missing error messages

**11. Final Polish (10 minutes)**
    - Create `.gitignore` for `__pycache__/`
    - Add example output to README
    - Test one final time
    - Document any known limitations

**Total Estimated Time: ~2 hours**

**Script Execution Flow:**
```
1. Script starts
2. Get current month (YYYY-MM)
3. Fetch movies from API
4. Filter by current month
5. Exclude concerts/live viewings
6. Group by week
7. Select 8 movies evenly
8. Format into Google Chat post
9. Print to console
10. User copies and pastes
```

**Error Handling Strategy:**
- Network errors: Clear message "Failed to fetch movies. Check internet connection."
- API errors: Show status code and error message
- No movies found: "No suitable movies found for [Month]"
- Parsing errors: "Failed to parse API response"
- All errors exit with code 1 for scripting integration
