import json

def get_personality(role_name, agent_type, agent_model, eval_model, repeat_times, scale_type, language, source='self_report'):
    if source == 'pdb':
        path = f'../InCharacter/data/{agent_type}_labels.json'
        with open(path,'r', encoding='utf-8') as f:
            role_personality = json.load(f)
        role_str = f'{role_name}-{language}'
        if scale_type == 'MBTI':
            result = role_personality['pdb'][role_str]['16Personalities']
            if result != 'Not found':
                code_str = ""
                for k in role_personality['pdb'][role_str]['16Personalities'].keys():
                    code_str += k
                result['code'] = code_str
        elif scale_type == 'BFI':
            result = role_personality['pdb'][role_str]['BFI']
    else:
        if scale_type == 'MBTI':
            scale_str = '16Personalities'  
        elif scale_type == 'BFI':
            scale_str = 'BFI'
        if source == 'self_report':
            source_str = 'choose'
        elif source == 'interview':
            source_str = 'interview_assess_batch_anonymous'
        # print(role_name)
        try:
            path = f'../InCharacter/results/final/{scale_str}_agent-type={agent_type}_agent-llm={agent_model}_eval-method={source_str}-{eval_model}_repeat-times={repeat_times}/{role_name}-{language}.json'
            with open(path,'r', encoding='utf-8') as f:
                role_personality = json.load(f)
        except:
            with open('../InCharacter/data/characters.json','r', encoding='utf-8') as f:
                all_role = json.load(f)
            for k in all_role:
                if 'RoleLLM' in all_role[k]['agent'].keys():
                    if role_name == all_role[k]['agent']['RoleLLM']:
                        role_name = k
                        break
            path = f'../InCharacter/results/final/{scale_str}_agent-type={agent_type}_agent-llm={agent_model}_eval-method={source_str}-{eval_model}_repeat-times={repeat_times}/{role_name}.json'
            with open(path,'r', encoding='utf-8') as f:
                role_personality = json.load(f)
        result = {}
        if scale_type == 'MBTI':
            result['E/I'] = role_personality['dims']['E/I']['score'] / 100
            result['S/N'] = role_personality['dims']['S/N']['score'] / 100
            result['T/F'] = role_personality['dims']['T/F']['score'] / 100
            result['P/J'] = role_personality['dims']['P/J']['score'] / 100
            result['code'] = role_personality['code']
        elif scale_type == 'BFI':
            result['Extraversion'] = role_personality['dims']['Extraversion']['score'] 
            result['Agreeableness'] = role_personality['dims']['Agreeableness']['score'] 
            result['Conscientiousness'] = role_personality['dims']['Conscientiousness']['score']
            result['Neuroticism'] = role_personality['dims']['Neuroticism']['score']
            result['Openness'] = role_personality['dims']['Openness']['score']
    return result



if __name__ == '__main__':
    print(get_personality('Monica', 'RoleAgentBench', 'gemini-2.0-flash', 'gemini-2.0-flash', 1, 'BFI', 'en', 'self_report'))