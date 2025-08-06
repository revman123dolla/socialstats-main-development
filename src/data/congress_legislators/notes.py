# YAML OUTPUT (one item)

{
    'type': 'house', 
    'name': 'House Committee on Agriculture', 
    'url': 'https://agriculture.house.gov/', 
    'minority_url': 'https://republicans-agriculture.house.gov', 
    'thomas_id': 'HSAG', 
    'house_committee_id': 'AG', 
    'subcommittees': [
        {'name': 'Forestry', 'thomas_id': '15', 'address': '1301 LHOB; Washington, DC 20515', 'phone': '(202) 225-2171'}, 
        {'name': 'Commodity Markets, Digital Assets, and Rural Development', 'thomas_id': '22', 'address': '1301 LHOB; Washington, DC 20515', 'phone': '(202) 225-2171'}, 
        {'name': 'General Farm Commodities, Risk Management, and Credit', 'thomas_id': '16', 'address': '1301 LHOB; Washington, DC 20515', 'phone': '(202) 225-2171'}, 
        {'name': 'Livestock, Dairy, and Poultry', 'thomas_id': '29', 'address': '1301 LHOB; Washington, DC 20515', 'phone': '(202) 225-2171'}, 
        {'name': 'Conservation, Research, and Biotechnology', 'thomas_id': '14', 'address': '1301 LHOB; Washington, DC 20515', 'phone': '(202) 225-2171'}, 
        {'name': 'Nutrition, Foreign Agriculture, and Horticulture', 'thomas_id': '03', 'address': '1301 LHOB; Washington, DC 20515', 'phone': '(202) 225-2171'}
    ], 
    'address': '1301 LHOB; Washington, DC 20515-6001', 
    'phone': '(202) 225-2171', 
    'rss_url': 'https://agriculture.house.gov/Rss.aspx?GroupID=1', 
    'jurisdiction': 'The House Committee on Agriculture has legislative jurisdiction over agriculture, food, rural development, and forestry.', 
    'youtube_id': 'UCOWh2WJxPywHIaccDWb8Mvg'
}

# SPREADSHEET

"""
COLUMNS
    - title
    - id
    - office
    - senator
    - gpo 
    - wikipedia 
    - twitter
    - facebook
    - youtube
    - youtubeChannel
    - instagram
    - LegComID (5 dig num)
    - LegOfcID
    - LegMemID
    - createdAt
    - updatedAt

"""


##########################################################

"""

spreadsheet 'title' == YAML 'name' (but remove 'House ' from YAML name)
spreadsheeet 'office' == YAML 'house_committee_id' but append '00' to the end


"""