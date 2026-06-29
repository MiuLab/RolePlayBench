import json
import copy

import argparse
import os
parser = argparse.ArgumentParser()
parser.add_argument('--file', type=str)
parser.add_argument('--anonymous', action='store_true')
args = parser.parse_args()
file_path = args.file
model_name = file_path.split("_")[0]

with open('data/id2metric.jsonl','r', encoding='utf-8') as f:
    id_metric = json.load(f)

token= "_token"

if args.anonymous:
    fold = f'shift_name_results{token}'
else:
    fold = 'results'

with open(f'{fold}/{model_name}/{file_path}.json','r',  encoding='utf-8') as f:
    datas = json.load(f)

results = []

for data in datas:
    if data['model_output'] != "" and data['model_output'] != "ERROR" and data['model_output'] != None:
        model_output = data['model_output'].split("\n")[0] # Prevent continuous generation
        data['model_output'] = model_output
        if str(data['id']) in id_metric:
            for x in id_metric[str(data['id'])]:
                data['metric_en']= x[0]
                data['metric_zh']= x[1]
                tmp = copy.deepcopy(data)
                results.append(tmp)

os.makedirs(f'{fold}/{model_name}/trans', exist_ok=True)
f= open(f"{fold}/{model_name}/trans/{file_path}_trans.json", 'w', encoding='utf-8') 
f.write(json.dumps(results, ensure_ascii=False, indent=4)) 
f.close()
