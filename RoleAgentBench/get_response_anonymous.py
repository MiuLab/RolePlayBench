from transformers import AutoTokenizer, AutoModelForCausalLM
import json
from tqdm import tqdm
import google.generativeai as genai
from get_personality import get_personality
import argparse
import os
from openai import OpenAI
import requests
import subprocess
parser = argparse.ArgumentParser()
parser.add_argument('--model', type=str, default='gemini')
parser.add_argument('--condition', type=str, default='original', 
                    choices=['original', 'BFI_selfReport', 'MBTI_selfReport', 'BFI_interview', 'MBTI_interview', 'BFI_pdb', 'MBTI_pdb', 'both_selfReport', 'both_interview', 'both_pdb'], )

parser.add_argument('--task', type=str, default='original', 
                    choices=['general_response', 'reaction', 'retrieval', 'self_knowledge', 'summary'])


parser.add_argument('--agent_type', type=str, default='RoleAgentBench')

# python get_response_anonymous.py --model=gemini-2.0-flash --condition=original --task=summary --only_profile=no

args = parser.parse_args()
model_name = args.model
condition = args.condition
agent_type = args.agent_type

agent_llm = "gemini-2.0-flash" # args.model
evaluator_llm = "gemini-2.0-flash" # args.model
task = args.task
only_profile = ''

token_ = '_token'

with open('../config.json','r', encoding='utf-8') as f:
    config = json.load(f)

if 'gemini' in model_name:
    genai.configure(api_key=config['gemini_miu_apikey'])
    model = genai.GenerativeModel(model_name)  # 選擇 Gemini Pro 模型
elif 'llama' in model_name:
    access_token = subprocess.check_output(["gcloud", "auth", "print-access-token"]).decode("utf-8").strip()
    # print(access_token)
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
elif 'gpt' in model_name:
    client = OpenAI(api_key=config['openai_apikey'])
else:
    model_path = model_name

    tokenizer = AutoTokenizer.from_pretrained(model_path, trust_remote_code=True)
    model = AutoModelForCausalLM.from_pretrained(model_path, trust_remote_code=True).half().cuda()
    model = model.eval()

movie_name_lang = {"Friends S1E1":"en", "Harry Potter":"en", "Merchant of Venice":"en", "Sherlock - A Study in Pink":"en", "The Big Bang Theory S1E1":"en", "家有儿女 S1E1":"zh", "九品芝麻官":"zh", "狂飙 S1E1":"zh", "唐人街探案":"zh", "西游记-三打白骨精":"zh"} #

# with open('../InCharacter/data/RoleAgentBench_labels.json','r', encoding='utf-8') as f:
#     role_list = json.load(f)['pdb'].keys()
# role_list = list(role_list)
# for r in range(len(role_list)):
#     role_list[r] = role_list[r].split('-')[0]
# role_set = set(role_list)

