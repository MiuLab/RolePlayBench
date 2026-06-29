arr=("general_response" "summary")
# 
# 迴圈遍歷陣列
for item in "${arr[@]}"; do
        uv run python get_response.py --model gpt-4o --condition original --task "$item" --agent_type "RoleAgentBench"
        uv run python get_response_anonymous.py --model gpt-4o --condition original --task "$item" --agent_type "RoleAgentBench"
        uv run python get_response_anonymous.py --model gpt-4o --condition MBTI_selfReport --task "$item" --agent_type "RoleAgentBench"
        uv run python get_response_anonymous.py --model gpt-4o --condition MBTI_interview --task "$item" --agent_type "RoleAgentBench"
        uv run python get_response_anonymous.py --model gpt-4o --condition MBTI_pdb --task "$item" --agent_type "RoleAgentBench"
done