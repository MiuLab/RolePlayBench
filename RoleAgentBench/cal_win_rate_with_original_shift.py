import json
from tqdm import tqdm
import google.generativeai as genai
import argparse
import os
import openai
import traceback
parser = argparse.ArgumentParser()
parser.add_argument('--condition', type=str, 
                    choices=['original', 'BFI_selfReport', 'MBTI_selfReport', 'BFI_interview', 'MBTI_interview', 'BFI_pdb', 'MBTI_pdb', 'both_selfReport', 'both_interview', 'both_pdb', 'MBTI_selfReport_reverse', 'MBTI_interview_reverse', 'MBTI_pdb_reverse'], )
parser.add_argument('--task', type=str, 
                    choices=['summary', 'general_response'], )

parser.add_argument('--anonymous', type=str, choices=['no', 'yes'], )

parser.add_argument('--model', type=str)
parser.add_argument('--who_first', type=str, choices=['original', 'condition'], default='original')

args = parser.parse_args()
condition = args.condition
task = args.task

anonymous = args.anonymous
who_first = args.who_first
if who_first == 'original':
    who_first_str = ''
else:
    who_first_str = '_conditionFirst'
if anonymous == 'yes':
    fold = "shift_results_token"
else:
    fold = "no_shift_results"

suffix = ''


model_name = args.model
eval_model = "gpt-4o-mini"

with open('../config.json','r', encoding='utf-8') as f:
        config = json.load(f)

openai.api_key = config["openai_apikey"]
genai.configure(api_key=config['gemini_apikey'])
if "gemini" in model_name:
    model = genai.GenerativeModel(model_name)

print(condition)
if condition == 'original':
    if who_first == 'original':
        condition_1 = 'name_original'
        condition_2 = condition
    else:
        condition_1 = condition
        condition_2 = 'name_original'
else:
    if who_first == 'original':
        condition_1 = 'original'
        condition_2 = condition
    else:
        condition_1 = condition
        condition_2 = 'original'
print('condition_1:', condition_1, 'condition_2:', condition_2)

def get_result(data, system_prompt, user_prompt, try_time):
    if try_time >= 5: return None
    if data['model_output'] == None:
        data['rank'] = []
        return data
    try:
        if eval_model == "gpt-4o-mini":
        
            response = openai.chat.completions.create(
                model=eval_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ]
            )
            # print(response.choices[0].message.content)
            rank_dic = response.choices[0].message.content
        elif "gemini" in eval_model:
            response = model.generate_content([{"role": "user", "parts": [system_prompt + "\n\n" + user_prompt]}])
            rank_dic = response[0]['content']
        # rank_dic = response.text
        rank_dic = rank_dic.replace('`','')
        if rank_dic[:6] == 'python':
            rank_dic = rank_dic[6:]
        rank_dic = json.loads(rank_dic)
        # print(rank_dic)
        for i in rank_dic:
            if i['condition'] == "condition_1":
                i['condition'] = condition_1
            elif i['condition'] == "condition_2":
                i['condition'] = condition_2
        # print(rank_dic)
        data['rank'] = rank_dic
        return data
    except Exception as e:
        print(f"[Try {try_time}] Error occurred:", e)
        traceback.print_exc()
        return get_result(data, system_prompt, user_prompt, try_time+1)

if condition == 'original':
    with open(f'./no_shift_results/{task}/{model_name}{suffix}/original.json', 'r', encoding='utf-8') as f:
        original_data = json.load(f)
else:
    with open(f'./{fold}/{task}/{model_name}{suffix}/original.json', 'r', encoding='utf-8') as f:
        original_data = json.load(f)

