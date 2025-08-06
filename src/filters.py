from markupsafe import Markup
import re 
from unidecode import unidecode 
from datetime import datetime

def format_with_tooltip(number, service):
    """
    Jinja/HTML filter. Adds a hover tooltip when follower data is missing."""
    if number:
        return f"{format_number_with_commas(number)}"
    else:
        return Markup(f'<a href="#" data-toggle="tooltip" data-placement="top" class="hidden-link" onclick="return false" title="Upgrade to {service} Business account to start tracking this platform.">Absent</a>')


def add_text_tooltip(text, tooltip_message):
    if text is None or tooltip_message is None:
        return text
    return Markup(f'<a href="#" data-toggle="tooltip" data-placement="top" class="hidden-link-profile" onclick="return false" title="{tooltip_message}">{text}</a>')


def format_number_with_commas(number):
    """
    Jinja/HTML filter. Add commas to follower count. Convert to int if string is passed.
    """
    if number is None: 
        return '0'
    elif isinstance(number, str):
        try:
            number = int(number)
        except ValueError:
            return str(number)

    return '{:,}'.format(number)


def format_number_with_letter(number):
    """
    Jinja/HTML filter. Formatting numbers with 'M' or 'K' at the end of follower count.
    """
    if number is None: 
        return str(0)
    elif number >= 1000000:
        return '{:.2f}M'.format(number / 1000000)
    elif number >= 1000:
        return '{:.1f}K'.format(number / 1000)
    else:
        return str(number)


def convert_possessive(word):
    """
    Convert either irregular or regular possessive noun.
    
    Returns corrected word.
    """
    word = word.strip()

    if word[-1] == 's':
        return f"{word}'"
    else:
        return f"{word}'s"
    

def format_representing(state:str, district:str):
    """
    Convert state name to possessive form and handle instances of 'At-Large' districts.
    
    Returns corrected string.
    """
    if district == 'At-Large':
        district = "At-Large Congressional District"
    state = convert_possessive(state)

    if district[-8:].lower() != 'district':
        district += " District"

    return f"{state} {district}"


def find_average(follower_count: int, num_users: int):
    if num_users <= 0:
        return None

    average = round(follower_count / num_users)
    return format_number_with_commas(average)


def find_standing(user_followers, median):
    diff = user_followers - median
    distance = abs(diff)

    return distance, (diff >= 0)


def round_2(num):
    """
    Return number rounded to the second decimal place
    """
    if num is None or num == 'None':
        return 'No Data'
    return str(round(float(num), 2))


def readable_date(date):
    if date is None:
        return ''
    return date.strftime('%B %d, %Y')


def handle_engagement(data):
    if data is None or data == 0 or data == 'None':
        return 'No Data'
    try:
        num = float(data)
    except:
        num = int(data)
    return round(num, 2)


def handle_missing_data(data, platform=""):
    if data is None or data == 0 or data == 'None':
        return f'No {platform} Data' if platform != "" else 'No Data'
    if type(data) is int:
        return format_number_with_commas(data)
    if data.isdigit():
        data = int(data)
        return format_number_with_commas(data)
    return data


def capitalize_word(word):
    processed = handle_missing_data(word)
    return processed.capitalize()


def strip_word(word):
    return word.strip()


def handle_missing_rank(rank, total, platform=""):
    if not rank:
        return "No Data"
    if not total or rank > total:
        return "No Data"
    else:
        return f"{rank} of {total} users"


def parse_date(date_str):
    for fmt in ("%Y-%m-%d", "%m/%d/%Y"):
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue
    raise ValueError(f"time data {date_str} does not match any expected format")


def format_cutoff_label(string):
    if ' - ' in string:
        start, end = string.split(' - ')
        start = start.strip()
        end = end.strip()
        
        try:
            start_date = parse_date(start)
            end_date = parse_date(end)
            return f"between {start_date.strftime('%B %d, %Y')} and {end_date.strftime('%B %d, %Y')}"
        except ValueError as e:
            print(f"Error parsing dates(1): {e}")
            return string
    else:
        sentence = f"over the last {string.lower()}"
        return sentence
    

def format_data_cutoff(data_cutoff, string, type=None):
    if ' - ' in string:
        try:
            start, end = map(str.strip, string.split(' - '))
            start_date = parse_date(start)
            end_date = parse_date(end)
            if type == 'short':
                return f"Between {start_date.strftime('%m/%d/%y')} and {end_date.strftime('%m/%d/%y')}"
            return f"between {start_date.strftime('%m/%d/%y')} - {end_date.strftime('%m/%d/%y')}"
        except ValueError as e:
            print(f"Error parsing dates(2): {e}.")
            return string
    else:
        if type == 'short':
            return f"Since {data_cutoff}"
        return f"since {data_cutoff}"


def format_cutoff_button(string):
    if ' - ' in string:
        start, end = map(str.strip, string.split(' - '))
        try:
            start_date = parse_date(start).strftime("%m/%d/%Y")
            end_date = parse_date(end).strftime("%m/%d/%Y")
            return f"Custom Range: {start_date} - {end_date}"
        except ValueError as e:
            print(f"Error parsing dates in button: {e}")
            return string
    else:
        return string


def handle_capitalization(handle, first, last):
    """
    Receives user handle of varying capitalization and formats with standard capitalization. Handles special characters in first or last name that do not occur in the handle. Handles hyphenated names or names with multiple parts separated by spaces. Handles instances where the social media handle contains initials or is comprised of only the three-letter initial. Includes a custom list `target_items` to capitalize words that commonly appear in member office social media handles (e.g. 'Rep', 'Real', 'Congressman').

    Returns the handle formatted according to the above constraints.
    """
    first_name = unidecode(first)
    last_name = unidecode(last)
    handle_lower = handle.lower()
    first_parts = re.split(r'\s|-', first_name)
    last_parts = re.split(r'\s|-', last_name)
    name = first_parts + last_parts 

    initials = ''
    last_initials = ''

    for part in name:
        initials += part[0].upper() if part else ''

    if len(last_parts) > 1:
        last_initials = ''.join(part[0].upper() for part in last_parts)

    if not initials or len(initials) == 0:
        initials = first_name[0].upper() + last_name[0].upper()

    target_items = ['Rep', 'Representative', 'Real', 'Speaker', 'Leader', 'Congresswoman', 'Congressman', 'Congress']

    target_items += first_parts + last_parts

    for item in target_items:
        if item.lower() in handle_lower and item.lower() != last_name.lower():
            handle_lower = handle_lower.replace(item.lower(), item.capitalize())
        elif item.lower() in handle_lower and item.lower() == last_name.lower():
            handle_lower = handle_lower.replace(item.lower(), last_name)

    if initials.lower() == handle_lower \
        or (len(initials) >= 3 and handle_lower[:3] == initials.lower()) \
        or (len(initials) >= 3 and handle_lower[3:] == initials.lower()) \
        or (len(initials) >= 3 and handle_lower[:2] == initials[:2].lower()):
        handle_lower = handle_lower.replace(initials.lower(), initials.upper())

    if handle_lower[-len(last_initials)::] == last_initials.lower():
        handle_lower = handle_lower.replace(last_initials.lower(), last_initials.upper())

    formatted_handle = handle_lower[0].capitalize() + handle_lower[1:]

    return formatted_handle
