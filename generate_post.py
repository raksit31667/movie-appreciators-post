#!/usr/bin/env python3
"""
Movie Appreciators Post Generator

Automatically generates monthly movie voting posts for the Movie Appreciators social club
by fetching upcoming movies from SF Cinema API, filtering and selecting movies evenly
distributed across the current month, and formatting them into a Google Chat-ready message.

Usage:
    python3 generate_post.py
"""

import sys
import json
from datetime import datetime
from typing import List, Dict, Tuple
import cloudscraper


# Constants
API_URL = "https://onl.sfcinema.com/ticket/data/content"
API_PARAMS = {
    "locale": "en",
    "channel": "web",
    "type": "coming_soon",
    "is_short": "false"
}

# Genres to exclude (concerts, live viewings, documentaries)
EXCLUDED_GENRES = ["Live Viewing", "Musical", "Documentary"]

# Emoji mapping for numbers
EMOJI_NUMBERS = {
    1: "1️⃣",
    2: "2️⃣",
    3: "3️⃣",
    4: "4️⃣",
    5: "5️⃣",
    6: "6️⃣",
    7: "7️⃣",
    8: "8️⃣",
    9: "9️⃣",
    10: "🔟"
}


def fetch_movies() -> List[Dict]:
    """
    Fetch movies from SF Cinema API.
    
    Returns:
        List of movie dictionaries
        
    Raises:
        requests.RequestException: If API request fails
        ValueError: If API response is invalid
    """
    try:
        scraper = cloudscraper.create_scraper()
        response = scraper.get(API_URL, params=API_PARAMS, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        if not data.get("success"):
            raise ValueError(f"API returned error: {data.get('meta', {})}")
        
        movies = data.get("data", [])
        if not isinstance(movies, list):
            raise ValueError("Invalid API response format")
        
        return movies
        
    except cloudscraper.exceptions.CloudflareChallengeError as e:
        raise Exception(f"Cloudflare challenge failed: {e}")
    except Exception as e:
        if "timeout" in str(e).lower():
            raise Exception("Request timed out. Please check your internet connection.")
        raise Exception(f"Failed to fetch movies: {e}")
    except json.JSONDecodeError:
        raise ValueError("Failed to parse API response")


def get_current_month() -> str:
    """
    Get current month in YYYY-MM format.
    
    Returns:
        Current month string (e.g., "2026-03")
    """
    return datetime.now().strftime("%Y-%m")


def get_week_of_month(date_str: str) -> int:
    """
    Calculate week number within the month for a given date.
    
    Args:
        date_str: Date string in YYYY-MM-DD format
        
    Returns:
        Week number (1-5)
    """
    try:
        date = datetime.strptime(date_str, "%Y-%m-%d")
        day = date.day
        # Week 1: days 1-7, Week 2: days 8-14, etc.
        return ((day - 1) // 7) + 1
    except ValueError:
        return 1  # Default to week 1 if parsing fails


def filter_by_month(movies: List[Dict], target_month: str) -> List[Dict]:
    """
    Filter movies by target month.
    
    Args:
        movies: List of movie dictionaries
        target_month: Target month in YYYY-MM format
        
    Returns:
        Filtered list of movies
    """
    return [
        movie for movie in movies
        if movie.get("releaseDate", "").startswith(target_month)
    ]


def exclude_concerts_and_live_viewings(movies: List[Dict]) -> List[Dict]:
    """
    Exclude concerts, live viewings, and documentaries.
    
    Args:
        movies: List of movie dictionaries
        
    Returns:
        Filtered list of movies
    """
    filtered = []
    for movie in movies:
        genre = movie.get("genre", "")
        # Check if any excluded genre is in the movie's genre string
        if not any(excluded in genre for excluded in EXCLUDED_GENRES):
            filtered.append(movie)
    return filtered


def filter_movies(movies: List[Dict], target_month: str) -> List[Dict]:
    """
    Apply all filters to movies.
    
    Args:
        movies: List of movie dictionaries
        target_month: Target month in YYYY-MM format
        
    Returns:
        Filtered list of movies
    """
    filtered = filter_by_month(movies, target_month)
    filtered = exclude_concerts_and_live_viewings(filtered)
    return filtered


def group_movies_by_week(movies: List[Dict]) -> Dict[int, List[Dict]]:
    """
    Group movies by week number within the month.
    
    Args:
        movies: List of movie dictionaries
        
    Returns:
        Dictionary mapping week number to list of movies
    """
    weeks = {}
    for movie in movies:
        release_date = movie.get("releaseDate", "")
        if release_date:
            week = get_week_of_month(release_date)
            if week not in weeks:
                weeks[week] = []
            weeks[week].append(movie)
    return weeks


def get_primary_genre(movie: Dict) -> str:
    """
    Extract primary genre from movie.
    
    Args:
        movie: Movie dictionary
        
    Returns:
        Primary genre string
    """
    genre = movie.get("genre", "")
    # Get first genre if multiple are listed (comma-separated)
    if "," in genre:
        return genre.split(",")[0].strip()
    return genre.strip()


def select_movies_evenly(movies: List[Dict], count: int = 9) -> List[Dict]:
    """
    Select movies evenly distributed across weeks and genres using round-robin algorithm.
    
    Args:
        movies: List of movie dictionaries
        count: Number of movies to select (default: 9)
        
    Returns:
        Selected movies sorted by release date
    """
    if not movies:
        return []
    
    # Group movies by week
    weeks = group_movies_by_week(movies)
    
    if not weeks:
        return []
    
    # Track selected genres to ensure diversity
    selected = []
    selected_genres = []
    week_numbers = sorted(weeks.keys())
    
    # Round-robin selection across weeks with genre diversity
    max_iterations = count * len(week_numbers)  # Prevent infinite loop
    iteration = 0
    
    while len(selected) < count and any(weeks.values()) and iteration < max_iterations:
        iteration += 1
        for week_num in week_numbers:
            if len(selected) >= count:
                break
            if not weeks[week_num]:
                continue
            
            # Try to find a movie with a different genre
            found = False
            for i, movie in enumerate(weeks[week_num]):
                primary_genre = get_primary_genre(movie)
                # Allow genre if we have less than 2 movies of this genre already
                if selected_genres.count(primary_genre) < 2:
                    selected.append(weeks[week_num].pop(i))
                    selected_genres.append(primary_genre)
                    found = True
                    break
            
            # If no diverse genre found, just take the first movie
            if not found and weeks[week_num]:
                movie = weeks[week_num].pop(0)
                selected.append(movie)
                selected_genres.append(get_primary_genre(movie))
    
    # Sort by release date
    selected.sort(key=lambda m: m.get("releaseDate", ""))
    
    return selected


def get_emoji_number(index: int) -> str:
    """
    Get emoji for a given number.
    
    Args:
        index: Number (1-10)
        
    Returns:
        Emoji string
    """
    return EMOJI_NUMBERS.get(index, str(index))


def get_month_name(month_str: str) -> str:
    """
    Convert YYYY-MM format to full month name and year.
    
    Args:
        month_str: Month string in YYYY-MM format
        
    Returns:
        Formatted month name (e.g., "March 2026")
    """
    try:
        date = datetime.strptime(month_str, "%Y-%m")
        return date.strftime("%B %Y")
    except ValueError:
        return month_str


def format_post(movies: List[Dict], month: str) -> str:
    """
    Format movies into Google Chat post template.
    
    Args:
        movies: List of selected movie dictionaries
        month: Month string in YYYY-MM format
        
    Returns:
        Formatted post string
    """
    month_name = get_month_name(month)
    
    lines = [
        f"Movie Appreciators - {month_name}",
        "",
        "Let's vote which movie we gonna watch reimburse this month:",
        ""
    ]
    
    # Add movies with emoji numbers
    for i, movie in enumerate(movies, 1):
        emoji = get_emoji_number(i)
        title = movie.get("title", "Unknown Title")
        lines.append(f"{emoji} {title}")
    
    # Add "Others" option
    lines.append("*️⃣ Others")
    lines.append("")
    lines.append("Also feel free to suggest any other movies! Cheers!")
    
    return "\n".join(lines)


def main():
    """
    Main function to orchestrate the workflow.
    """
    try:
        print("Fetching movies from SF Cinema API...")
        movies = fetch_movies()
        print(f"✓ Fetched {len(movies)} movies")
        
        current_month = get_current_month()
        print(f"✓ Current month: {get_month_name(current_month)}")
        
        print("Filtering movies...")
        filtered = filter_movies(movies, current_month)
        print(f"✓ Found {len(filtered)} suitable movies for {get_month_name(current_month)}")
        
        if not filtered:
            print(f"\n⚠️  No suitable movies found for {get_month_name(current_month)}")
            print("This might be because:")
            print("  - No movies are scheduled for this month")
            print("  - All movies are concerts or live viewings")
            sys.exit(1)
        
        print("Selecting movies evenly across weeks...")
        selected = select_movies_evenly(filtered, count=9)
        print(f"✓ Selected {len(selected)} movies")
        
        print("\n" + "="*60)
        print("GENERATED POST (Copy and paste to Google Chat)")
        print("="*60 + "\n")
        
        post = format_post(selected, current_month)
        print(post)
        
        print("\n" + "="*60)
        print("✓ Post generated successfully!")
        print("="*60)
        
    except Exception as e:
        if "network" in str(e).lower() or "connection" in str(e).lower():
            print(f"\n❌ Network Error: {e}", file=sys.stderr)
            print("Please check your internet connection and try again.", file=sys.stderr)
        else:
            print(f"\n❌ Error: {e}", file=sys.stderr)
        sys.exit(1)
    except ValueError as e:
        print(f"\n❌ Data Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
