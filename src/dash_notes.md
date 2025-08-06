## RENDER USER PROFILE
### no mod
-  x = get user profile by member id : member_id
-  x = get recent party comparison ::
-  x = get recent state comparison :: 

### need to mod
-  x5 = **get user daily by member id** : member_id                                                 o
    -  ~~x = get most recent date : cursor, member_id~~                                             x
    -  __x = fetch member data : cursor, member_id, oldest_date_in_range, most_recent_date__        o
        -  execute sql query : cursor, data_query, (member_id, oldest_date, most_recent_date)       x 
    -  ~~x3 = process member data : rows~~                                                          x
        -  ~~x3 = manage daily data : daily_data~~                                                  x
            -  ~~x3 = split_daily_data : daily_data~~                                               x
            -  ~~x = sort_daily_data : twitter_data, instagram_data, facebook_data~~                x

-  ~~x = **extend missing dates** : twitter_daily~~                                                 x
-  ~~x = **extend missing dates** : instagram_daily~~                                               x
-  ~~x = **extend missing dates** : facebook_daily~~                                                x

-  x = **get range percent change** : twitter_daily, instagram_daily, fb_daily
    -  x2 = initialize dates percent change : date_start, date_cutoff_limit 
    -  x2 = calculate platform changes : services_data, recent, cutoff, percent_changes, queried_recent_dates
        -  x2 = manage change calculation for service : service, recent, cutoff 
            -  x2 = grab two days data : service_data, recent, cutoff 
            -  x2 = fill recent data : service_data, recent_data, recent
            -  x = calculate percent change : cuttoff_data.get('followers'), recent_data.get('followers') [[x2 for 'following' and 'posts']]
    -  x = calculate total percent change : services_data, recent, cutoff, queried_recent_dates
        -  x2 = get totals values : services_data, recent, cutoff, queried_recent_dates
            -  x = fill recent totals data : services_data, recent, queried_recent_dates 
                -  x = calc data totals : services_data, recent, queried_recent_dates, 'recent1'
                    -  x = sum metrics : data_totals
                -  x = calc data totals : services_data, recent, 'recent'
                    -  x = sum metrics : data_totals
            -  x = calc data totals : services_data, cutoff, testing_note='cutoff'
        -  x = calculate percent change : cutoff_totals[metric], recent_totals[metric]

-  x = **get user counts** ::
    - x = execute count query : (cursor, condition) for key, condition in dict
    - x = get state counts : cursor 

-  x = **compile profile medians** : member_id
    - x = get member id info : member 
    - x2 = find median : type_item, member_data_map['own_party']
        - x = create median query : type, party, state, member, social 
        - x2 = calculate median : data, type
    - x2 = find median : type_item, member_data_map['opp_party']
    - x2 = find median : type_item, member_data_map['state']

-  x = **get post count** : member_id

-  x2 = **get post growth** : member_id, post_count
    - x2 = process post results : unfiltered_results
    - x = find post change : old_dates, today_count 
        - x = percent_change : old_dates[platform], new_dates[platform]


## RENDER COMMITTEE TEMPLATE 
### no mod
x = get committee profile by id : committee_id, profile_type 

### need to mod
x5 = get committee daily by id : committee_id, committee_type=profile_type
x = extend missing dates : twitter_daily
x = extend missing dates : instagram_daily
x = extend missing dates : facebook_daily
x = get range percent change : twitter_daily, instagram_daily, fb_daily
x = compile committee profile medians : profile_type
x = get committee counts : profile_type
x = get committee post count : committee_id 
x2 = get committee post growth : committee_id, post_count

