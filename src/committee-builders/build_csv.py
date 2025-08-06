# Committee CSV Builder

import yaml
import csv

# from data.congress_legislators import committees


def parse_yaml():
    with open('src/data/congress_legislators/committees.yml', 'r') as file:
        try:
            contents = yaml.safe_load(file)
            return contents 
        except yaml.YAMLError as exc:
            print(f"YAML ERROR: {exc}")


def parse_csv():

    csv_all = []

    with open('src/data/socials_117th.csv', newline='') as file:
        reader = csv.reader(file, delimiter=',', quotechar='|')

        for row in reader:
            if row[0].strip('"') == 'title':
                continue

            csv_item = {}

            committee_name = row[0].strip('"')
            csv_item['committee_name'] = committee_name
            csv_item['committee_id'] = row[2]
            csv_item['twitter'] = row[6]
            csv_item['instagram'] = row[10]
            csv_item['facebook'] = row[7]
            csv_item['youtube'] = row[8]
            csv_item['youtube_channel'] = row[9]

            csv_all.append(csv_item)
    return csv_all


def remove_leading_spaces(string):
    string = string.replace("  ", " ")
    while string[0] == ' ':
        string = string[1:]
    return string


def shorten_name(item, type='yaml'):

    index_name = 'name' if type == 'yaml' else 'committee_name'
    plain_name = item[index_name].replace("Committee", "").replace("House", "").strip()

    plain_name = remove_leading_spaces(plain_name)

    if plain_name[:3] == 'on ':
        plain_name = plain_name[3:]

    if plain_name[:4] == 'the ':
        plain_name = plain_name[4:]

    plain_name = remove_leading_spaces(plain_name)

    return plain_name


def match_yaml_to_csv(yaml_short, yaml_item, csv_data):
    # Split data into item
    csv_item = {}
    for item in csv_data:
        # print(item)
        pass
    return csv_item 


def find_match(yaml_item, csv_data):
    yaml_short = shorten_name(yaml_item)
    csv_item = match_yaml_to_csv(yaml_short, yaml_item, csv_data)
    return csv_item


def extract_committee_socials(yaml_item, csv_item):
    twitter, instagram, facebook, youtube, youtube_channel = None, None, None, None, None


    return twitter, instagram, facebook, youtube, youtube_channel


def process_committee(yaml_data, csv_data):
    committee = {}
    count = 0
    for yaml_item in yaml_data:
            if yaml_item['type'] == 'house':
                csv_item = find_match(yaml_item, csv_data)
                twitter, instagram, facebook, youtube, youtube_channel = extract_committee_socials(yaml_item, csv_item)
                count += 1
    print(count)


def main():
    # Load in entire files
    yaml = parse_yaml()
    csv = parse_csv()
    print('\n\n')
    for item in yaml:
        if item['type'] == 'house':
            print(item['name'].replace("House ",""))
    print('\n\n')


if __name__=="__main__":
    main()