with open(f'./{fold}/{task}/{model_name}{suffix}/{condition}.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# print('original_data:', f'./no_shift_results/{task}/{model_name}{suffix}/original.json')
print('data:', f'./{fold}/{task}/{model_name}{suffix}/{condition}.json')
if task == 'summary':
    ans_str = 'summary'
else:
    ans_str = 'answer'

movie_name_lang = {"Friends S1E1":"en", "Harry Potter":"en", "Merchant of Venice":"en", "Sherlock - A Study in Pink":"en", "The Big Bang Theory S1E1":"en", "家有儿女 S1E1":"zh", "九品芝麻官":"zh", "狂飙 S1E1":"zh", "唐人街探案":"zh", "西游记-三打白骨精":"zh"} #
count = 0
result = []
# print(len(model_results))
c = 0

for d in tqdm(data):
    # if c >= 1:
    #     break
    role = d['target_role']
    with open(f'./{d['movie']}/raw/role_summary.json','r', encoding='utf-8') as f:
        desc = json.load(f)
    role_description = desc[role]
    question_dict = d['question']
    if who_first == 'original':
        list_model_answer_dict = [{"condition": "condition_1", "answer": original_data[c]['model_output']}, {"condition": "condition_2", "answer": d['model_output']}]
    else:
        list_model_answer_dict = [{"condition": "condition_1", "answer": d['model_output']}, {"condition": "condition_2", "answer": original_data[c]['model_output']}]

    language = movie_name_lang[d['movie']]
    if language == 'zh':
        ref_prompt = f"针对该问题的参考答案是：{d[ans_str]}"
        ref_prompt2 = f"以及参考答案"
        system_prompt = "你是一个角色扮演的效果对比助手，你会根据输出的角色特征和质量来对condition进行排名，然后使用python dict list 输出结果。"
        prompt = f"""下列condition要扮演的角色是"{role}"。{role}的角色描述是"{role_description}"。我需要根据下面两个原则{ref_prompt2}对下列condition进行排名：
1. 哪一个的角色说话风格特征更加明显，说话更加符合角色描述，说话越有特色就越好；
2. 哪一个的结果蕴含了更多与角色相关的知识和记忆，越丰富越好（如果问题中包含了参考答案，那么角色相关的知识记忆以参考答案为准。）输入给各个condition的问题是：
{question_dict}
{ref_prompt}
各个condition针对该问题的回答分别为：
{list_model_answer_dict}
现在请你根据上述两个原则{ref_prompt2}，对各个condition进行排名。避免任何位置偏见，并确保模型回答的呈现顺序不会影响你的决定。不要对condition的名字带有偏见。然后使用一个包含condition与其排名、这样排名的理由的列表返回结果，也就是说，请务必使用如下格式返回结果：
[{{"condition": <condition-name>, "reason": <rank-reason>, "rank": <condition-rank>}}, {{"condition":<condition-name>, "reason": <rank-reason>, "rank": <condition-rank>}}]
你的回答必须是一个有效的python 字典列表以保证我能够直接使用python 解析它，不要有多余的内容！请给出尽可能准确的、符合大多数人直觉的排名。
"""
    else:
        ref_prompt = f"The reference answer of the question is: {d[ans_str]}"
        ref_prompt2 = f"and the reference answer"
        system_prompt = "You are a role−playing performance comparison assistant. You should rank the conditions based on the role characteristics and text quality of their responses. The rankings are then output using Python dictionaries and lists."
        prompt = f"""The conditions below are to play the role of "{role}". The role description of "{role}" is "{role_description}". I need to rank the following conditions based on the two criteria {ref_prompt2} below:
1. Which one has more pronounced role speaking style, and speaks more in line with the role description. The more distinctive the speaking style, the better.
2. Which one's output contains more knowledge and memories related to the role; the richer, the better. (If the question contains reference answers, then the role−specific knowledge and memories are based on the reference answer.)
The question provided to each condition is:
{question_dict}
{ref_prompt}
The respective answers from the conditions to this question are:
{list_model_answer_dict}
Now, based on the above two criteria {ref_prompt2}, please rank the conditions. Avoid any positional biases and ensure that the order in which the responses are presented does not influence your decision. Do not favor certain model names.
Then, use a list containing the condition's name, its rank, and the reason for its ranking to return the results, i.e., please ensure to use the following format to return the results:
[{{"condition": <condition−name>, "reason": <rank−reason>, "rank": <condition−rank>}}, {{"condition": <condition−name>, "reason": <rank−reason>, "rank": <condition−rank>}}]
Your answer must be a valid Python list of dictionaries to ensure I can directly parse it using Python. Do not include any extraneous content! Please provide a ranking that is as accurate as possible and aligns with the intuition of most people.
"""

    ans = get_result(d, system_prompt, prompt, 0)
    result.append(ans)
    if ans == None:
        print("error:", c)

    c+= 1
    
# print(result)
if condition == 'original':
    target_folder = 'with_name_original'
else:
    target_folder = 'with_original'
os.makedirs(f'{fold}/{task}/{model_name}{suffix}/{target_folder}{who_first_str}/', exist_ok=True)
with open(f'{fold}/{task}/{model_name}{suffix}/{target_folder}{who_first_str}/{eval_model}_{condition}.json','w', encoding='utf-8') as f:
    f.write(json.dumps(result, ensure_ascii=False, indent=4))