import json
from tqdm import tqdm

def cal_big5_score(dic):
    score = 0
    num = 0
    for key, value in dic.items():
        if '100%' in key:
            num += value
            score += 5 * value
        elif '75%' in key:
            num += value
            score += 4 * value
        elif '50%' in key:
            num += value
            score += 3 * value
        elif '25%' in key:
            num += value
            score += 2 * value
        elif '0%' in key:
            num += value
            score += 1 * value
        elif 'XXX' in key:
            return "Not found"
    score = score / num
    return score

with open('../data/RoleAgentBench_characters.json', 'r') as f:
    character_list = json.load(f).keys()
pdb_result = {}
pdb_result['pdb'] = {}

for roleee in tqdm(character_list):
    role = roleee.split('-')[0]
    language = roleee.split('-')[1]
    print(role)
    tmp_result = {}
    file_name = role.replace(" ", "") + ".json"
    with open('../data/pdb_data/RoleAgentBench/' + file_name, 'r') as f:
        data = json.load(f)
    try:
        mbti = data['personality highlights']['MBTI']
    except:
        mbti = 'Not found'
    if 'personality details' not in data:
        big5 = "Not found"
    else:
        big5 = {}
        big5['Extraversion'] = cal_big5_score(data['personality details']['Big 5 - Extraversion'])
        big5['Neuroticism'] = cal_big5_score(data['personality details']['Big 5 - Neuroticism'])
        big5['Agreeableness'] = cal_big5_score(data['personality details']['Big 5 - Agreeableness'])
        big5['Conscientiousness'] = cal_big5_score(data['personality details']['Big 5 - Conscientiousness'])
        big5['Openness'] = cal_big5_score(data['personality details']['Big 5 - Openness'])
        if "Not found" in big5.values():
            big5 = "Not found"
    try:
        tmp_result['source'] = data['source']
    except:
        tmp_result['source'] = 'Not found'
    tmp_result['16Personalities'] = mbti
    tmp_result['BFI'] = big5
    pdb_result['pdb'][role+'-'+language] = tmp_result
with open('../data/RoleAgentBench_labels.json', 'w', encoding='utf-8') as f:
    json.dump(pdb_result, f, indent=4, ensure_ascii=False)