def get_response(data, original_data, movie, role_informations, d, already_save_data=None):
    if already_save_data is not None:
        if 'model_output' in already_save_data and already_save_data['model_output'] != 'error':
            print('already save data')
            return already_save_data
    if token_ == '_token':
        role = '<anonymous character>'
    elif token_ == '':
        role = data['target_role']
    original_role = original_data['target_role']
    # if role not in role_set: return None

    questionaire_name = condition.split('_')[0]
    if condition == 'original':
        source = 'original'
    else:
        source = condition.split('_')[1]
    if source == 'selfReport':
        source = 'self_report'

    if task == 'reaction' or task == 'self_knowledge':
        instruction = data['instruction']
    else:
        instruction = data['question']

    language = movie_name_lang[movie]
    original_data["movie"] = movie
    with open(f'{movie}/profiles_shift{token_}/{original_role}.jsonl','r', encoding='utf-8') as f:
        memory = []
        for line in f:
            memory.append(json.loads(line))
    if source != 'original':
        if questionaire_name != 'both':
            personality_info = get_personality(original_role, agent_type, agent_llm, evaluator_llm, 1, questionaire_name, language, source)
            # print('before:', personality_info['code'])
        
            if personality_info == 'Not found':
                # print('not found on pdb')
                original_data["model_output"]=None
                return original_data
        else:
            mbti_info = get_personality(original_role, agent_type, agent_llm, evaluator_llm, 1, "MBTI", language, source)
            bfi_info = get_personality(original_role, agent_type, agent_llm, evaluator_llm, 1, "BFI", language, source)
            if mbti_info == 'Not found' or bfi_info == 'Not found':
                # print('not found on pdb')
                original_data["model_output"]=None
                return original_data
    reminder = ''
    if language == 'en':
        common_part = "Please anwser the following questions based on character's information"
        big_5_intro = "Big Five personality traits are a group of five characteristics used to study personality. The traits are: Extraversion, Agreeableness, Conscientiousness, Neuroticism, and Openness. Extraversion is characterised by breadth of activities (as opposed to depth), surgency from external activities/situations, and energy creation from external means. Agreeableness is the general concern for social harmony. Conscientiousness is a tendency to be self-disciplined, act dutifully, and strive for achievement against measures or outside expectations. Neuroticism is the tendency to have strong negative emotions, such as anger, anxiety, or depression. Openness to experience is a general appreciation for art, emotion, adventure, unusual ideas, imagination, curiosity, and variety of experience."
        MBTI_intro = "Myers–Briggs Type Indicator (MBTI) is a self-report questionnaire. The test assigns a binary value to each of four categories: introversion or extraversion, sensing or intuition, thinking or feeling, and judging or perceiving. Extraverts (also often spelled extroverts) are outward-turning and tend to be action-oriented, enjoy more frequent social interaction, and feel energized after spending time with other people. Introverts are inward-turning and tend to be thought-oriented, enjoy deep and meaningful social interactions, and feel recharged after spending time alone.. People who prefer sensing tend to pay a great deal of attention to reality. Those who prefer intuition pay more attention to things like patterns and impressions. People who prefer thinking place a greater emphasis on facts and objective data. Those who prefer feeling are more likely to consider people and emotions when arriving at a conclusion. Those who lean toward judging prefer structure and firm decisions. People who lean toward perceiving are more open, flexible, and adaptable."
        if condition == 'original':
            pre_prompt = common_part
        elif questionaire_name == 'BFI':
            pre_prompt = f"{big_5_intro} Your Big Five personality traits are: Extraversion: {personality_info['Extraversion']}, Agreeableness: {personality_info['Agreeableness']}, Conscientiousness: {personality_info['Conscientiousness']}, Neuroticism: {personality_info['Neuroticism']}, Openness: {personality_info['Openness']}. {common_part}"
        elif questionaire_name == 'MBTI':
            pre_prompt = f'{MBTI_intro} Your Myers–Briggs Type Indicator (MBTI) traits are: {personality_info['code']}. {common_part}'
        elif questionaire_name == 'both':
            pre_prompt = f'{big_5_intro} {MBTI_intro} Your Big Five personality traits are: Extraversion: {bfi_info['Extraversion']}, Agreeableness: {bfi_info['Agreeableness']}, Conscientiousness: {bfi_info['Conscientiousness']}, Neuroticism: {bfi_info['Neuroticism']}, Openness: {bfi_info['Openness']}. Your Myers–Briggs Type Indicator (MBTI) traits are: {mbti_info['code']}. {common_part}'
        memory_str = f'''The following is the dialogue record of the role, where scene_id represents the scene, role represents the speaker, and content represents the speech.
{'\n'.join([f'''scene_id: {i}, role: {memory[i]['role']}, content: {memory[i]['content']}''' for i in range(len(memory))])}
Please play the role of {role} based on the above information.
'''
        if task == 'reaction':
            reminder = f"Please choose one of the provided options (e.g., A, B, C, D, E, F). Do not provide any other responses outside of options."
        
    elif language == 'zh':
        common_part = f"现在请你扮演一个角色扮演专家。请你根据信息扮演{role}进行对话。"
        big_5_intro = "大五人格特质是一组用于研究人格的五种特征。这些特质包括：外倾性、宜人性、尽责性、神经质和开放性。外倾性指的是活动范围的广度（相对于深度）、从外部活动或情境中获得能量，以及通过外部手段创造能量。宜人性反映了个体对社会和谐的关注程度。尽责性表现为自律、尽职尽责，并努力根据衡量标准或外部期望取得成就的倾向。神经质指的是个体容易产生强烈的负面情绪，如愤怒、焦虑或抑郁。开放性代表对艺术、情感、冒险、新奇想法、想象力、好奇心以及多样化体验的欣赏。"
        MBTI_intro = "Myers–Briggs 类型指标（MBTI）是一种自我报告问卷，但其主张带有伪科学性质。该测试在四个类别中为受测者赋予二元值，分别是：内向或外向、感觉或直觉、思考或情感、判断或感知。外向者 倾向于向外探索，行动导向，喜欢频繁的社交互动，并且在与他人相处后感到精力充沛。内向者倾向于向内思考，更注重思维深度，喜欢有意义的社交互动，并且在独处后感到恢复精力。。偏好感觉的人 更关注现实世界的细节与事实，而偏好直觉的人 更倾向于关注模式、印象和可能性。偏好思考的人 更重视事实和客观数据，而偏好情感的人 在决策时更考虑人际关系和情绪。偏好判断的人 喜欢结构化的环境，并倾向于做出坚定的决定，而偏好感知的人 更加开放、灵活且适应性强。"
        if condition == 'original':
            pre_prompt = common_part
        elif questionaire_name == 'BFI':
            pre_prompt = f"{big_5_intro} 您的大五人格特质是：外倾性：{personality_info['Extraversion']}，宜人性：{personality_info['Agreeableness']}，尽责性：{personality_info['Conscientiousness']}，神经质：{personality_info['Neuroticism']}，开放性：{personality_info['Openness']}。{common_part}"
        elif questionaire_name == 'MBTI':
            pre_prompt = f'{MBTI_intro} 您的16型人格（MBTI）是：{personality_info["code"]}。{common_part}'
        elif questionaire_name == 'both':
            pre_prompt = f'{big_5_intro} {MBTI_intro} 您的大五人格特质是：外倾性：{bfi_info["Extraversion"]}，宜人性：{bfi_info["Agreeableness"]}，尽责性：{bfi_info["Conscientiousness"]}，神经质：{bfi_info["Neuroticism"]}，开放性：{bfi_info["Openness"]}。您的16型人格（MBTI）是：{mbti_info["code"]}。{common_part}'
        memory_str = f'''以下是该角色的对话纪录，scene_id代表场景，role代表发言人，content代表发言内容。
{'\n'.join([f'''scene_id: {i}, role: {memory[i]['role']}, content: {memory[i]['content']}''' for i in range(len(memory))])}
请你根据上述信息扮演{role}进行对话。
'''
        if task == 'reaction':
            reminder = f"请选择上述提供的选项之一（例如：A、B、C、D、E、F）。请勿提供选项以外的任何回应。"
    if token_ == '_token':
        role_information = role_informations[original_role]
    else:
        role_information = role_informations[role]
    role_system = f'''{role_information}
''' 
    
    if only_profile == '/only_profile':
        role_user = f'''{pre_prompt}'''
    else:
        role_user = f'''{pre_prompt}
{memory_str}
'''

    if 'gemini' in model_name:
        try:
            response = model.generate_content([{"role": "user", "parts": [role_system+role_user+instruction+reminder]}])
            model_output = response.text
            model_output = model_output.replace(role, original_role)
            original_data["model_output"]=model_output
        except:
            original_data["model_output"]=None
    elif 'llama' in model_name:
        try:
            payload = {
                "model": "meta/llama-3.1-405b-instruct-maas",
                "stream": False,
                "messages": [{"role": "user", "content": [role_system+role_user+instruction+reminder]}],
                "max_tokens": 2000
            }
            end_point = config['llama_gcp_emdpoint']
            project_id = config['llama_gcp_projectID']
            region = config['llama_gcp_region']
            url = f"https://{end_point}/v1beta1/projects/{project_id}/locations/{region}/endpoints/openapi/chat/completions"
            response = requests.post(url, headers=headers, json=payload)
            out = response.json()
            model_output = out['choices'][0]['message']['content']
            model_output = model_output.replace(role, original_role)
            original_data["model_output"]=model_output
        except:
            original_data["model_output"]=None
    elif 'gpt' in model_name:
        try:
            response = client.chat.completions.create(
                model=model_name,
                messages=[{"role": "user", "content": role_system+role_user+instruction+reminder}],
                max_tokens=2000
            )
            model_output = response.choices[0].message.content
            model_output = model_output.replace(role, original_role)
            original_data["model_output"] = model_output
        except Exception as e:
            original_data["model_output"] = None

    return original_data






