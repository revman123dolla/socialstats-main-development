# Committee Builder

import yaml
import csv
# from data.congress_legislators import committees

def parse_yml():
    with open('src/data/congress_legislators/committees.yml', 'r') as file:
        try:
            contents = yaml.safe_load(file)
            return contents 
        except yaml.YAMLError as exc:
            print(f"YAML ERROR: {exc}")


def retrieve_from_yml(name):
    target = f"House {name}"
    with open('src/data/congress_legislators/committees.yml', 'r') as file:
        try:
            contents = yaml.safe_load(file)

            for item in contents:
                if item['name'] == target:
                    return item
        except yaml.YAMLError as exc:
            print(f"YAML ERROR: {exc}")


def parse_csv():

    csv_all = []

    with open('src/data/congress_legislators/committee_whole.csv', newline='') as file:
        reader = csv.reader(file, delimiter=',', quotechar='|')
        next(reader, None)      # skip header
        for row in reader:
            csv_item = {}

            committee_name = row[0].strip('"')
            csv_item['name'] = committee_name
            csv_item['type'] = row[1]
            csv_item['office'] = row[2]
            csv_item['twitter_majority'] = row[3]
            csv_item['twitter_minority'] = row[4]
            csv_item['instagram_majority'] = row[5]
            csv_item['instagram_minority'] = row[6]
            csv_item['facebook_majority'] = row[7]
            csv_item['facebook_minority'] = row[8]
            csv_item['youtube_majority'] = row[9]
            csv_item['youtube_minority'] = row[10]

            csv_all.append(csv_item)
            
    return csv_all


# def write_new_csv(data):
#     with open('src/data/committee_whole.csv', 'w', newline='') as file:
#         writer = csv.writer(file, delimiter=';')
        
#         for item in data:
#             row_to_write = item.values()
#             print(row_to_write)

#             writer.writerow(row_to_write)
            

def main():
    data = parse_csv()
    print(data)
    print(type(data))
    # write_new_csv(data)

if __name__=="__main__":
    retrieve_from_yml('Committee on Armed Services')