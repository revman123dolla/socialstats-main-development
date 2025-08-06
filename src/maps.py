"""
Single file containing the platforms and related data extracted from the SocialBlade API response.
"""

links_map = {
    'twitter': 'twitter_url',
    'instagram': 'instagram_url',
    'facebook': 'facebook_url'
}

handles_map = {
    'twitter': 'twt_handle',
    'instagram': 'ig_handle',
    'facebook': 'fb_handle'
}

branding_map = {
    'twitter': ['avatar', 'banner'],
    'instagram': ['avatar'],
    'facebook': ['avatar', 'banner']
}

followers_key_map = {
    "twitter": "followers",
    "instagram": "followers",
    "facebook": "likes"
}

media_key_map = {
    "twitter": "tweets",
    "instagram": "media",
    "facebook": "talking_about"
}

abbreviations_map = {
    "twitter": "twt",
    "instagram": "ig",
    "facebook": "fb"
}

db_map = {
    "all": "all",
    "twitter": "twt",
    "instagram": "ig",
    "facebook": "fb"
}

# Service name == key ; values = list where index 0 is name in JSON / API response and index 1 is name of table col
available_daily_map = {
    "twitter": {
        "date": "data_date",
        "followers": "followers",
        "following": "following",
        "tweets": "posts"
    },
    "instagram": {
        "date": "data_date",
        "followers": "followers",
        "following": "following", 
        "media": "posts",
        "avg_likes": "avg_likes",
        "avg_comments": "avg_comments"
    },
    "facebook": {
        "date": "data_date", 
        "likes": "followers", 
        "talking_about": "talking_about"
    }
}

# Used in extract_growth_rate (daily.py) to retrieve the data for each platform's unique media variable name
daily_media_map = {
    "twitter": "tweets",
    "instagram": "media", 
    "facebook": "likes"
}

party_abbreviation_map = {
    'Democrat': 'DEM', 
    'Republican': 'REP'
}

# Used for committees (includes youtube)
# Key == col name in table ; Value == col name from source

# Following map for src/data/congress_legislators/committees.yml
committee_table_csv_columns = {
    'name' : 'name',
    'committee_type' : 'type',
    'identifier' : 'office'
}

# Following map for clerk API
committee_table_clerk_columns = {
    'short_name' : 'shortName',
    'identifier' : 'identifier',
}

# Following map for src/data/congress_legislators/committees.yml
committee_table_yaml_columns = {
    'url' : 'url',
    'minority_url' : 'minority_url',
    'jurisdiction' : 'jurisdiction'
}

committee_socials_abbreviation_map = {
    'twitter': 'twt',
    'instagram': 'ig',
    'facebook': 'fb',
    'youtube': 'yt'
}

# Assignment for 118th congress
committee_party_abbreviation_map = {
    'majority': 'Republican',
    'minority': 'Democrat'
}

timeframe_map = {
    "1 Month": 30,
    "3 Months": 90,
    "6 Months": 180,
    "9 Months": 270,
    "1 Year": 365
}