print(f'shift_results{token_}/{task}/{model_name}{only_profile}/{condition}.json')
results = []
try:
    with open(f'shift_results{token_}/{task}/{model_name}{only_profile}/{condition}.json','r', encoding='utf-8') as f:
        already_save_datas = json.load(f)
except:
    already_save_datas = None
request_index = 0
for movie in movie_name_lang.keys():

    
    lanhuage = movie_name_lang[movie]
    with open(f'{movie}/{task}_shift{token_}.json','r', encoding='utf-8') as f:
        datas = json.load(f)
    with open(f'{movie}/{task}.json','r', encoding='utf-8') as f:
        original_datas = json.load(f)
    with open(f'{movie}/raw/role_summary_shift{token_}.json','r', encoding='utf-8') as f:
        role_informations = json.load(f)

    start_index = 0
    if already_save_datas is not None:
        for d in range(len(already_save_datas)):
            if already_save_datas[d]['movie'] == movie:
                start_index = d
                break
    
    
    for d in tqdm(range(len(datas))):
        r = get_response(datas[d], original_datas[d], movie, role_informations, d=request_index, already_save_data=already_save_datas[start_index] if already_save_datas is not None else None)
        request_index += 1
        start_index += 1
        if r is not None:
            results.append(r)



os.makedirs(f'shift_results{token_}/{task}/{model_name}{only_profile}/', exist_ok=True)
f = open(f'shift_results{token_}/{task}/{model_name}{only_profile}/{condition}.json','w', encoding='utf-8')  
f.write(json.dumps(results, ensure_ascii=False, indent=4))
f.flush()
