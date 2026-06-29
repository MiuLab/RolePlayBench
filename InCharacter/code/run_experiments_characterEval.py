import os

from personality_tests_characterEval import personality_assessment

from characters_characterEval import character_info
from utils import logger_main as logger
import pdb  
import json
import argparse

eval_method_map = {
    'self_report': 'choose',
    'self_report_cot': 'choosecot',
    'expert_rating': 'interview_assess_batch_anonymous',
    'expert_rating_collective': 'interview_assess_collective_anonymous',
    'option_conversion': 'interview_convert',
    'dimension_option_conversion': 'interview_convert_adjoption_anonymous'
}

parser = argparse.ArgumentParser()

# 添加参数
parser.add_argument('--questionnaire', type=str, default='BFI', choices=['BFI', '16Personalities', 'BSRI', 'DTDD', 'ECR-R', 'EIS', 'Empathy', 'EPQ-R', 'GSE', 'ICB', 'LMS', 'LOT-R', 'WLEIS', 'CABIN'])
parser.add_argument('--eval_method', default='expert_rating', choices=eval_method_map.keys(), help='Evaluation method')
parser.add_argument('--eval_llm', default='gpt-3.5', help='LLM for Evaluation')
parser.add_argument('--repeat_times', type=int, default=1, help='Number of experiment repeat times')
parser.add_argument('--agent_llm', default='gpt-3.5', help='Agent LLM')

# 解析参数
args = parser.parse_args()

questionnaire = args.questionnaire
eval_method = eval_method_map.get(args.eval_method, args.eval_method)
eval_llm = args.eval_llm
repeat_times = args.repeat_times
agent_llm = args.agent_llm


characters = character_info.keys()
agent_types = ['CharacterEval']

logger.info('Start testing eval methods')
        
# there is a bug in transformer when interleave with luotuo embeddings and bge embeddings, which may sometimes cause failure. To minimize the change of embeddings, we run haruhi and rolellm characters separately.

results = {}
fail_role = []
for agent_type in agent_types:
    for character in characters:
        if not agent_type in character_info[character]['agent']: continue
        try:
            result = personality_assessment(
                character, agent_type, agent_llm, 
                questionnaire, eval_method, eval_llm, repeat_times=repeat_times)
            
            
            results[(character, agent_type)] = result
        except:
            fail_role.append(character)
os.makedirs('../data/fail', exist_ok=True)
with open(f'../data/fail/fail_role_CharacterEval_{questionnaire}_{eval_method}.json', 'w') as f:
    json.dump(fail_role, f, ensure_ascii=False, indent=4)
        

logger.info('Questionnaire: {}, Eval Method: {}, Repeat Times: {}, Agent LLM: {}, Eval LLM: {}'.format(questionnaire, eval_method, repeat_times, agent_llm, eval_llm))   
          
                                         
                        
                        

                    
                    
                        
                        
                            
            
                
            
            

    
        
    
